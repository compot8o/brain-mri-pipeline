import nibabel as nib
import numpy as np
import pandas as pd
import os
import glob
from pathlib import Path

def find_hsf_files(base_dir):
    """Find HSF segmentation files with flexible naming"""
    
    possible_patterns = [
        "*_hsf_seg.nii.gz",
        "*_seg.nii.gz",
        "*hippocampus*.nii.gz",
        "*left_hippocampus*.nii.gz",
        "*right_hippocampus*.nii.gz",
        "*.nii.gz"
    ]
    
    print(f"🔍 Searching in: {base_dir}")
    
    for pattern in possible_patterns:
        full_pattern = os.path.join(base_dir, pattern)
        files = glob.glob(full_pattern)
        if files:
            print(f"✅ Found {len(files)} files with pattern: {pattern}")
            return files, pattern
    
    return [], None

def extract_hippocampal_volumes():
    """Extract volumes with flexible file detection"""
    
    # Try different possible paths
    possible_dirs = [
        r"C:\Users\jelly\hippocampus_project\results\hsf_new_output",
        r"results\hsf_new_output",
        r".\results\hsf_new_output",
        r"hsf_new_output"
    ]
    
    seg_files = []
    input_dir = None
    
    for dir_path in possible_dirs:
        if os.path.exists(dir_path):
            print(f"✅ Found directory: {dir_path}")
            files, pattern = find_hsf_files(dir_path)
            if files:
                seg_files = files
                input_dir = dir_path
                print(f"Using pattern: {pattern}")
                break
    
    if not seg_files:
        print("❌ No segmentation files found!")
        print("Please check that HSF processing completed successfully.")
        return None
    
    print(f"\n📊 Processing {len(seg_files)} files...")
    
    results = []
    
    for i, seg_file in enumerate(seg_files, 1):
        try:
            # Load segmentation file
            seg_img = nib.load(seg_file)
            seg_data = seg_img.get_fdata()
            
            # Get voxel dimensions
            voxel_dims = seg_img.header.get_zooms()[:3]
            voxel_volume_mm3 = np.prod(voxel_dims)
            
            # Extract subject ID from filename
            filename = os.path.basename(seg_file)
            # Try different ways to extract subject ID
            if '_hsf_seg.nii.gz' in filename:
                subject_id = filename.replace('_hsf_seg.nii.gz', '')
            elif '_seg.nii.gz' in filename:
                subject_id = filename.replace('_seg.nii.gz', '')
            elif 'hippocampus' in filename:
                # Extract subject ID before hippocampus
                parts = filename.split('_')
                subject_id = '_'.join(parts[:2]) if len(parts) >= 2 else parts[0]
            else:
                subject_id = filename.replace('.nii.gz', '')
            
            # Calculate volumes
            unique_labels = np.unique(seg_data)
            unique_labels = unique_labels[unique_labels > 0]
            
            total_volume_mm3 = np.sum(seg_data > 0) * voxel_volume_mm3
            total_volume_cm3 = total_volume_mm3 / 1000
            
            # Try to separate left/right if multiple labels exist
            left_volume_cm3 = 0
            right_volume_cm3 = 0
            
            if len(unique_labels) >= 2:
                # Assume first label is left, second is right
                left_volume_cm3 = np.sum(seg_data == unique_labels[0]) * voxel_volume_mm3 / 1000
                right_volume_cm3 = np.sum(seg_data == unique_labels[1]) * voxel_volume_mm3 / 1000
            else:
                # Single label - could be combined or single side
                if 'left' in filename.lower():
                    left_volume_cm3 = total_volume_cm3
                elif 'right' in filename.lower():
                    right_volume_cm3 = total_volume_cm3
                else:
                    # Assume it's total hippocampus
                    left_volume_cm3 = total_volume_cm3 / 2  # Rough estimate
                    right_volume_cm3 = total_volume_cm3 / 2
            
            result = {
                'Subject_ID': subject_id,
                'Left_Hippocampus_Volume_cm3': round(left_volume_cm3, 3),
                'Right_Hippocampus_Volume_cm3': round(right_volume_cm3, 3),
                'Total_Hippocampus_Volume_cm3': round(total_volume_cm3, 3),
                'Total_Hippocampus_Volume_mm3': round(total_volume_mm3, 2),
                'Voxel_Size_mm': f"{voxel_dims[0]:.2f}x{voxel_dims[1]:.2f}x{voxel_dims[2]:.2f}",
                'Labels_Found': list(unique_labels.astype(int)),
                'Filename': filename
            }
            
            results.append(result)
            print(f"[{i}/{len(seg_files)}] {subject_id}: {total_volume_cm3:.3f} cm³")
            
        except Exception as e:
            print(f"[{i}/{len(seg_files)}] ❌ Error: {os.path.basename(seg_file)}: {e}")
    
    # Save results
    if results:
        output_csv = "hippocampal_volumes_results.csv"
        df = pd.DataFrame(results)
        df.to_csv(output_csv, index=False)
        
        print(f"\n✅ SUCCESS! Processed {len(results)} subjects")
        print(f"Results saved to: {output_csv}")
        print(f"Mean total volume: {df['Total_Hippocampus_Volume_cm3'].mean():.3f} ± {df['Total_Hippocampus_Volume_cm3'].std():.3f} cm³")
        
        return df
    
    return None

if __name__ == "__main__":
    print("🧠 HSF Hippocampal Volume Extraction (Flexible)")
    print("=" * 50)
    extract_hippocampal_volumes()
