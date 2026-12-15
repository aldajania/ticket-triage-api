"""Application settings - Software Engineering Practices for AI Systems (SDAIA Academy) | Abdullrhman Aldajani."""

from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_MODEL_PATH = "model/priority.json" if __import__("os").path.exists("model/priority.json") else "priority.json"


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    model_path: str = DEFAULT_MODEL_PATH


def get_settings() -> Settings:
    """Return runtime settings, reading MODEL_PATH if configured."""
    return Settings(model_path=os.getenv("MODEL_PATH", DEFAULT_MODEL_PATH))
