# ADR-001: Dataset choice

- Status: Accepted
- Date: 2026-12-11
- Deciders: Flavius

## Context

Pneumoseg needs a public dataset to train and evaluate a model that segments
pneumothorax on chest X-rays (SPEC.md §1). The dataset choice drives
everything after it: the pixel pipeline, the split, the model and the demo.

Constraints:

- **Compute:** free GPUs only (Kaggle). The model has to train in 2D within
  that budget.
- **Format:** the app takes DICOM in and gives DICOM SEG out, so the training
  data should be real DICOM, not PNG exports.
- **Labels:** pixel-level masks, not only image-level labels.
- **Terms of use:** free for non-commercial research, and they must allow a
  public portfolio project to publish results.
- **Evaluation:** an external test set from a different hospital, to check
  whether the model generalizes and whether it learns shortcuts such as chest
  drains.

Options considered:

| Option | Modality / task | Fit |
|---|---|---|
| **SIIM-ACR Pneumothorax** (Kaggle 2019) | Chest X-ray, DICOM, pneumothorax masks | Matches the task directly |
| **LIDC-IDRI** | Chest CT, lung nodule annotations | Wrong modality (3D CT) and wrong finding |
| **BraTS** | Brain MRI, multi-sequence 3D, tumor masks | Wrong body part; 3D training does not fit the free GPU budget |
| **CheXlocalize** (Stanford AIMI) | Chest X-ray with expert contours for 10 findings, pneumothorax among them | Too small to train on; useful as an external test set |

What we know about the two chosen datasets:

- **SIIM-ACR:** DICOM images, masks given as run-length encoding (RLE). The
  images come from NIH ChestX-ray14 and were annotated at pixel level by SIIM
  and STR radiologists. The stage 2 training set has 12,047 images, with
  2,669 pneumothorax annotations.
- **CheXlocalize:** built on the CheXpert validation and test sets: 234 images
  from 200 patients (validation) and 668 images from 500 patients (test).
  Two board-certified radiologists drew the contours. CheXpert comes from
  Stanford, a different hospital from the NIH source of SIIM-ACR.
- **Chest drain labels:** neither dataset ships its own. Crowd-sourced drain
  labels exist for 3,543 NIH ChestX-ray14 pneumothorax cases and 972 CheXpert
  cases (reused in "Slicing Through Bias", Olesen et al. 2024). Since
  SIIM-ACR comes from NIH and CheXlocalize from CheXpert, these labels may
  cover some of our images.

## Decision

We will use **SIIM-ACR** for training, validation, calibration and the
internal test split, and **CheXlocalize** only for external validation, run
locally.

## Consequences

**What we gain**

- One 2D X-ray task with pixel masks, so the model fits the free GPU budget.
- DICOM inputs, so the pixel pipeline (Modality LUT, VOI LUT, MONOCHROME1) is
  tested on real data.
- A well-known benchmark: results can be compared with the Kaggle leaderboard
  and with published papers.
- An external test set from a different hospital, which shows whether the
  model holds up outside SIIM-ACR.

**What we lose or accept**

- Only one finding (pneumothorax) and one modality. Other diseases and CT/MRI
  are out of scope (SPEC.md §6).
- CheXlocalize images cannot appear anywhere public (demo, README, repo).
  Only aggregate metrics are published.
- CheXlocalize is small, and only part of it is pneumothorax. External
  confidence intervals will be wide, so external results are reported, not
  used as a target (SPEC.md §7).

**What still needs checking**

- **SIIM-ACR `PatientID`:** whether it groups images per patient or is unique
  per image. If it is unique per image, a true patient-level split cannot be
  guaranteed. To be settled in ADR-008 (PNE-30).
- **SIIM-ACR positives:** whether 2,669 counts positive images or masks
  (some images have several masks). Count unique positive `ImageId`s in
  `train-rle.csv` (PNE-29).
- **CheXlocalize pneumothorax count** in validation and test: run
  `count_segs.py` from the cheXlocalize repo (PNE-48).
- **Terms of use:** read the Kaggle competition rules for SIIM-ACR and the
  Stanford AIMI research use agreement for CheXlocalize, and confirm both
  allow publishing aggregate results from a public portfolio project.
- **Pixel properties** across SIIM-ACR (bit depth, MONOCHROME1 vs 2, burned-in
  markers): PNE-28, PNE-31.
- **Chest drain shortcut:** reuse the public NIH/CheXpert drain labels if they
  match our images, otherwise label a sample by hand, then report results with
  and without drains in the external validation (PNE-48).

## References

- SIIM-ACR Pneumothorax Segmentation: https://www.kaggle.com/c/siim-acr-pneumothorax-segmentation
- CheXlocalize: https://aimi.stanford.edu/datasets/chexlocalize and https://github.com/rajpurkarlab/cheXlocalize
- Olesen et al., "Slicing Through Bias", 2024: https://arxiv.org/abs/2406.12142
