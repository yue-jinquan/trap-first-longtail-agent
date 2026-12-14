"""Core data models for the long-tail token research agent."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class TokenSnapshot:
    """One token as seen by the discovery step (CoinGecko-shaped)."""

    id: str
    symbol: str
    name: str
    price_usd: Optional[float] = None
    market_cap_usd: Optional[float] = None
    fdv_usd: Optional[float] = None
    volume_24h_usd: Optional[float] = None
    change_24h_pct: Optional[float] = None
    change_7d_pct: Optional[float] = None
    change_30d_pct: Optional[float] = None
    ath_change_pct: Optional[float] = None
    market_cap_rank: Optional[int] = None
    # Solana mint address, when known (CoinGecko platform data or manual input).
    solana_mint: Optional[str] = None
    # Pre-computed on-chain metrics, only used in SAMPLE mode.
    solana_sample: Optional[dict[str, Any]] = None
    source: str = "coingecko"
    trending: bool = False  # on CoinGecko /search/trending right now
    sparkline_7d: list[float] = field(default_factory=list)  # hourly-ish prices

    @property
    def turnover(self) -> Optional[float]:
        """24h volume / market cap. A rough liquidity proxy."""
        if self.volume_24h_usd and self.market_cap_usd:
            return self.volume_24h_usd / self.market_cap_usd
        return None

    @property
    def fdv_ratio(self) -> Optional[float]:
        """FDV / market cap. High values mean heavy future dilution."""
        if self.fdv_usd and self.market_cap_usd:
            return self.fdv_usd / self.market_cap_usd
        return None


@dataclass
class SolanaCheck:
    """Read-only on-chain risk signals for one Solana mint."""

    mint: str
    ok: bool = False
    error: Optional[str] = None
    decimals: Optional[int] = None
    supply_ui: Optional[float] = None
    mint_authority: Optional[str] = None
    freeze_authority: Optional[str] = None
    top10_concentration_pct: Optional[float] = None
    largest_account_pct: Optional[float] = None
    sampled: bool = False  # True when the numbers come from SAMPLE data
    note: Optional[str] = None  # partial-result note (e.g. RPC rate limit)


@dataclass
class ScoredToken:
    token: TokenSnapshot
    opportunity_score: float  # 0-100, higher = more interesting to research
    risk_score: float  # 0-100, higher = riskier
    verdict: str  # RESEARCH CANDIDATE / WATCH / AVOID - HIGH RISK
    reasons: list[str] = field(default_factory=list)
    risk_flags: list[str] = field(default_factory=list)
    solana: Optional[SolanaCheck] = None

    @property
    def composite(self) -> float:
        """Ranking key: opportunity discounted by risk."""
        return round(self.opportunity_score * (1 - self.risk_score / 200), 2)
