"""A fake model: same inputs and outputs as the real one, no learning.

It lets the whole path (DICOM -> model -> PNG) work before any model is trained.
"""

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

# Pixels above this fraction of the image's intensity range go into the mask.
THRESHOLD = 0.9
# A fixed "probability of pneumothorax". Meaningless on purpose.
DUMMY_PROBABILITY = 0.5


@dataclass(frozen=True)
class Prediction:
    mask: npt.NDArray[np.bool_]  # same height and width as the image
    probability: float  # in [0, 1]


def predict(image: npt.NDArray[np.float32]) -> Prediction:
    """Mark the brightest pixels as "pneumothorax" and return a fixed probability."""
    low, high = float(image.min()), float(image.max())
    if high == low:  # a flat image: nothing to mark
        mask = np.zeros(image.shape, dtype=np.bool_)
    else:
        mask = (image - low) / (high - low) > THRESHOLD
    return Prediction(mask=mask, probability=DUMMY_PROBABILITY)
