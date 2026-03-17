import subprocess
import pandas as pd
from pathlib import Path
import re

# Configuration
PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
BRAIN_QC_REPORT = PROJECT_DIR / "brain_volume_report.csv"

# Load QC report
df = pd.read_csv(BRAIN_QC_REPORT)
failed_subjects = df[df["status"] == "FAIL"]

print(f"Rerunning brain extraction for {len(failed_subjects)} failed subjects...")

for idx, row in failed_subjects.iterrows():
    group = row['group'].lower()
    full_subject_id = row['file'].split('.')[0]  # "003_S_1257" from "003_S_1257.nii_brain.nii.gz"
    orig_volume = row['brain_volume_mm3']
    
    # Construct file paths
    group_dir = PROJECT_DIR / "data" / "processed" / group
    input_file = group_dir / f"{full_subject_id}.nii_corrected.nii.gz"
    output_prefix = group_dir / f"{full_subject_id}_rerun"
    
    if not input_file.exists():
        print(f"  ✗ Input file missing: {input_file}")
        continue
        
    try:
        # Determine threshold based on failure type
        if orig_volume > 1_300_000:
            threshold = "-t 0.3"  # More aggressive stripping
        elif orig_volume < 1_100_000:
            threshold = "-t 0.7"  # Less aggressive stripping
        else:
            threshold = ""
        
        # Build HD-BET command
        cmd = f"hd-bet -i {input_file} -o {output_prefix} -mode accurate -tta 1 {threshold}"
        
        print(f"  Processing {full_subject_id} (original vol: {orig_volume:.0f} mm³)")
        print(f"    Command: {cmd}")
        
        # Run HD-BET
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            # Rename output to standard format
            output_brain = output_prefix.with_name(f"{output_prefix.name}_bet.nii.gz")
            final_name = group_dir / f"{full_subject_id}.nii_brain.nii.gz"
            
            if output_brain.exists():
                output_brain.rename(final_name)
                print(f"    ✓ Saved: {final_name.name}")
            else:
                print(f"    ✗ Output file missing: {output_brain}")
        else:
            print(f"    ✗ HD-BET failed: {result.stderr}")
            
    except Exception as e:
        print(f"  ✗ Error processing {full_subject_id}: {str(e)}")

print("\nRerun complete. Re-run volume QC script to verify results.")





