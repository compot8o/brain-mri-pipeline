import subprocess
from pathlib import Path
import urllib.request
import os

PROJECT_DIR = Path("C:/Users/jelly/hippocampus_project")
TEMPLATE_URL = "https://github.com/ANTsX/ANTs/releases/download/v2.5.1/ants_template_1mm.nii.gz"
TEMPLATE_FILENAME = "MNI152_T1_1mm.nii.gz"
TEMPLATE_PATH = PROJECT_DIR / TEMPLATE_FILENAME
groups = ["ad", "mci", "nc"]

def download_template():
    """Ensure MNI template exists"""
    if not TEMPLATE_PATH.exists():
        print("Downloading MNI152 template...")
        urllib.request.urlretrieve(TEMPLATE_URL, TEMPLATE_PATH)
        print(f"✓ Template saved to: {TEMPLATE_PATH}")

def convert_to_docker_path(path: Path) -> str:
    """Convert Windows path to Docker-compatible path"""
    path_str = str(path).replace('\\', '/')
    # Handle drive letter conversion
    if path_str.startswith('C:/'):
        return '/c' + path_str[2:]
    return path_str

def run_flirt_normalization():
    print("Starting fast affine normalization with FSL FLIRT (Docker)...")
    
    # Verify Docker installation
    docker_check = subprocess.run("docker --version", shell=True, capture_output=True)
    if docker_check.returncode != 0:
        print("✗ Docker not found. Please install Docker Desktop and ensure it's running.")
        return
        
    download_template()
    
    for group in groups:
        group_dir = PROJECT_DIR / "data" / "processed" / group
        if not group_dir.exists():
            print(f"  ✗ Group directory not found: {group_dir}")
            continue
            
        brain_files = list(group_dir.glob("*_brain.nii.gz"))
        print(f"Processing {len(brain_files)} files in group: {group}")
        
        for brain_file in brain_files:
            output_file = brain_file.with_name(brain_file.stem.replace("_brain", "") + "_registered.nii.gz")
            print(f"  Normalizing {brain_file.name}")
            
            # Convert paths
            input_docker = convert_to_docker_path(brain_file)
            output_docker = convert_to_docker_path(output_file)
            template_docker = convert_to_docker_path(TEMPLATE_PATH)
            
            # Build Docker command
            docker_cmd = (
                f'docker run --rm -v "C:/":/c brainlife/fsl flirt '
                f'-in {input_docker} '
                f'-ref {template_docker} '
                f'-out {output_docker} '
                '-dof 12 -cost mutualinfo'
            )
            
            try:
                result = subprocess.run(docker_cmd, shell=True, capture_output=True, text=True, check=True)
                print(f"    ✓ Saved: {output_file.name}")
            except subprocess.CalledProcessError as e:
                print(f"    ✗ Failed: {e.stderr[:200]}")
            except Exception as e:
                print(f"    ✗ Error: {str(e)}")
    
    print("\nAffine normalization complete!")

if __name__ == "__main__":
    run_flirt_normalization()

