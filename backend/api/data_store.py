"""Loading and persisting the active readings dataset."""
from __future__ import annotations

import json

from django.conf import settings

from .classifier import classify_readings


def load_raw_readings() -> list[dict]:
    """Read the active Readings JSON file from disk."""
    path = settings.READINGS_FILE
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return data if isinstance(data, list) else []


def load_classified():
    """Convenience: load + classify in one call."""
    return classify_readings(load_raw_readings())


def save_raw_readings(raw_readings: list[dict]) -> None:
    """Persist a new readings dataset, becoming the active dataset."""
    settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(settings.READINGS_FILE, "w", encoding="utf-8") as fh:
        json.dump(raw_readings, fh, indent=2)
