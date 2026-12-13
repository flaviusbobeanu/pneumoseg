"""Step 2: the fake model."""

import numpy as np

from pneumoseg.models import fake


def test_mask_has_the_image_shape_and_marks_bright_pixels() -> None:
    image = np.zeros((10, 20), dtype=np.float32)
    image[2:4, 5:8] = 100.0  # a small bright square
    prediction = fake.predict(image)
    assert prediction.mask.shape == image.shape
    assert prediction.mask.dtype == np.bool_
    assert prediction.mask.sum() == 2 * 3  # exactly the bright square
    assert 0.0 <= prediction.probability <= 1.0


def test_flat_image_gives_an_empty_mask() -> None:
    prediction = fake.predict(np.full((5, 5), 7.0, dtype=np.float32))
    assert not prediction.mask.any()


def test_does_not_change_the_input_image() -> None:
    image = np.arange(25, dtype=np.float32).reshape(5, 5)
    before = image.copy()
    fake.predict(image)
    np.testing.assert_array_equal(image, before)
