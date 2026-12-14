"""Weekly watchlist persistence: what changed since the last run?

This is what makes the agent worth re-running next week: it remembers the
previous ranked list and reports new entrants, dropouts and verdict changes
instead of a static one-off snapshot.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .models import ScoredToken


def snapshot(ranked: list[ScoredToken], sample_mode: bool,
             mode: str | None = None) -> dict[str, Any]:
    mode = mode or ("sample" if sample_mode else "live")
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sample_mode": mode == "sample",
        "data_mode": mode,
        "tokens": [
            {
                "id": s.token.id,
                "symbol": s.token.symbol,
                "verdict": s.verdict,
                "opportunity_score": s.opportunity_score,
                "risk_score": s.risk_score,
                "price_usd": s.token.price_usd,
            }
            for s in ranked
        ],
    }


def diff(previous: dict[str, Any] | None, current: dict[str, Any]) -> list[str]:
    """Human-readable changes between two snapshots (pure, unit-tested)."""
    prev_mode = previous.get("data_mode") if previous else None
    if not previous or (prev_mode and prev_mode != current.get("data_mode")) \
            or previous.get("sample_mode") != current.get("sample_mode"):
        return ["No comparable previous run - this run becomes the baseline."]
    prev = {t["id"]: t for t in previous.get("tokens", [])}
    cur = {t["id"]: t for t in current.get("tokens", [])}
    changes: list[str] = []
    for token_id, tok in cur.items():
        if token_id not in prev:
            changes.append(f"NEW {tok['symbol']} entered the list ({tok['verdict']})")
        elif prev[token_id]["verdict"] != tok["verdict"]:
            changes.append(
                f"CHANGED {tok['symbol']}: {prev[token_id]['verdict']} -> {tok['verdict']}"
            )
    for token_id, tok in prev.items():
        if token_id not in cur:
            changes.append(f"DROPPED {tok['symbol']} left the list (was {tok['verdict']})")
    return changes or ["No changes since the previous run."]


def load(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def save(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
