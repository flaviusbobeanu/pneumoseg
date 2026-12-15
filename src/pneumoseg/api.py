"""HTTP API: the door through which the website talks to the model.

Run locally with: uv run uvicorn pneumoseg.api:app --reload
Then open http://localhost:8000/docs for an interactive page.
"""

from io import BytesIO
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from pneumoseg import __version__
from pneumoseg.io.dicom import read_pixels
from pneumoseg.models import fake

MAX_UPLOAD_BYTES = 50 * 1024 * 1024  # a chest X-ray DICOM is usually 0.5-30 MB

app = FastAPI(
    title="Pneumoseg API",
    version=__version__,
    description="Research prototype, not a medical device. Not for clinical use.",
)


class Health(BaseModel):
    status: str
    version: str


class PredictResult(BaseModel):
    model: str  # which model answered: "fake" for now
    probability: float  # probability of pneumothorax, in [0, 1]
    height: int  # image size in pixels
    width: int
    mask_pixels: int  # how many pixels the model marked


@app.get("/health")
def health() -> Health:
    """Answers "ok" if the API is running. Used by Docker and by monitoring."""
    return Health(status="ok", version=__version__)


@app.post("/predict")
def predict(file: Annotated[UploadFile, File(description="a .dcm file")]) -> PredictResult:
    """Run the model on one uploaded DICOM image."""
    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="file larger than 50 MB")
    try:
        image = read_pixels(BytesIO(data))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    prediction = fake.predict(image)
    height, width = image.shape
    return PredictResult(
        model="fake",
        probability=prediction.probability,
        height=height,
        width=width,
        mask_pixels=int(prediction.mask.sum()),
    )
