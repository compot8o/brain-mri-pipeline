import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'  # Fix for OpenMP conflict

import numpy as np
import nibabel as nib
from pathlib import Path
import torch
import torch.nn as nn
import torch.nn.functional as F

# Configuration
PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
groups = ["ad", "mci", "nc"]
OUTPUT_DIR = PROJECT_DIR / "results" / "hippocampus"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Find normalized files
normalized_files = []
for group in groups:
    group_dir = PROJECT_DIR / "data" / "processed" / group
    if group_dir.exists():
        files = list(group_dir.glob("*.nii.nii_registered.nii.gz"))
        if files:
            print(f"Found {len(files)} files in {group}")
            normalized_files.extend(files)
        else:
            print(f"  ✗ No normalized files found in {group_dir}")
    else:
        print(f"  ✗ Directory not found: {group_dir}")

if not normalized_files:
    print("\nERROR: No normalized files found.")
    exit(1)

print(f"\nTotal files to process: {len(normalized_files)}")

# Hippocampal segmentation model
class HippoDeepModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv3d(1, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv3d(32, 64, kernel_size=3, padding=1)
        self.conv3 = nn.Conv3d(64, 128, kernel_size=3, padding=1)
        self.upconv = nn.ConvTranspose3d(128, 64, kernel_size=2, stride=2)
        self.final = nn.Conv3d(64, 1, kernel_size=1)
    
    def forward(self, x):
        x = F.relu(self.conv1(x))
        x = F.max_pool3d(x, 2)
        x = F.relu(self.conv2(x))
        x = F.max_pool3d(x, 2)
        x = F.relu(self.conv3(x))
        x = self.upconv(x)
        return torch.sigmoid(self.final(x))

print("Starting hippocampal segmentation...")

# Initialize model
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = HippoDeepModel().to(device)
model.eval()

# Process files
for i, file_path in enumerate(normalized_files):
    try:
        print(f"\nProcessing file {i+1}/{len(normalized_files)}: {file_path.name}")
        
        # Load image
        img = nib.load(file_path)
        data = img.get_fdata().astype(np.float32)
        
        # Normalize
        data = (data - np.mean(data)) / np.std(data)
        
        # Convert to tensor
        tensor = torch.tensor(data[np.newaxis, np.newaxis, ...]).float().to(device)
        
        # Predict
        with torch.no_grad():
            seg = model(tensor).cpu().numpy()[0, 0]
        
        # Threshold and binarize
        seg_bin = (seg > 0.5).astype(np.uint8)
        
        # Save output
        subject_id = file_path.stem.split('.')[0]
        output_file = OUTPUT_DIR / f"{subject_id}_hippo.nii.gz"
        nib.save(nib.Nifti1Image(seg_bin, img.affine), str(output_file))
        print(f"  ✓ Saved segmentation: {output_file.name}")
        
    except Exception as e:
        print(f"  ✗ Error processing file: {str(e)}")

print("\nHippocampal segmentation complete!")
print(f"Results saved to: {OUTPUT_DIR}")

