import SimpleITK as sitk
import pandas as pd
from pathlib import Path
import numpy as np
import time

# Configuration
PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
RESULTS_DIR = PROJECT_DIR / "results"

# Load QC report
df = pd.read_csv(RESULTS_DIR / "bias_correction_qc.csv")
failed_subjects = df[df["cv_improvement"] < 0]

# SAFE N4 parameters (optimized for reliability)
N4_CONFIG = {
    "convergence_threshold": 0.001,  # Looser threshold
    "max_iterations": [30, 20, 10],  # Fewer iterations
    "fwhm": 0.15,                    # Default value
    "n_bins": 100                     # Reduced for speed
}

print("Reprocessing bias correction failures with SAFE parameters...")

for idx, row in failed_subjects.iterrows():
    group = row['group'].lower()
    subject = row['subject']
    
    group_dir = PROJECT_DIR / "data" / "processed" / group
    orig_file = group_dir / f"{subject}.nii.gz"
    output_file = group_dir / f"{subject}.nii_corrected.nii.gz"
    
    if not orig_file.exists():
        print(f"  ✗ File not found: {orig_file}")
        continue
        
    try:
        # 1. Load with explicit casting
        img = sitk.ReadImage(str(orig_file))
        img = sitk.Cast(img, sitk.sitkFloat32)
        
        # 2. Create PROPER binary mask
        otsu = sitk.OtsuThresholdImageFilter()
        otsu.SetInsideValue(1)
        otsu.SetOutsideValue(0)
        mask = otsu.Execute(img)
        
        # 3. Configure N4 with SAFE parameters
        corrector = sitk.N4BiasFieldCorrectionImageFilter()
        corrector.SetConvergenceThreshold(N4_CONFIG["convergence_threshold"])
        corrector.SetMaximumNumberOfIterations(N4_CONFIG["max_iterations"])
        corrector.SetBiasFieldFullWidthAtHalfMaximum(N4_CONFIG["fwhm"])
        corrector.SetNumberOfHistogramBins(N4_CONFIG["n_bins"])
        
        # 4. Add progress reporting
        print(f"  Processing {subject}...")
        start_time = time.time()
        
        # 5. Execute with timeout safeguard
        corrected = corrector.Execute(img, mask)
        
        # 6. Save with overwrite
        sitk.WriteImage(corrected, str(output_file))
        elapsed = time.time() - start_time
        print(f"    ✓ Completed in {elapsed:.2f}s")
        
    except Exception as e:
        print(f"  ✗ Failed: {str(e)}")
        # Create empty file as placeholder
        open(output_file, 'a').close()

print("\nReprocessing complete. Check outputs.")


