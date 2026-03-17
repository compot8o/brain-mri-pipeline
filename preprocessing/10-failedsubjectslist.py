import nibabel as nib
import numpy as np
import pandas as pd
from pathlib import Path

# Configuration
PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
PROC_DIR = PROJECT_DIR / "data" / "processed"
RESULTS_DIR = PROJECT_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

results = []

for group in ["ad", "mci", "nc"]:
    group_dir = PROC_DIR / group
    if not group_dir.exists():
        print(f"  ✗ Group directory not found: {group_dir}")
        continue

    print(f"Processing group: {group}")
    brain_files = list(group_dir.glob("*.nii_brain.nii.gz"))

    for brain_file in brain_files:
        try:
            img = nib.load(brain_file)
            data = img.get_fdata()
            voxel_vol = np.prod(img.header.get_zooms())
            brain_vol = np.sum(data > 0) * voxel_vol

            status = "PASS" if 1_100_000 < brain_vol < 1_300_000 else "FAIL"

            results.append({
                "subject": brain_file.stem.split('.')[0],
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

# Save report
df = pd.DataFrame(results)
output_csv = RESULTS_DIR / "brain_volume_report.csv"
df.to_csv(output_csv, index=False)

# Summary
pass_count = len(df[df["status"] == "PASS"])
fail_count = len(df[df["status"] == "FAIL"])
error_count = len(df[df["status"].str.startswith("ERROR")])

print("\nSummary Report:")
print(f"Total files processed: {len(df)}")
print(f"Passed: {pass_count} (brain volume 1.1-1.3 million mm³)")
print(f"Failed: {fail_count} (volume outside expected range)")
print(f"Errors: {error_count} (processing issues)")
print(f"Full report saved to: {output_csv}")

# Show failed subjects for reprocessing
if fail_count > 0:
    print("\nFailed subjects (volume outside 1.1-1.3M mm³):")
    failed_df = df[df["status"] == "FAIL"]
    for _, row in failed_df.iterrows():
        vol_type = "OVER" if row["brain_volume_mm3"] > 1_300_000 else "UNDER"
        print(f"  {row['subject']} ({row['group']}): {row['brain_volume_mm3']:.0f} mm³ - {vol_type}-STRIPPED")
