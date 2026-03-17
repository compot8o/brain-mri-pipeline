import SimpleITK as sitk
from pathlib import Path
import sys
import time
import logging

# Configure immediate output
sys.stdout.reconfigure(line_buffering=True)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

def log(message):
    logger.info(message)
    sys.stdout.flush()

# 1. Configure absolute paths
PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
TEMPLATE_PATH = PROJECT_DIR / "MNI152_T1_1mm.nii.gz"
PROC_DIR = PROJECT_DIR / "data" / "processed"

log("Script started")

# 2. Verify template exists
if not TEMPLATE_PATH.exists():
    log(f"ERROR: Template file {TEMPLATE_PATH} not found!")
    log("Download from: http://neurovault.org/media/images/1939/mni_icbm152_t1_tal_nlin_sym_09a.nii.gz")
    log("Save as 'MNI152_T1_1mm.nii.gz' in project root")
    sys.exit(1)
else:
    log(f"Template found at {TEMPLATE_PATH}")

# 3. Registration function with detailed logging
def register_to_mni(input_path, output_path):
    log(f"  Processing: {input_path.name}")
    try:
        log("    Reading images...")
        fixed = sitk.ReadImage(str(TEMPLATE_PATH), sitk.sitkFloat32)
        moving = sitk.ReadImage(str(input_path), sitk.sitkFloat32)
        
        log("    Initializing transform...")
        initial_tx = sitk.CenteredTransformInitializer(
            fixed, moving, sitk.Similarity3DTransform(), 
            sitk.CenteredTransformInitializerFilter.GEOMETRY
        )
        
        log("    Setting up registration...")
        registration = sitk.ImageRegistrationMethod()
        registration.SetMetricAsMattesMutualInformation(32)  # Positional argument
        registration.SetOptimizerAsGradientDescent(
            learningRate=1.0,
            numberOfIterations=100,
            maximumStepSizeInPhysicalUnits=0.1
        )
        registration.SetInitialTransform(initial_tx)
        
        log("    Starting registration (this may take several minutes)...")
        start_time = time.time()
        final_tx = registration.Execute(fixed, moving)
        elapsed = time.time() - start_time
        log(f"    Registration complete in {elapsed:.2f} seconds")
        
        log("    Applying transform...")
        resampled = sitk.Resample(moving, fixed, final_tx, sitk.sitkLinear, 0.0)
        
        log("    Saving result...")
        sitk.WriteImage(resampled, str(output_path))
        log(f"    ✓ Saved: {output_path.name}")
        return True
    except Exception as e:
        log(f"    ✗ ERROR: {str(e)}")
        return False

# 4. Main processing with corrected file pattern
log("Starting spatial normalization to MNI space...")
total_files = 0
processed_files = 0

for group in ["ad", "mci", "nc"]:
    group_dir = PROC_DIR / group
    log(f"\nChecking group directory: {group_dir}")
    
    if not group_dir.exists():
        log(f"  ✗ Directory not found! Skipping group {group}")
        continue
        
    # CORRECTED FILE PATTERN: matches *.nii_brain.nii.gz
    group_files = list(group_dir.glob("*.nii_brain.nii.gz"))
    log(f"  Found {len(group_files)} files in group {group}")
    
    for nii in group_files:
        total_files += 1
        # Generate output name: replace 'brain' with 'registered'
        output_name = nii.name.replace(".nii_brain.nii.gz", "_registered.nii.gz")
        output_path = nii.with_name(output_name)
        
        log(f"\nProcessing file {total_files}/{len(group_files)}: {nii.name}")
        if register_to_mni(nii, output_path):
            processed_files += 1

log(f"\nFinished: {processed_files}/{total_files} files processed successfully")

