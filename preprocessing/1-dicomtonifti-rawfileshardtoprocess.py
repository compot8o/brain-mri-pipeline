import os
import re
import subprocess
from pathlib import Path

# Base directories
RAW_BASE  = Path("data/raw")
PROC_BASE = Path("data/processed")
GROUPS    = ["ad", "mci", "nc"]

# Ensure processed output directories exist
for grp in GROUPS:
    out_dir = PROC_BASE / grp
    out_dir.mkdir(parents=True, exist_ok=True)

# ADNI subject-folder pattern (e.g., 002_S_0729)
SUBJ_PATTERN = re.compile(r"^\d{3}_S_\d{4}$")

def find_dicom_dirs(series_path):
    """
    Yield all subdirectories under `series_path` that contain DICOM files
    (with .dcm extension or no extension).
    """
    for root, _, files in os.walk(series_path):
        if any(f.lower().endswith((".dcm", "")) for f in files):
            yield Path(root)

def convert_subject(group, subj_dir):
    """
    Convert all MPRAGE series for one subject.
    """
    subj_id = subj_dir.name
    print(f"Subject: {subj_id}")
    # Locate every "MPRAGE" folder within the subject directory
    for root, dirs, _ in os.walk(subj_dir):
        if Path(root).name == "MPRAGE":
            # For each nested DICOM directory under MPRAGE
            for dcm_dir in find_dicom_dirs(root):
                cmd = [
                    "dcm2niix",
                    "-v", "2",        # verbose logging
                    "-d", "9",        # search depth up to 9
                    "-z", "y",        # gzip compression
                    "-f", subj_id,    # output filename prefix
                    "-o", str(PROC_BASE / group),
                    str(dcm_dir)
                ]
                result = subprocess.run(cmd, capture_output=True, text=True)
                code = result.returncode
                if code != 0:
                    print(f"  ✗ Conversion failed (code {code})")
                    print(f"    stderr: {result.stderr.strip()}")
                else:
                    nifti_files = list((PROC_BASE / group).glob(f"{subj_id}*.nii*"))
                    if not nifti_files:
                        print("  ⚠ No output files despite success")
                    else:
                        print(f"  ✓ Converted {len(nifti_files)} file(s)")
                # Only process the first valid series per subject
                return

def convert_group(group):
    """
    Process all subjects in one ADNI group: ad, mci, or nc.
    """
    adni_dir = RAW_BASE / group / "ADNI"
    if not adni_dir.is_dir():
        print(f"Skipping group '{group}': no ADNI folder")
        return
    print(f"\n=== Group: {group} ===")
    for subj_dir in sorted(adni_dir.iterdir()):
        if SUBJ_PATTERN.match(subj_dir.name):
            convert_subject(group, subj_dir)

if __name__ == "__main__":
    for grp in GROUPS:
        convert_group(grp)
