# Brain MRI Preprocessing & Hippocampus Segmentation Pipeline

A full end-to-end pipeline for processing **ADNI brain MRI data** (T1-weighted MPRAGE scans) across three diagnostic groups — **AD** (Alzheimer's Disease), **MCI** (Mild Cognitive Impairment), and **NC** (Normal Control) — followed by hippocampus segmentation and quality control.

---

## Project Structure

```
brain-mri-pipeline/
├── preprocessing/
│   ├── 1-dicomtonifti-rawfileshardtoprocess.py
│   ├── 2-niftiqc-checkingifallfilesthere.py
│   ├── 3-biascorrection-uniformisingfaces.py
│   ├── 4-skullstripping-removingthenonnecessaryparts.py
│   ├── 5-spatialnormalisation-aligningallsamples.py
│   ├── 6-brainextractionqc-checkingwhichprocesswentbad.py
│   ├── 7-biascorrectionqc-backtrackingerror.py
│   ├── 8-biascorrectionrerunforfailedwithsimpleITK.py
│   ├── 9-rerunbrainextraction.py
│   ├── 10-failedsubjectslist.py
│   ├── 11-deletefailed.py
│   ├── 12-spatialnormalisationrerun-usingants.py
│   ├── 13-spatialnormalisationreruncostooslow-fsl-nonlinear.py
│   └── 14-stilltooslowsousedlinearfslinsteadofnonlinear.py
│
├── Postprocessing-segmentationandqc/
│   ├── 15-hippodeepbadresults.py
│   ├── 15-1-fslprocess-resultsbad.txt
│   ├── 16-hsf-fslraninpath.py
│   ├── 17-hsfresultstoobad.py
│   ├── 17-1-finalhsfprocess.txt
│   └── 18-hsffinalresults.py
│
└── README.md
```

---

## Pipeline Overview

The pipeline is split into two major phases:

### Phase 1 — Preprocessing (`preprocessing/`)

Each script is numbered to reflect execution order.

| Step | Script | What it does |
|------|--------|--------------|
| 1 | `1-dicomtonifti-rawfileshardtoprocess.py` | Converts raw DICOM files to NIfTI format using `dcm2niix`. Raw DICOMs are hard to work with directly — NIfTI is the standard neuroimaging format. |
| 2 | `2-niftiqc-checkingifallfilesthere.py` | Quality check — verifies that every subject has a corresponding NIfTI file after conversion. Flags any missing files. |
| 3 | `3-biascorrection-uniformisingfaces.py` | Applies N4 bias field correction (via ANTs/SimpleITK) to correct for MRI intensity non-uniformity ("shading artefacts" across the image). |
| 4 | `4-skullstripping-removingthenonnecessaryparts.py` | Skull stripping — removes non-brain tissue (skull, skin, eyes) using FSL BET or HD-BET, leaving only the brain. |
| 5 | `5-spatialnormalisation-aligningallsamples.py` | Spatial normalisation — registers all brain volumes to a standard MNI template so all subjects are in the same space. |
| 6 | `6-brainextractionqc-checkingwhichprocesswentbad.py` | QC pass on skull stripping — identifies which subjects had failed or poor brain extraction. |
| 7 | `7-biascorrectionqc-backtrackingerror.py` | QC pass on bias correction — backtracks errors and identifies subjects where bias correction went wrong. |
| 8 | `8-biascorrectionrerunforfailedwithsimpleITK.py` | Re-runs bias correction for failed subjects, this time using SimpleITK as an alternative to ANTs. |
| 9 | `9-rerunbrainextraction.py` | Re-runs brain extraction for subjects that failed Step 4/6 QC. |
| 10 | `10-failedsubjectslist.py` | Compiles a master list of all subjects that failed any preprocessing step. |
| 11 | `11-deletefailed.py` | Removes failed subjects from the working dataset to keep the pipeline clean. |
| 12 | `12-spatialnormalisationrerun-usingants.py` | Re-runs spatial normalisation for failed subjects using ANTs (more accurate than FSL but slower). |
| 13 | `13-spatialnormalisationreruncostooslow-fsl-nonlinear.py` | ANTs was too slow — tried FSL non-linear registration as an alternative. |
| 14 | `14-stilltooslowsousedlinearfslinsteadofnonlinear.py` | FSL non-linear was also too slow — switched to FSL **linear** registration as the final approach for failed subjects. |

---

### Phase 2 — Postprocessing: Segmentation & QC (`Postprocessing-segmentationandqc/`)

| Step | Script / File | What it does |
|------|--------------|--------------|
| 15 | `15-hippodeepbadresults.py` | First hippocampus segmentation attempt using **HippDeep**. Results were poor — documents why. |
| 15-1 | `15-1-fslprocess-resultsbad.txt` | Notes on the FSL-based segmentation attempt and why it was rejected. |
| 16 | `16-hsf-fslraninpath.py` | Runs **HSF (Hippocampus Segmentation Factory)** with FSL executed via its PATH. |
| 17 | `17-hsfresultstoobad.py` | First HSF run produced bad results — investigates and documents why. |
| 17-1 | `17-1-finalhsfprocess.txt` | Final HSF command/process notes that yielded acceptable results. |
| 18 | `18-hsffinalresults.py` | Collects and analyses the **final HSF hippocampus segmentation results** across all subjects and groups. |

---

## Tools & Dependencies

| Tool | Purpose |
|------|---------|
| `dcm2niix` | DICOM → NIfTI conversion |
| `ANTs` | Bias correction (N4), spatial normalisation |
| `SimpleITK` | Bias correction fallback |
| `FSL` (BET, FLIRT, FNIRT) | Skull stripping, spatial normalisation |
| `HD-BET` | Deep learning-based brain extraction |
| `HippDeep` | CNN-based hippocampus segmentation (initial attempt) |
| `HSF` | Hippocampus Segmentation Factory — final segmentation tool |
| `nibabel` | Reading/writing NIfTI files in Python |
| `PyTorch` | Underlying deep learning framework for segmentation models |
| `numpy`, `pathlib` | General data handling |

---

## Data Structure Expected

```
data/
├── raw/
│   ├── ad/   ← raw DICOM folders per subject (e.g., 002_S_0729/)
│   ├── mci/
│   └── nc/
└── processed/
    ├── ad/
    ├── mci/
    └── nc/

results/
└── hippocampus/
```

---

## How to Run — Step by Step

> **Always run scripts in numbered order.** Each step depends on the output of the previous one.

### Prerequisites
1. Install Python 3.8+
2. Install FSL, ANTs, dcm2niix and ensure they are on your system PATH
3. Install Python dependencies:
   ```bash
   pip install nibabel SimpleITK torch numpy antspyx
   ```
4. Install HSF:
   ```bash
   pip install hsf
   ```

### Preprocessing

```bash
# From the repo root:
python preprocessing/1-dicomtonifti-rawfileshardtoprocess.py
python preprocessing/2-niftiqc-checkingifallfilesthere.py
python preprocessing/3-biascorrection-uniformisingfaces.py
python preprocessing/4-skullstripping-removingthenonnecessaryparts.py
python preprocessing/5-spatialnormalisation-aligningallsamples.py
python preprocessing/6-brainextractionqc-checkingwhichprocesswentbad.py
python preprocessing/7-biascorrectionqc-backtrackingerror.py
# --- Handle failures ---
python preprocessing/8-biascorrectionrerunforfailedwithsimpleITK.py
python preprocessing/9-rerunbrainextraction.py
python preprocessing/10-failedsubjectslist.py
python preprocessing/11-deletefailed.py
python preprocessing/12-spatialnormalisationrerun-usingants.py
# If 12 is too slow:
python preprocessing/13-spatialnormalisationreruncostooslow-fsl-nonlinear.py
# If 13 is still too slow:
python preprocessing/14-stilltooslowsousedlinearfslinsteadofnonlinear.py
```

### Postprocessing & Segmentation

```bash
python Postprocessing-segmentationandqc/15-hippodeepbadresults.py
python Postprocessing-segmentationandqc/16-hsf-fslraninpath.py
python Postprocessing-segmentationandqc/17-hsfresultstoobad.py
python Postprocessing-segmentationandqc/18-hsffinalresults.py
```

---

## Notes

- Scripts 12, 13, and 14 are **alternative re-run strategies** — you only need to run the one that works in your compute environment.
- Scripts 15 and 17 document **failed approaches** and are kept for reproducibility — they do not need to be re-run.
- The `.txt` files (15-1, 17-1) contain terminal commands and process notes, not Python scripts.
- All paths inside scripts may need to be updated to match your local directory structure before running.

---

## Dataset

This pipeline was developed for the **ADNI (Alzheimer's Disease Neuroimaging Initiative)** dataset. Access to ADNI data requires registration at [adni.loni.usc.edu](https://adni.loni.usc.edu/).

---
