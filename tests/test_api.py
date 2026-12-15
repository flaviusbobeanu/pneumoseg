"""One test per endpoint, plus the errors /predict must handle."""

from pathlib import Path

from fastapi.testclient import TestClient
from pydicom import examples

from pneumoseg.api import app

client = TestClient(app)


def test_health_says_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_predict_returns_a_probability_for_a_dicom() -> None:
    dicom = Path(examples.get_path("ct")).read_bytes()
    response = client.post("/predict", files={"file": ("ct.dcm", dicom)})

    assert response.status_code == 200
    body = response.json()
    assert body["model"] == "fake"
    assert 0.0 <= body["probability"] <= 1.0
    assert (body["height"], body["width"]) == (128, 128)
    assert 0 <= body["mask_pixels"] <= 128 * 128


def test_predict_rejects_a_file_that_is_not_dicom() -> None:
    response = client.post("/predict", files={"file": ("notes.dcm", b"hello")})
    assert response.status_code == 400
    assert "not a DICOM file" in response.json()["detail"]


def test_predict_without_a_file_is_an_error() -> None:
    assert client.post("/predict").status_code == 422
