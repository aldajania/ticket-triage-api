"""API boundary tests - Software Engineering Practices for AI Systems (SDAIA Academy) | Abdullrhman Aldajani."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.settings import Settings

NORMAL = {
    "hours_open": 2,
    "followups": 0,
    "service_interrupted": False,
}

INVALID_PAYLOADS = [
    {**NORMAL, "followups": "0"},
    {**NORMAL, "service_interrupted": 1},
    {**NORMAL, "hours_open": 721},
    {**NORMAL, "extra_field": True},
    {**NORMAL, "followups": 0.5},
]


def test_valid_prediction_returns_200_and_expected_fields() -> None:
    with TestClient(create_app()) as client:
        response = client.post("/v1/predict", json=NORMAL)
        assert response.status_code == 200
        body = response.json()
        assert set(body.keys()) == {"priority", "score", "model_version"}
        assert body["priority"] == "normal"
        assert body["score"] == 0.004084
        assert body["model_version"] == "synthetic-lr-v1"


@pytest.mark.parametrize("payload", INVALID_PAYLOADS)
def test_invalid_payload_returns_422(payload: dict) -> None:
    with TestClient(create_app()) as client:
        response = client.post("/v1/predict", json=payload)
        assert response.status_code == 422


def test_missing_model_keeps_health_200_and_ready_503() -> None:
    settings = Settings(model_path="model/does_not_exist.json")
    with TestClient(create_app(settings)) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 503
