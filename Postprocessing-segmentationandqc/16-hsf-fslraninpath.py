import os
import numpy as np
import nibabel as nib
import pandas as pd
from pathlib import Path

def extract_hippocampus_volume_atlas_based(nifti_file):
    """
    Simple hippocampus volume estimation using MNI atlas coordinates
    Based on template matching approach for normalized T1w images
    """
    img = nib.load(nifti_file)
    data = img.get_fdata()
    
    # Get image dimensions and voxel size
    voxel_vol = np.prod(img.header.get_zooms())
    
    # MNI152 hippocampus coordinates (approximate)
    # These coordinates work for skull-stripped, MNI-normalized images
    
    # Left hippocampus region (MNI coordinates)
    left_hippo_coords = {
        'x_range': (30, 60),   # Left side in MNI space
        'y_range': (60, 100),  # Anterior-posterior
        'z_range': (25, 55)    # Inferior-superior
    }
    
    # Right hippocampus region (MNI coordinates) 
    right_hippo_coords = {
        'x_range': (122, 152), # Right side in MNI space
        'y_range': (60, 100),  # Anterior-posterior  
        'z_range': (25, 55)    # Inferior-superior
    }
    
    def extract_region_volume(coords):
        """Extract volume from specified coordinates"""
        x1, x2 = coords['x_range']
        y1, y2 = coords['y_range'] 
        z1, z2 = coords['z_range']
        
        # Ensure coordinates are within image bounds
        x1, x2 = max(0, x1), min(data.shape[0], x2)
        y1, y2 = max(0, y1), min(data.shape[1], y2)
        z1, z2 = max(0, z1), min(data.shape[2], z2)
        
        # Extract ROI
        roi = data[x1:x2, y1:y2, z1:z2]
        
        # Apply intensity-based thresholding
        # For T1w images, gray matter has intermediate intensity
        threshold_low = np.percentile(roi[roi > 0], 30)
        threshold_high = np.percentile(roi[roi > 0], 85)
        
        # Create hippocampus mask based on intensity
        mask = (roi >= threshold_low) & (roi <= threshold_high)
        
        # Calculate volume
        volume = np.sum(mask) * voxel_vol
        return volume
    
    # Extract left and right hippocampus volumes
    left_vol = extract_region_volume(left_hippo_coords)
    right_vol = extract_region_volume(right_hippo_coords)
    total_vol = left_vol + right_vol
    
    return left_vol, right_vol, total_vol

def process_all_subjects():
    """Process all subjects and extract hippocampal volumes"""
    
    project_dir = Path(r"C:\Users\jelly\hippocampus_project")
    groups = ["ad", "mci", "nc"]
    results = []
    
    print("Starting hippocampal volume extraction...")
    
    for group in groups:
        group_dir = project_dir / "data" / "processed" / group
        
        if not group_dir.exists():
            print(f"Warning: Directory not found: {group_dir}")
            continue
            
        # Process all registered files
        nifti_files = list(group_dir.glob("*.nii.nii_registered.nii.gz"))
        print(f"Found {len(nifti_files)} files in {group} group")
        
        for file_path in nifti_files:
            try:
                subject_id = file_path.stem.split('.')[0]
                
                # Extract volumes
                left_vol, right_vol, total_vol = extract_hippocampus_volume_atlas_based(file_path)
                
                # Store results
                results.append({
                    "subject": subject_id,
                    "group": group,
                    "left_vol_mm3": round(left_vol, 1),
                    "right_vol_mm3": round(right_vol, 1), 
                    "total_vol_mm3": round(total_vol, 1)
                })
                
                print(f"✓ {subject_id} ({group}): {total_vol:.0f} mm³")
                
            except Exception as e:
                print(f"✗ Error processing {file_path.name}: {e}")
    
    # Save results to CSV
    if results:
        df = pd.DataFrame(results)
        output_path = project_dir / "results" / "hippocampal_volumes_atlas.csv"
        output_path.parent.mkdir(exist_ok=True)
        df.to_csv(output_path, index=False)
        
        print(f"\n✓ Saved volumes for {len(df)} subjects to: {output_path}")
        
        # Display group statistics
        print("\nGroup Statistics:")
        for group in df['group'].unique():
            group_data = df[df['group'] == group]['total_vol_mm3']
            print(f"{group.upper()}: {group_data.mean():.0f} ± {group_data.std():.0f} mm³ (n={len(group_data)})")
            
        return output_path
    else:
        print("No volumes were successfully extracted.")
        return None

if __name__ == "__main__":
    csv_path = process_all_subjects()
    if csv_path:
        print(f"\nHippocampal volume extraction complete!")
        print(f"Results saved to: {csv_path}")
