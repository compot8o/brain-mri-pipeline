import sys
import SimpleITK as sitk
from pathlib import Path

def n4_bias_correction(input_path, output_path, shrink_factor=4, num_iterations=[50,50,30,20]):
    """
    Applies N4 bias field correction using SimpleITK.
    """
    image = sitk.ReadImage(str(input_path), sitk.sitkFloat32)  # Load NIfTI image
    corrector = sitk.N4BiasFieldCorrectionImageFilter()
    corrector.SetMaximumNumberOfIterations(num_iterations)
    corrected = corrector.Execute(image)  # Perform correction
    sitk.WriteImage(corrected, str(output_path))  # Save corrected image

def main():
    # Define input/output paths
    project_dir = Path(__file__).parent
    raw_dir = project_dir / "data" / "processed"
    for group in ["ad","mci","nc"]:
        for nifti in (raw_dir / group).glob("*.nii.gz"):
            output_file = nifti.with_name(nifti.stem + "_corrected.nii.gz")
            print(f"Processing {nifti.name} → {output_file.name}")
            n4_bias_correction(nifti, output_file)
    print("All bias corrections completed.")

if __name__ == "__main__":
    main()
