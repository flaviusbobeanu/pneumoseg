"""Draw a mask's contour on top of the image and save it as a PNG."""

from pathlib import Path

import numpy as np
import numpy.typing as npt
from PIL import Image

CONTOUR_COLOR = (255, 0, 0)  # red


def to_uint8(image: npt.NDArray[np.float32]) -> npt.NDArray[np.uint8]:
    """Stretch the image to 0..255 for display (min -> 0, max -> 255)."""
    low, high = float(image.min()), float(image.max())
    if high == low:
        return np.zeros(image.shape, dtype=np.uint8)
    scaled = (image - low) / (high - low) * 255.0
    return np.round(scaled).astype(np.uint8)


def contour(mask: npt.NDArray[np.bool_]) -> npt.NDArray[np.bool_]:
    """Return the mask's edge: mask pixels that touch a non-mask pixel (4 neighbours)."""
    padded = np.pad(mask, 1, constant_values=False)
    interior = (
        padded[:-2, 1:-1]  # pixel above is in the mask
        & padded[2:, 1:-1]  # pixel below
        & padded[1:-1, :-2]  # pixel to the left
        & padded[1:-1, 2:]  # pixel to the right
    )
    return mask & ~interior


def save_overlay(image: npt.NDArray[np.float32], mask: npt.NDArray[np.bool_], path: Path) -> None:
    """Save the image in gray with the mask's contour in red. The input image is not changed."""
    if image.shape != mask.shape:
        raise ValueError(f"image shape {image.shape} != mask shape {mask.shape}")
    gray = to_uint8(image)
    rgb = np.stack([gray, gray, gray], axis=-1)  # a new array: the original stays untouched
    rgb[contour(mask)] = CONTOUR_COLOR
    Image.fromarray(rgb).save(path)
