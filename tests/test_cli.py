"""The whole path: `pneumoseg predict x.dcm` -> PNG + probability."""

from pathlib import Path

import pytest
from PIL import Image
from pydicom import examples

from pneumoseg.cli import main


def test_predict_writes_a_png_and_prints_a_probability(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "out.png"
    exit_code = main(["predict", str(examples.get_path("ct")), "-o", str(output)])

    assert exit_code == 0
    assert Image.open(output).size == (128, 128)
    printed = capsys.readouterr().out
    assert "probability: 0.50" in printed
    assert str(output) in printed


def test_predict_fails_cleanly_on_a_missing_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["predict", str(tmp_path / "missing.dcm")])
    assert exit_code == 1
    assert "error:" in capsys.readouterr().err
