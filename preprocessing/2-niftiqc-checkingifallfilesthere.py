import nibabel as nib
import os
from pathlib import Path

# Your data directories
proc_base = Path("data/processed") 
groups = ["ad", "mci", "nc"]

print("=== ADNI NIfTI Quality Control ===")

for group in groups:
    print(f"\nChecking Group: {group}")
    group_dir = proc_base / group
    
    if not group_dir.exists():
        print(f"  No files found in {group}")
        continue
    
    # Find all NIfTI files
    nifti_files = list(group_dir.glob("*.nii.gz"))
    print(f"  Found {len(nifti_files)} files")
    
    # Check each file
    for file_path in nifti_files:
        try:
            img = nib.load(file_path)
            dimensions = img.shape
            voxel_size = img.header.get_zooms()
            print(f"  ✓ {file_path.name}: {dimensions}, voxels: {voxel_size[:3]}")
        except Exception as e:
            print(f"  ✗ ERROR with {file_path.name}: {str(e)}")

print("\nQuality control complete!")
