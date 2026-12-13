"""Model adapter - Software Engineering Practices for AI Systems (SDAIA Academy) | Abdullrhman Aldajani."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Protocol


class ModelUnavailableError(RuntimeError):
    """Raised when the configured model artifact cannot be loaded or used."""


class PriorityScorer(Protocol):
    """Protocol implemented by model adapters and unit-test doubles."""

    model_version: str

    def score(
        self,
        *,
        hours_open: float,
        followups: int,
        service_interrupted: bool,
    ) -> float:
        """Return a model score in [0, 1]."""


class JsonLinearModelAdapter:
    """Scores tickets using a pre-fitted logistic regression JSON artifact."""

    def __init__(self, artifact: dict) -> None:
        required = {"model_version", "intercept", "weights"}
        if not isinstance(artifact, dict) or not required.issubset(artifact):
            raise ModelUnavailableError("Model artifact is missing required keys.")

        weights = artifact["weights"]
        for key in ("hours_open", "followups", "service_interrupted"):
            if key not in weights:
                raise ModelUnavailableError(f"Model artifact missing weight: {key}")

        self.model_version: str = str(artifact["model_version"])
        self._intercept: float = float(artifact["intercept"])
        self._w_hours: float = float(weights["hours_open"])
        self._w_followups: float = float(weights["followups"])
        self._w_interrupted: float = float(weights["service_interrupted"])

    @classmethod
    def from_path(cls, model_path: str | Path) -> "JsonLinearModelAdapter":
        path = Path(model_path)
        try:
            raw = path.read_text(encoding="utf-8")
            artifact = json.loads(raw)
        except (OSError, json.JSONDecodeError) as exc:
            raise ModelUnavailableError(f"Unable to load model from {path}") from exc
        return cls(artifact)

    def score(
        self,
        *,
        hours_open: float,
        followups: int,
        service_interrupted: bool,
    ) -> float:
        z = (
            self._intercept
            + self._w_hours * float(hours_open)
            + self._w_followups * float(followups)
            + self._w_interrupted * (1.0 if service_interrupted else 0.0)
        )
        prob = 1.0 / (1.0 + math.exp(-z))
        return round(prob, 6)
