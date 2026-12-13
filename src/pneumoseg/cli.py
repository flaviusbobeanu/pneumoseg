"""Command line: `pneumoseg predict x.dcm`."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from pneumoseg.io.dicom import read_pixels
from pneumoseg.models import fake
from pneumoseg.overlay import save_overlay


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pneumoseg",
        description="Pneumothorax segmentation on chest X-rays. Research prototype, "
        "not a medical device.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    predict = commands.add_parser("predict", help="run the model on one DICOM file")
    predict.add_argument("dicom", type=Path, help="path to a .dcm file")
    predict.add_argument(
        "-o",
        "--output",
        type=Path,
        help="where to save the PNG (default: <input name>_overlay.png in the current folder)",
    )
    args = parser.parse_args(argv)

    output: Path = args.output or Path(f"{args.dicom.stem}_overlay.png")
    try:
        image = read_pixels(args.dicom)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    prediction = fake.predict(image)
    save_overlay(image, prediction.mask, output)

    print(f"probability: {prediction.probability:.2f} (fake model)")
    print(f"overlay: {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
