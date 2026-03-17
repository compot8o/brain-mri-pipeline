import subprocess
from pathlib import Path

proc_dir = Path("data/processed")
for group in ["ad", "mci", "nc"]:
    group_dir = proc_dir / group
    for nifti in group_dir.glob("*_corrected.nii.gz"):
        output_brain = nifti.with_name(nifti.stem.replace("_corrected", "_brain") + ".nii.gz")
        # Run HD-BET in CPU mode (add -device gpu if you have a GPU)
        cmd = ["hd-bet", "-i", str(nifti), "-o", str(output_brain), "-device", "cpu", "--disable_tta"]
        subprocess.run(cmd)
print("All brain extractions completed.")
