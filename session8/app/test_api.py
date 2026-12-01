import hashlib
import json
import logging

import pytest
from fastapi.testclient import TestClient

from main import app, bundle

client = TestClient(app)


def test_health_and_identity():
    assert client.get("/health").json() == {"status": "ok"}
    manifest = json.loads((bundle / "manifest.json").read_text())
    identity = client.get("/version").json()
    assert identity["model_version"] == manifest["model_version"]
    assert identity["dataset_sha256"] == manifest["dataset_sha256"]
    assert identity["model_sha256"] == hashlib.sha256((bundle / "model.joblib").read_bytes()).hexdigest()
    assert identity["source_revision"]


@pytest.mark.parametrize(("message", "label"), [
    ("Can we meet in the classroom at five today?", "ham"),
    ("Congratulations! Claim your FREE cash prize now! Text WIN to collect your cash reward now.", "spam"),
])
def test_synthetic_predictions(message, label, caplog):
    with caplog.at_level(logging.INFO):
        response = client.post("/predict", json={"message": message})
    assert response.status_code == 200
    assert response.json() == {"label": label}
    assert "prediction_served model_version=" in caplog.text
    assert message not in caplog.text


@pytest.mark.parametrize("payload", [{}, {"message": ""}, {"message": "   "}, {"message": 8},
                                    {"message": "synthetic-marker-" * 160}])
def test_validation_preserves_privacy(payload, caplog):
    with caplog.at_level(logging.INFO):
        response = client.post("/predict", json=payload)
    assert response.status_code == 422
    assert "synthetic-marker" not in response.text + caplog.text
    assert "prediction_served" not in caplog.text
