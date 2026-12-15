"""Step 1: reading a DICOM file."""

from io import BytesIO
from pathlib import Path

import numpy as np
import pytest
from pydicom import examples

from pneumoseg.io.dicom import read_pixels


def test_reads_a_grayscale_dicom_as_2d_float() -> None:
    image = read_pixels(examples.get_path("ct"))  # 128x128 CT slice bundled with pydicom
    assert image.shape == (128, 128)
    assert image.dtype == np.float32
    assert image.max() > image.min()  # real pixel values, not a blank image


def test_reads_from_an_open_binary_file() -> None:
    with open(examples.get_path("ct"), "rb") as f:
        image = read_pixels(BytesIO(f.read()))  # like an HTTP upload held in memory
    assert image.shape == (128, 128)


def test_rejects_a_color_image() -> None:
    with pytest.raises(ValueError, match="grayscale"):
        read_pixels(examples.get_path("rgb_color"))


def test_rejects_a_file_that_is_not_dicom(tmp_path: Path) -> None:
    not_dicom = tmp_path / "notes.dcm"
    not_dicom.write_text("hello")
    with pytest.raises(ValueError, match="not a DICOM file"):
        read_pixels(not_dicom)
