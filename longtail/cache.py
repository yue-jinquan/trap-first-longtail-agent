"""Cached-live data mode: replay a real CoinGecko capture, no key needed.

Three data modes exist in this project and they are never blurred:

  * live         - fetched from CoinGecko right now (Demo key recommended)
  * cached-live  - real CoinGecko payloads captured earlier and saved to a
                   directory; replayed verbatim, labelled with capture time.
                   NOT sample data, and NOT real-time either.
  * sample       - built-in fictional tokens for offline demos/tests.

A cache directory holds the raw API payloads exactly as returned:

    markets_page2.json   GET /coins/markets?page=2 (list)
    markets_page3.json   GET /coins/markets?page=3 (list)
    trending.json        GET /search/trending (object, optional)
    solana_mints.json    optional {coin_id: mint} map resolved at capture
                         time, so Solana checks replay without extra calls
    cache_manifest.json  optional {"captured_at": iso8601, ...} written by
                         --save-cache-dir; without it, capture time falls
                         back to the newest file mtime in the directory.

Generate your own cache with your own key:

    COINGECKO_API_KEY=... python3 main.py --save-cache-dir my-cache
    python3 main.py --cache-dir my-cache
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from .coingecko import parse_market
from .models import TokenSnapshot

CACHED_BANNER = (
    "CACHED-LIVE DATA - real CoinGecko capture, replayed offline; "
    "not sample data, not real-time"
)

_MARKETS_RE = re.compile(r"^markets_page(\d+)\.json$")


@dataclass
class CacheData:
    tokens: list[TokenSnapshot]
    trending_ids: set[str] = field(default_factory=set)
    solana_mints: dict[str, str] = field(default_factory=dict)
    captured_at: Optional[datetime] = None
    files: list[str] = field(default_factory=list)

    @property
    def captured_label(self) -> str:
        if self.captured_at is None:
            return "capture time unknown"
        utc = self.captured_at.astimezone(timezone.utc)
        return utc.strftime("%Y-%m-%d %H:%M UTC")

    @property
    def source_note(self) -> str:
        return (
            f"cached-live CoinGecko capture ({', '.join(self.files)}), "
            f"captured {self.captured_label}; endpoints /coins/markets "
            f"(sparkline + 24h/7d/30d) and /search/trending"
        )


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_cache_dir(cache_dir: str | Path) -> CacheData:
    """Load a cache directory into tokens + metadata. Raises ValueError."""
    root = Path(cache_dir)
    if not root.is_dir():
        raise ValueError(f"cache directory not found: {root}")

    page_files = sorted(
        (p for p in root.iterdir() if _MARKETS_RE.match(p.name)),
        key=lambda p: int(_MARKETS_RE.match(p.name).group(1)),
    )
    if not page_files:
        raise ValueError(
            f"no markets_page<N>.json files in {root} - "
            "generate a cache first with --save-cache-dir"
        )

    tokens: list[TokenSnapshot] = []
    files: list[str] = []
    for path in page_files:
        payload = _read_json(path)
        if not isinstance(payload, list):
            raise ValueError(f"{path.name}: expected a JSON list from /coins/markets")
        tokens.extend(parse_market(item) for item in payload)
        files.append(path.name)

    trending_ids: set[str] = set()
    trending_path = root / "trending.json"
    if trending_path.exists():
        payload = _read_json(trending_path)
        for row in (payload or {}).get("coins", []):
            coin_id = (row.get("item") or {}).get("id")
            if coin_id:
                trending_ids.add(str(coin_id))
        files.append(trending_path.name)
    for tok in tokens:
        tok.trending = tok.id in trending_ids
        tok.source = "coingecko-cache"

    solana_mints: dict[str, str] = {}
    mints_path = root / "solana_mints.json"
    if mints_path.exists():
        raw = _read_json(mints_path)
        if isinstance(raw, dict):
            solana_mints = {str(k): str(v) for k, v in raw.items() if v}
        files.append(mints_path.name)
    for tok in tokens:
        if tok.id in solana_mints:
            tok.solana_mint = solana_mints[tok.id]

    captured_at: Optional[datetime] = None
    manifest_path = root / "cache_manifest.json"
    if manifest_path.exists():
        manifest = _read_json(manifest_path)
        stamp = (manifest or {}).get("captured_at")
        if stamp:
            try:
                captured_at = datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
            except ValueError:
                captured_at = None
        files.append(manifest_path.name)
    if captured_at is None:
        newest = max((root / name).stat().st_mtime for name in files)
        captured_at = datetime.fromtimestamp(newest, tz=timezone.utc)

    return CacheData(
        tokens=tokens,
        trending_ids=trending_ids,
        solana_mints=solana_mints,
        captured_at=captured_at,
        files=files,
    )


def save_cache_dir(
    cache_dir: str | Path,
    markets_by_page: dict[int, Any],
    trending_payload: Any = None,
    solana_mints: Optional[dict[str, str]] = None,
) -> Path:
    """Write raw payloads + manifest so the run can be replayed key-free."""
    root = Path(cache_dir)
    root.mkdir(parents=True, exist_ok=True)
    for page, payload in sorted(markets_by_page.items()):
        (root / f"markets_page{page}.json").write_text(
            json.dumps(payload), encoding="utf-8"
        )
    if trending_payload is not None:
        (root / "trending.json").write_text(
            json.dumps(trending_payload), encoding="utf-8"
        )
    if solana_mints:
        (root / "solana_mints.json").write_text(
            json.dumps(solana_mints, indent=2, sort_keys=True), encoding="utf-8"
        )
    manifest = {
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "source": "CoinGecko API",
        "endpoints": ["/coins/markets", "/search/trending"],
        "pages": sorted(markets_by_page),
        "note": "Real market data captured at captured_at. Replay with "
                "--cache-dir; it is not real-time and not sample data.",
    }
    (root / "cache_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return root
