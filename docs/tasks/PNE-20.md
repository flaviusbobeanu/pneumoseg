# PNE-20 · Minimal CLI: `pneumoseg predict x.dcm` with a fake model

- Linear: https://linear.app/pneumotorax/issue/PNE-20/minimal-cli-pneumoseg-predict-xdcm-with-a-fake-model
- Milestone: M1 · Live walking skeleton
- Labels: data, I write
- Branch: `flaviusbobeanu/pne-20-minimal-cli-pneumoseg-predict-xdcm`

**Why:** the first walking skeleton: a complete path from a DICOM file to a result,
even though the model is fake. Later milestones replace each piece.

**What to do:**

1. Read the DICOM file with `pydicom` and extract the pixel array.
2. The fake "model" returns an empty mask or a simple intensity threshold.
3. Save a PNG with the image and the contour overlaid.
4. Print a dummy probability (for example 0.5).
5. One test per step: reading, model, saving.

**Done when:**

- [ ] `pneumoseg predict x.dcm` produces a PNG from a real DICOM
- [ ] Tests pass locally and in CI
