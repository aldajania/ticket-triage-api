"""Unit tests for the prediction use case - Software Engineering Practices for AI Systems (SDAIA Academy) | Abdullrhman Aldajani."""

from __future__ import annotations

from app.domain import TicketInput, predict_ticket_priority


class DummyModel:
    """Controlled test double returning a fixed score."""

    def __init__(self, fixed_score: float, version: str = "dummy-v1") -> None:
        self._fixed_score = fixed_score
        self.model_version = version

    def score(
        self,
        *,
        hours_open: float,
        followups: int,
        service_interrupted: bool,
    ) -> float:
        return self._fixed_score


def test_threshold_boundary_normal_and_high() -> None:
    ticket = TicketInput(hours_open=2, followups=0, service_interrupted=False)

    below = predict_ticket_priority(ticket, DummyModel(0.499))
    assert below.priority == "normal"
    assert below.score == 0.499
    assert below.model_version == "dummy-v1"

    at_threshold = predict_ticket_priority(ticket, DummyModel(0.5))
    assert at_threshold.priority == "high"
    assert at_threshold.score == 0.5
    assert at_threshold.model_version == "dummy-v1"
