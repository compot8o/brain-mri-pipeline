import nibabel as nib
import numpy as np
import pandas as pd
from pathlib import Path
import os

# Configuration - UPDATE THIS PATH TO YOUR PROJECT
PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
PROC_DIR = PROJECT_DIR / "data" / "processed"

# Check if directory exists
if not PROC_DIR.exists():
    print(f"ERROR: Directory not found - {PROC_DIR}")
    print("Please verify your project path and try again.")
    exit(1)

# Create results list
results = []

# Process all groups
for group in ["ad", "mci", "nc"]:
    group_dir = PROC_DIR / group
    if not group_dir.exists():
        print(f"  ✗ Group directory not found: {group_dir}")
        continue
        
    print(f"Processing group: {group}")
    brain_files = list(group_dir.glob("*_brain.nii.gz"))
    
    for brain_file in brain_files:
        try:
            # Load image
            img = nib.load(brain_file)
            data = img.get_fdata()
            
            # Calculate volume
            voxel_vol = np.prod(img.header.get_zooms())
            brain_vol = np.sum(data > 0) * voxel_vol
            
            # Check against expected range
            status = "PASS" if 1_100_000 < brain_vol < 1_300_000 else "FAIL"
            
            results.append({
                "subject": brain_file.stem.split("_")[0],
                "group": group,
                "file": brain_file.name,
                "brain_volume_mm3": brain_vol,
                "status": status
            })
            print(f"  {brain_file.name}: {brain_vol:.0f} mm³ - {status}")
            
        except Exception as e:
            results.append({
                "subject": "ERROR",
                "group": group,
                "file": brain_file.name,
                "brain_volume_mm3": -1,
                "status": f"ERROR: {str(e)}"
            })
            print(f"  ✗ Error processing {brain_file.name}: {str(e)}")

# Create and save report
df = pd.DataFrame(results)
output_csv = PROJECT_DIR / "brain_volume_report.csv"
df.to_csv(output_csv, index=False)

# Summary statistics
pass_count = len(df[df["status"] == "PASS"])
fail_count = len(df[df["status"] == "FAIL"])
error_count = len(df[df["status"].str.startswith("ERROR")])

print("\nSummary Report:")
print(f"Total files processed: {len(df)}")
print(f"Passed: {pass_count} (brain volume 1.1-1.3 million mm³)")
print(f"Failed: {fail_count} (volume outside expected range)")
print(f"Errors: {error_count} (processing issues)")
print(f"Full report saved to: {output_csv}")
