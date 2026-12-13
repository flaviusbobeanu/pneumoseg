# Pneumoseg

[![CI](https://github.com/flaviusbobeanu/pneumoseg/actions/workflows/ci.yml/badge.svg)](https://github.com/flaviusbobeanu/pneumoseg/actions/workflows/ci.yml)

Pneumoseg is a research web app that takes chest X-rays in DICOM format,
segments regions of possible pneumothorax, highlights them on the image,
and reports a calibrated probability with an uncertainty contour.
It is trained on the public SIIM-ACR dataset and evaluated on an external
dataset (CheXlocalize). Results are exported as standard DICOM SEG/SR objects.

**Research prototype, not a medical device.** Not for clinical use.
