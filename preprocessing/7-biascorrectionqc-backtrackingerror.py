import nibabel as nib
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

# Configuration
PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
RESULTS_DIR = PROJECT_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

def calculate_cv(image):
    """Calculate coefficient of variation (measure of intensity uniformity)"""
    mask = image > np.percentile(image, 10)  # Ignore background
    return np.std(image[mask]) / np.mean(image[mask])

# Process all groups
results = []

for group in ["ad", "mci", "nc"]:
    group_dir = PROJECT_DIR / "data" / "processed" / group
    if not group_dir.exists():
        print(f"Group directory not found: {group_dir}")
        continue
        
    print(f"\nProcessing group: {group}")
    
    # Get all corrected files
    corrected_files = list(group_dir.glob("*_corrected.nii.gz"))
    print(f"Found {len(corrected_files)} bias-corrected files")
    
    for corrected_file in corrected_files:
        try:
            # Extract base name (e.g., "002_S_0729")
            base_name = corrected_file.name.split('.')[0].replace("_corrected", "")
            
            # Find matching original file
            original_file = group_dir / f"{base_name}.nii.gz"
            
            if not original_file.exists():
                print(f"  ✗ Original file missing for: {corrected_file.name}")
                continue
                
            # Load images
            orig_img = nib.load(original_file).get_fdata()
            corr_img = nib.load(corrected_file).get_fdata()
            
            # Calculate metrics
            cv_orig = calculate_cv(orig_img)
            cv_corr = calculate_cv(corr_img)
            
            results.append({
                "subject": base_name,
                "group": group,
                "file": corrected_file.name,
                "cv_original": cv_orig,
                "cv_corrected": cv_corr,
                "cv_improvement": cv_orig - cv_corr
            })
            print(f"  ✓ Processed {corrected_file.name}: ΔCV = {cv_orig - cv_corr:.4f}")
            
        except Exception as e:
            print(f"  ✗ Error processing {corrected_file.name}: {str(e)}")

# Generate report
if results:
    df = pd.DataFrame(results)
    output_csv = RESULTS_DIR / "bias_correction_qc.csv"
    df.to_csv(output_csv, index=False)
    
    print("\nBias Correction QC Summary:")
    print(f"Subjects processed: {len(df)}")
    print(f"Mean CV improvement: {df['cv_improvement'].mean():.4f}")
    print(f"Subjects with improvement: {len(df[df['cv_improvement'] > 0])}/{len(df)}")
    print(f"Report saved to: {output_csv}")
    
    # Visualization
    plt.figure(figsize=(10, 6))
    plt.hist(df['cv_improvement'], bins=20)
    plt.xlabel("CV Improvement (Original - Corrected)")
    plt.ylabel("Number of Subjects")
    plt.title("Bias Correction Effectiveness")
    plt.savefig(RESULTS_DIR / "cv_improvement_hist.png", dpi=150)
    
    # Print summary
    print("\nTop improvements:")
    print(df.nlargest(5, 'cv_improvement')[['subject', 'cv_improvement']])
    
    if len(df[df['cv_improvement'] < 0]) > 0:
        print("\nSubjects with negative improvement (check manually):")
        print(df[df['cv_improvement'] < 0][['subject', 'cv_improvement']])
else:
    print("\nNo valid subjects processed. Check file paths.")
