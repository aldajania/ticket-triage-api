"""Prediction use case and priority threshold - Software Engineering Practices for AI Systems (SDAIA Academy) | Abdullrhman Aldajani."""

from __future__ import annotations

from dataclasses import dataclass

from app.model_adapter import PriorityScorer

HIGH_PRIORITY_THRESHOLD = 0.5


@dataclass(frozen=True)
class TicketInput:
    """Validated domain representation of an incoming support ticket."""

    hours_open: float
    followups: int
    service_interrupted: bool


@dataclass(frozen=True)
class PriorityPrediction:
    """Domain output returned by the prediction use case."""

    priority: str
    score: float
    model_version: str


def classify_priority(score: float, threshold: float = HIGH_PRIORITY_THRESHOLD) -> str:
    """Apply the priority decision rule: score >= 0.5 -> 'high', else 'normal'."""
    return "high" if score >= threshold else "normal"


def predict_ticket_priority(
    ticket: TicketInput,
    scorer: PriorityScorer,
) -> PriorityPrediction:
    """Score the ticket via the adapter and apply the priority threshold."""
    score = scorer.score(
        hours_open=ticket.hours_open,
        followups=ticket.followups,
        service_interrupted=ticket.service_interrupted,
    )
    priority = classify_priority(score)
    return PriorityPrediction(
        priority=priority,
        score=score,
        model_version=scorer.model_version,
    )
