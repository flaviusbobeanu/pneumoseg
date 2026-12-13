"""Step 3: saving the PNG with the contour."""

from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from pneumoseg.overlay import CONTOUR_COLOR, contour, save_overlay, to_uint8


def test_contour_of_a_filled_square_is_its_border() -> None:
    mask = np.zeros((7, 7), dtype=np.bool_)
    mask[1:6, 1:6] = True  # 5x5 square
    edge = contour(mask)
    assert edge.sum() == 5 * 5 - 3 * 3  # the 3x3 inside is not edge
    assert not edge[3, 3]
    assert edge[1, 1]


def test_to_uint8_spans_0_to_255() -> None:
    out = to_uint8(np.array([[10.0, 20.0, 30.0]], dtype=np.float32))
    assert out.tolist() == [[0, 128, 255]]


def test_saves_an_rgb_png_of_the_same_size_with_red_contour(tmp_path: Path) -> None:
    image = np.zeros((8, 12), dtype=np.float32)
    mask = np.zeros((8, 12), dtype=np.bool_)
    mask[2:6, 3:9] = True
    before = image.copy()

    path = tmp_path / "overlay.png"
    save_overlay(image, mask, path)

    png = np.asarray(Image.open(path))
    assert png.shape == (8, 12, 3)
    assert tuple(png[2, 3]) == CONTOUR_COLOR  # a corner of the mask is on the contour
    assert tuple(png[0, 0]) == (0, 0, 0)  # outside the mask stays gray (here black)
    np.testing.assert_array_equal(image, before)  # original pixels untouched


def test_refuses_a_mask_of_another_shape(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="shape"):
        save_overlay(
            np.zeros((4, 4), dtype=np.float32),
            np.zeros((3, 3), dtype=np.bool_),
            tmp_path / "x.png",
        )
