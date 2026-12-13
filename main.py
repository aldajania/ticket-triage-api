"""FastAPI service boundary - Software Engineering Practices for AI Systems (SDAIA Academy) | Abdullrhman Aldajani."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictFloat, StrictInt

from app.domain import TicketInput, predict_ticket_priority
from app.model_adapter import JsonLinearModelAdapter, ModelUnavailableError
from app.settings import Settings, get_settings


class TicketRequest(BaseModel):
    """Strict input contract for POST /v1/predict."""

    model_config = ConfigDict(extra="forbid")

    hours_open: StrictInt | StrictFloat = Field(
        ...,
        ge=0,
        le=720,
        description="Hours the ticket has been open (0 to 720; fractional hours allowed).",
    )
    followups: StrictInt = Field(
        ...,
        ge=0,
        le=30,
        description="Whole-number follow-up count (0 to 30; strings and decimals rejected).",
    )
    service_interrupted: StrictBool = Field(
        ...,
        description="Strict JSON boolean (true or false; integer 1 is rejected).",
    )


class TicketResponse(BaseModel):
    """Stable output contract for POST /v1/predict."""

    model_config = ConfigDict(extra="forbid")

    priority: Literal["normal", "high"]
    score: float
    model_version: str


def create_app(settings: Settings | None = None) -> FastAPI:
    """Create and configure the FastAPI app, loading the model at startup."""
    active_settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.settings = active_settings
        try:
            app.state.scorer = JsonLinearModelAdapter.from_path(
                active_settings.model_path
            )
            app.state.model_error = None
        except ModelUnavailableError as exc:
            app.state.scorer = None
            app.state.model_error = str(exc)
        yield

    app = FastAPI(
        title="Software Engineering Practices for AI Systems",
        description="Author: Abdullrhman Aldajani | Organization: SDAIA Academy",
        version="1.0.0",
        lifespan=lifespan,
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready")
    def ready(request: Request) -> dict[str, str]:
        scorer = getattr(request.app.state, "scorer", None)
        if scorer is None:
            raise HTTPException(status_code=503, detail="Model is unavailable.")
        return {"status": "ready", "model_version": scorer.model_version}

    @app.post("/v1/predict", response_model=TicketResponse)
    def predict(payload: TicketRequest, request: Request) -> TicketResponse:
        scorer = getattr(request.app.state, "scorer", None)
        if scorer is None:
            raise HTTPException(status_code=503, detail="Model is unavailable.")
        result = predict_ticket_priority(
            TicketInput(
                hours_open=float(payload.hours_open),
                followups=payload.followups,
                service_interrupted=payload.service_interrupted,
            ),
            scorer,
        )
        return TicketResponse(
            priority=result.priority,
            score=result.score,
            model_version=result.model_version,
        )

    return app


app = create_app()
