"""Read the pixels of a single-frame grayscale DICOM image."""

from pathlib import Path

import numpy as np
import numpy.typing as npt
import pydicom
from pydicom.errors import InvalidDicomError


def read_pixels(path: Path) -> npt.NDArray[np.float32]:
    """Return the stored pixel values of a DICOM file as a 2D float32 array.

    The values are the raw stored values: no Modality LUT, no windowing and no
    MONOCHROME1 inversion yet. That is the pixel pipeline of PNE-28.

    Raises ValueError if the file is not DICOM or not a single-frame grayscale image,
    and OSError if it cannot be opened.
    """
    try:
        ds = pydicom.dcmread(path)
    except InvalidDicomError as error:
        raise ValueError(f"{path}: not a DICOM file") from error
    if "PixelData" not in ds:
        raise ValueError(f"{path}: no pixel data in this DICOM file")
    if ds.PhotometricInterpretation not in ("MONOCHROME1", "MONOCHROME2"):
        raise ValueError(f"{path}: expected a grayscale image, got {ds.PhotometricInterpretation}")
    pixels = ds.pixel_array
    if pixels.ndim != 2:
        raise ValueError(f"{path}: expected one 2D frame, got shape {pixels.shape}")
    return pixels.astype(np.float32)
