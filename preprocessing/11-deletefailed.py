from pathlib import Path

# List of all failed subjects from your QC report
failed_subjects = [
    # AD group
    "003_S_1257", "011_S_0003", "011_S_0010", "011_S_0053", "011_S_0183", 
    "012_S_0689", "013_S_0592", "013_S_0699", "013_S_1161", "018_S_0286", 
    "018_S_0335", "020_S_0213", "021_S_0753", "022_S_0543", "023_S_0916", 
    "027_S_1081", "027_S_1385", "031_S_1209", "032_S_0147", "032_S_0400",
    
    # MCI group
    "002_S_0729", "002_S_0954", "002_S_1070", "002_S_1268", "003_S_0908", 
    "003_S_1074", "003_S_1122", "011_S_0241", "011_S_0326", "011_S_0856", 
    "011_S_0861", "011_S_1080", "012_S_0634", "012_S_0932", "012_S_1165", 
    "012_S_1175", "012_S_1292", "013_S_0325", "013_S_1186", "013_S_1275", 
    "016_S_0702", "016_S_0769", "016_S_1121", "016_S_1149", "016_S_1326", 
    "018_S_0057", "018_S_0087", "018_S_0155", "018_S_0450", "021_S_0332",
    
    # NC group
    "002_S_0559", "010_S_0067", "010_S_0419", "010_S_0420", "010_S_0472", 
    "011_S_0002", "011_S_0005", "011_S_0023", "012_S_1009", "012_S_1212", 
    "013_S_0502", "013_S_1035", "016_S_0359", "016_S_0538", "018_S_0043", 
    "018_S_0055", "018_S_0369", "018_S_0425", "020_S_0097", "020_S_0883", 
    "020_S_1288", "022_S_0096", "022_S_0130", "023_S_0058"
]

# Configuration
PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
PROC_DIR = PROJECT_DIR / "data" / "processed"
groups = ["ad", "mci", "nc"]

print(f"Deleting brain extraction files for {len(failed_subjects)} failed subjects...")

deleted_count = 0
not_found_count = 0

for group in groups:
    group_dir = PROC_DIR / group
    if not group_dir.exists():
        continue
    
    print(f"\nProcessing group: {group}")
    
    for subject in failed_subjects:
        brain_file = group_dir / f"{subject}.nii_brain.nii.gz"
        
        if brain_file.exists():
            print(f"  ✓ Deleting: {brain_file.name}")
            brain_file.unlink()
            deleted_count += 1
        else:
            # Subject might be in a different group, so only report if expected
            group_subjects = {
                "ad": [s for s in failed_subjects if any(s in str(f) for f in (PROC_DIR / "ad").glob("*_brain.nii.gz"))],
                "mci": [s for s in failed_subjects if any(s in str(f) for f in (PROC_DIR / "mci").glob("*_brain.nii.gz"))],
                "nc": [s for s in failed_subjects if any(s in str(f) for f in (PROC_DIR / "nc").glob("*_brain.nii.gz"))]
            }

print(f"\nSummary:")
print(f"✓ Deleted: {deleted_count} brain extraction files")
print(f"✗ Not found: {not_found_count} files")
print(f"\nYou can now rerun brain extraction for these {len(failed_subjects)} subjects.")
print("The brain extraction tool will now process these subjects instead of skipping them.")

