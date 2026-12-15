"""Read the pixels of a single-frame grayscale DICOM image."""

from pathlib import Path
from typing import BinaryIO

import numpy as np
import numpy.typing as npt
import pydicom
from pydicom.errors import InvalidDicomError


def read_pixels(source: Path | BinaryIO) -> npt.NDArray[np.float32]:
    """Return the stored pixel values of a DICOM file as a 2D float32 array.

    `source` is a path on disk or an open binary file (for example an HTTP upload).

    The values are the raw stored values: no Modality LUT, no windowing and no
    MONOCHROME1 inversion yet. That is the pixel pipeline of PNE-28.

    Raises ValueError if the file is not DICOM or not a single-frame grayscale image,
    and OSError if it cannot be opened.
    """
    name = source if isinstance(source, Path) else getattr(source, "name", "upload")
    try:
        ds = pydicom.dcmread(source)
    except InvalidDicomError as error:
        raise ValueError(f"{name}: not a DICOM file") from error
    if "PixelData" not in ds:
        raise ValueError(f"{name}: no pixel data in this DICOM file")
    photometric = ds.get("PhotometricInterpretation")
    if photometric not in ("MONOCHROME1", "MONOCHROME2"):
        raise ValueError(f"{name}: expected a grayscale image, got {photometric}")
    pixels = ds.pixel_array
    if pixels.ndim != 2:
        raise ValueError(f"{name}: expected one 2D frame, got shape {pixels.shape}")
    return pixels.astype(np.float32)
