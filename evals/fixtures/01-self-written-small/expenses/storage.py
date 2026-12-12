"""JSON persistence helpers for expense-cli."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_expenses(data_file: Path) -> list[dict[str, Any]]:
    """Load expense records from a JSON file, returning [] if missing."""
    if not data_file.exists():
        return []
    raw = data_file.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    return json.loads(raw)


def save_expenses(data_file: Path, records: list[dict[str, Any]]) -> None:
    """Persist expense records cleanly as formatted JSON."""
    data_file.parent.mkdir(parents=True, exist_ok=True)
    data_file.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
