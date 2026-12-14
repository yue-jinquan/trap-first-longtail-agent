"""Minimal CoinGecko client (stdlib only).

Key handling:
  * COINGECKO_API_KEY env var, never hard-coded, never logged.
  * COINGECKO_API_PLAN=demo (default) -> api.coingecko.com + x-cg-demo-api-key
  * COINGECKO_API_PLAN=pro            -> pro-api.coingecko.com + x-cg-pro-api-key
  * No key: the request is still attempted keyless; CoinGecko may reject it,
    in which case the caller falls back to clearly-labelled SAMPLE data.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Optional

from .models import TokenSnapshot

BASE_URLS = {
    "demo": "https://api.coingecko.com/api/v3",
    "pro": "https://pro-api.coingecko.com/api/v3",
}
HEADER_NAMES = {
    "demo": "x-cg-demo-api-key",
    "pro": "x-cg-pro-api-key",
}


class CoinGeckoError(RuntimeError):
    pass


class CoinGeckoClient:
    def __init__(
        self,
        api_key: Optional[str] = None,
        plan: Optional[str] = None,
        timeout: float = 12.0,
    ) -> None:
        self.api_key = api_key if api_key is not None else os.environ.get("COINGECKO_API_KEY")
        self.plan = (plan or os.environ.get("COINGECKO_API_PLAN", "demo")).lower()
        if self.plan not in BASE_URLS:
            raise ValueError(f"COINGECKO_API_PLAN must be one of {sorted(BASE_URLS)}")
        self.timeout = timeout

    @property
    def has_key(self) -> bool:
        return bool(self.api_key)

    def headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json", "User-Agent": "longtail-research-agent/0.1"}
        if self.api_key:
            headers[HEADER_NAMES[self.plan]] = self.api_key
        return headers

    def _get(self, path: str, params: dict[str, Any]) -> Any:
        url = f"{BASE_URLS[self.plan]}{path}?{urllib.parse.urlencode(params)}"
        request = urllib.request.Request(url, headers=self.headers())
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            hint = ""
            if exc.code in (401, 403):
                hint = " (missing/invalid API key for this plan?)"
            elif exc.code == 429:
                hint = " (rate limited; wait or use a key with a higher limit)"
            raise CoinGeckoError(f"CoinGecko HTTP {exc.code}{hint}") from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise CoinGeckoError(f"CoinGecko request failed: {exc}") from exc

    def get_markets_raw(
        self, vs_currency: str = "usd", per_page: int = 250, page: int = 1
    ) -> list[dict[str, Any]]:
        """GET /coins/markets, one page, raw payload (for --save-cache-dir)."""
        payload = self._get(
            "/coins/markets",
            {
                "vs_currency": vs_currency,
                "order": "market_cap_desc",
                "per_page": per_page,
                "page": page,
                "sparkline": "true",
                "price_change_percentage": "24h,7d,30d",
            },
        )
        if not isinstance(payload, list):
            raise CoinGeckoError("Unexpected /coins/markets payload shape")
        return payload

    def get_markets(
        self, vs_currency: str = "usd", per_page: int = 250, page: int = 1
    ) -> list[TokenSnapshot]:
        """GET /coins/markets, one page, ordered by market cap desc."""
        return [parse_market(item) for item in
                self.get_markets_raw(vs_currency, per_page, page)]

    def discover_long_tail(
        self, vs_currency: str = "usd", pages: tuple[int, ...] = (2, 3)
    ) -> list[TokenSnapshot]:
        """Fetch market pages beyond the top 250: the long tail lives there."""
        tokens: list[TokenSnapshot] = []
        for page in pages:
            tokens.extend(self.get_markets(vs_currency=vs_currency, page=page))
        return tokens

    def get_trending_raw(self) -> Any:
        """GET /search/trending, raw payload (for --save-cache-dir)."""
        return self._get("/search/trending", {})

    def get_trending_ids(self) -> set[str]:
        """GET /search/trending (basic endpoint, Demo-key friendly)."""
        payload = self.get_trending_raw()
        ids = set()
        for row in (payload or {}).get("coins", []):
            coin_id = (row.get("item") or {}).get("id")
            if coin_id:
                ids.add(str(coin_id))
        return ids

    def get_solana_mint(self, coin_id: str) -> Optional[str]:
        """GET /coins/{id} and return the Solana contract address, if any."""
        payload = self._get(
            f"/coins/{urllib.parse.quote(coin_id)}",
            {
                "localization": "false",
                "tickers": "false",
                "market_data": "false",
                "community_data": "false",
                "developer_data": "false",
            },
        )
        platforms = (payload or {}).get("platforms") or {}
        mint = platforms.get("solana")
        return mint or None


def _num(value: Any) -> Optional[float]:
    return float(value) if isinstance(value, (int, float)) else None


def parse_market(item: dict[str, Any]) -> TokenSnapshot:
    """Map one /coins/markets row to a TokenSnapshot (pure, unit-tested)."""
    return TokenSnapshot(
        id=str(item.get("id", "")),
        symbol=str(item.get("symbol", "")).upper(),
        name=str(item.get("name", "")),
        price_usd=_num(item.get("current_price")),
        market_cap_usd=_num(item.get("market_cap")),
        fdv_usd=_num(item.get("fully_diluted_valuation")),
        volume_24h_usd=_num(item.get("total_volume")),
        change_24h_pct=_num(item.get("price_change_percentage_24h_in_currency"))
        if item.get("price_change_percentage_24h_in_currency") is not None
        else _num(item.get("price_change_percentage_24h")),
        change_7d_pct=_num(item.get("price_change_percentage_7d_in_currency")),
        change_30d_pct=_num(item.get("price_change_percentage_30d_in_currency")),
        ath_change_pct=_num(item.get("ath_change_percentage")),
        market_cap_rank=item.get("market_cap_rank"),
        source="coingecko",
        sparkline_7d=[
            float(p)
            for p in ((item.get("sparkline_in_7d") or {}).get("price") or [])
            if isinstance(p, (int, float)) and p > 0
        ],
    )
