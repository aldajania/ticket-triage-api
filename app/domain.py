"""Domain logic - Software Engineering Practices for AI Systems (SDAIA Academy) | Abdullrhman Aldajani."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol

PRIORITY_THRESHOLD = 0.5


@dataclass(frozen=True)
class TicketInput:
    """Validated domain input for ticket priority scoring."""

    hours_open: float
    followups: int
    service_interrupted: bool


@dataclass(frozen=True)
class PriorityDecision:
    """Domain decision returned by priority evaluation."""

    priority: Literal["normal", "high"]
    score: float
    model_version: str


class ScoreProvider(Protocol):
    """Protocol providing a priority score in [0.0, 1.0]."""

    model_version: str

    def score(
        self,
        *,
        hours_open: float,
        followups: int,
        service_interrupted: bool,
    ) -> float:
        """Compute priority score."""


def predict_ticket_priority(
    ticket: TicketInput, scorer: ScoreProvider
) -> PriorityDecision:
    """Evaluate priority label from model score and threshold."""
    raw_score = scorer.score(
        hours_open=ticket.hours_open,
        followups=ticket.followups,
        service_interrupted=ticket.service_interrupted,
    )
    bounded_score = max(0.0, min(1.0, float(raw_score)))
    priority: Literal["normal", "high"] = (
        "high" if bounded_score >= PRIORITY_THRESHOLD else "normal"
    )
    return PriorityDecision(
        priority=priority,
        score=bounded_score,
        model_version=scorer.model_version,
    )
