import subprocess
from pathlib import Path
import urllib.request
import os

# Configuration
PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
TEMPLATE_URL = "https://github.com/ANTsX/ANTs/releases/download/v2.5.1/ants_template_1mm.nii.gz"
TEMPLATE_FILENAME = "MNI152_T1_1mm.nii.gz"
groups = ["ad", "mci", "nc"]

def download_template():
    """Download MNI152 template if missing"""
    template_path = PROJECT_DIR / TEMPLATE_FILENAME
    if not template_path.exists():
        print("Downloading MNI152 template...")
        urllib.request.urlretrieve(TEMPLATE_URL, template_path)
        print(f"✓ Template saved to: {template_path}")

def run_ants_registration(input_path, output_path):
    """Run ANTs registration via Docker with correct path handling"""
    # Convert to relative paths for Docker
    input_rel = input_path.as_posix()
    output_rel = output_path.as_posix()
    
    docker_cmd = (
        f'docker run --rm -v "{PROJECT_DIR}":/data antsx/ants '
        f'antsRegistration '
        '--dimensionality 3 '
        '--float 0 '
        f'--output [ /data/{output_rel}, /data/{output_rel} ] '
        '--interpolation Linear '
        '--winsorize-image-intensities [0.005,0.995] '
        '--use-histogram-matching 0 '
        f'--initial-moving-transform [ /data/{TEMPLATE_FILENAME}, /data/{input_rel}, 1 ] '
        '--transform Rigid[0.1] '
        f'--metric MI[ /data/{TEMPLATE_FILENAME}, /data/{input_rel}, 1, 32, Regular, 0.25 ] '
        '--convergence [1000x500x250x100,1e-6,10] '
        '--shrink-factors 8x4x2x1 '
        '--smoothing-sigmas 3x2x1x0vox '
        '--transform Affine[0.1] '
        f'--metric MI[ /data/{TEMPLATE_FILENAME}, /data/{input_rel}, 1, 32, Regular, 0.25 ] '
        '--convergence [1000x500x250x100,1e-6,10] '
        '--shrink-factors 8x4x2x1 '
        '--smoothing-sigmas 3x2x1x0vox '
        '--transform SyN[0.1,3,0] '
        f'--metric CC[ /data/{TEMPLATE_FILENAME}, /data/{input_rel}, 1, 4 ] '
        '--convergence [100x70x50x20,1e-6,10] '
        '--shrink-factors 8x4x2x1 '
        '--smoothing-sigmas 3x2x1x0vox'
    )
    result = subprocess.run(docker_cmd, shell=True, capture_output=True, text=True)
    return result.returncode == 0, result.stderr

def main():
    # Ensure project directory exists
    PROJECT_DIR.mkdir(exist_ok=True)
    
    # Download template if needed
    download_template()
    
    print("Starting spatial normalization with ANTs in Docker...")
    
    for group in groups:
        group_dir = PROJECT_DIR / "data" / "processed" / group
        if not group_dir.exists():
            print(f"  ✗ Group directory not found: {group_dir}")
            continue
            
        brain_files = list(group_dir.glob("*_brain.nii.gz"))
        print(f"Processing {len(brain_files)} files in group: {group}")
        
        for brain_file in brain_files:
            # Prepare output path
            output_file = brain_file.with_name(brain_file.stem.replace("_brain", "") + "_registered.nii.gz")
            
            # Get relative paths
            input_rel = brain_file.relative_to(PROJECT_DIR)
            output_rel = output_file.relative_to(PROJECT_DIR)
            
            print(f"  Normalizing {input_rel}")
            
            # Run ANTs registration
            success, error_msg = run_ants_registration(input_rel, output_rel)
            
            if success:
                print(f"    ✓ Saved: {output_rel}")
            else:
                print(f"    ✗ Failed to normalize {input_rel}")
                if "Exception" in error_msg:
                    # Extract the relevant error portion
                    error_lines = error_msg.split('\n')
                    for line in error_lines:
                        if "Exception" in line or "Error" in line:
                            print(f"      Error: {line}")
                else:
                    print(f"      Error: {error_msg[:200]}...")
    
    print("\nSpatial normalization complete!")

if __name__ == "__main__":
    main()


