"""Opportunity / risk scoring model.

Design goals:
  * Reward *researchable* long-tail tokens: real liquidity, healthy momentum,
    a market cap small enough to still move but big enough to exit.
  * Penalise the classic long-tail traps: illiquidity, vertical pumps,
    extreme dilution (FDV >> market cap), concentrated holders, and live
    mint/freeze authorities on Solana.
  * Every point is explainable: reasons and flags are returned as text.

Scores are 0-100. This is a research triage tool, not financial advice.
"""
from __future__ import annotations

import math
from typing import Optional

from .models import ScoredToken, SolanaCheck, TokenSnapshot

STABLE_SYMBOLS = {"USDT", "USDC", "DAI", "USDS", "USDE", "FDUSD", "TUSD", "PYUSD",
                  "XUSD", "CGUSD", "IUSD", "USDON", "LISUSD"}
# Real-data lesson (2026-12-14 live capture): tokenized stocks and $1-pegged
# stablecoins rank as "calm, liquid, low dilution" and crowd out genuine
# long-tail tokens. They are a different asset class - filter them by name.
_TOKENIZED_STOCK_MARKERS = ("tokenized stock", "bstocks", "robinhood token")


def _is_pegged_stable(token: TokenSnapshot) -> bool:
    if token.symbol in STABLE_SYMBOLS:
        return True
    price = token.price_usd
    return bool(price and 0.98 <= price <= 1.02
                and ("USD" in token.symbol or "USD" in token.name.upper()))


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def sparkline_volatility_pct(prices: list[float]) -> Optional[float]:
    """Std-dev of per-step % returns in the 7d sparkline (pure, unit-tested).

    CoinGecko sparklines are roughly hourly, so this is a short-horizon
    jitter measure: calm tokens sit near 0.3-1%, manipulated ones spike.
    """
    returns = [
        100.0 * (b - a) / a
        for a, b in zip(prices, prices[1:])
        if a > 0 and b > 0
    ]
    if len(returns) < 8:
        return None
    mean = sum(returns) / len(returns)
    variance = sum((r - mean) ** 2 for r in returns) / len(returns)
    return round(math.sqrt(variance), 2)


def is_long_tail(
    token: TokenSnapshot,
    min_mcap: float = 1_000_000,
    max_mcap: float = 500_000_000,
    min_volume: float = 50_000,
) -> tuple[bool, str]:
    """Long-tail filter. Returns (keep, reason)."""
    if _is_pegged_stable(token):
        return False, "stablecoin"
    name_lower = token.name.lower()
    if any(marker in name_lower for marker in _TOKENIZED_STOCK_MARKERS):
        return False, "tokenized stock (different asset class)"
    if token.market_cap_usd is None:
        return False, "no market cap data"
    if token.market_cap_usd < min_mcap:
        return False, f"market cap below ${min_mcap:,.0f}"
    if token.market_cap_usd > max_mcap:
        return False, f"market cap above ${max_mcap:,.0f} (not long-tail)"
    if (token.volume_24h_usd or 0) < min_volume:
        return False, f"24h volume below ${min_volume:,.0f}"
    return True, "passes long-tail filter"


def score_token(token: TokenSnapshot, solana: Optional[SolanaCheck] = None) -> ScoredToken:
    reasons: list[str] = []
    flags: list[str] = []
    opportunity = 0.0
    risk = 0.0

    # --- Liquidity: turnover = volume / market cap (0-30 opportunity) ---
    turnover = token.turnover
    if turnover is None:
        risk += 20
        flags.append("No liquidity data (volume/market cap unavailable)")
    elif turnover >= 0.10:
        opportunity += 30
        reasons.append(f"Strong liquidity: 24h turnover {turnover:.0%} of market cap")
    elif turnover >= 0.03:
        opportunity += 22
        reasons.append(f"Decent liquidity: 24h turnover {turnover:.0%}")
    elif turnover >= 0.01:
        opportunity += 12
        risk += 10
        flags.append(f"Thin liquidity: 24h turnover only {turnover:.1%}")
    else:
        opportunity += 3
        risk += 25
        flags.append(f"Illiquid: 24h turnover {turnover:.2%} - exits will move price")

    # --- Market-cap sweet spot (0-20 opportunity) ---
    mcap = token.market_cap_usd or 0
    if 5_000_000 <= mcap <= 150_000_000:
        opportunity += 20
        reasons.append(f"Market cap ${mcap / 1e6:.1f}M in the long-tail sweet spot")
    elif 1_000_000 <= mcap < 5_000_000:
        opportunity += 10
        risk += 12
        flags.append(f"Very small market cap ${mcap / 1e6:.1f}M - fragile")
    elif mcap > 150_000_000:
        opportunity += 10
        reasons.append(f"Market cap ${mcap / 1e6:.0f}M - larger, less upside convexity")

    # --- Momentum: healthy trend rewarded, vertical pump penalised (0-30) ---
    ch7 = token.change_7d_pct
    ch24 = token.change_24h_pct
    if ch7 is not None:
        if 5 <= ch7 <= 60:
            opportunity += 20
            reasons.append(f"Healthy 7d momentum {ch7:+.1f}%")
        elif 60 < ch7 <= 150:
            opportunity += 10
            risk += 15
            flags.append(f"Hot 7d move {ch7:+.0f}% - late-entry risk")
        elif ch7 > 150:
            risk += 35
            flags.append(f"Vertical 7d pump {ch7:+.0f}% - classic exit-liquidity pattern")
        elif ch7 < -30:
            risk += 15
            flags.append(f"7d downtrend {ch7:+.0f}% - falling knife")
        else:
            opportunity += 6
    if ch24 is not None and ch24 > 80:
        risk += 20
        flags.append(f"24h spike {ch24:+.0f}% - likely news/manipulation driven")
    elif ch24 is not None and 2 <= ch24 <= 25:
        opportunity += 10
        reasons.append(f"Constructive 24h move {ch24:+.1f}%")

    # --- Dilution: FDV vs market cap (risk) ---
    fdv_ratio = token.fdv_ratio
    if fdv_ratio is not None:
        if fdv_ratio >= 4:
            risk += 20
            flags.append(f"Heavy dilution ahead: FDV is {fdv_ratio:.1f}x market cap")
        elif fdv_ratio >= 2:
            risk += 10
            flags.append(f"Moderate dilution: FDV is {fdv_ratio:.1f}x market cap")
        else:
            opportunity += 5
            reasons.append(f"Low dilution overhang: FDV {fdv_ratio:.1f}x market cap")

    # --- Distance from ATH: room to run vs dead chart (0-15 opportunity) ---
    ath = token.ath_change_pct
    if ath is not None:
        if -70 <= ath <= -25:
            opportunity += 15
            reasons.append(f"{ath:.0f}% below ATH - room to recover if thesis holds")
        elif ath < -85:
            risk += 15
            flags.append(f"{ath:.0f}% below ATH - possibly abandoned")
        elif ath > -10:
            risk += 8
            flags.append("Near all-time high - poor entry asymmetry")

    # --- Attention + short-horizon volatility (CoinGecko trending/sparkline) ---
    if token.trending:
        opportunity += 5
        reasons.append("On CoinGecko trending right now - attention is arriving")
    volatility = sparkline_volatility_pct(token.sparkline_7d)
    if volatility is not None:
        if volatility >= 4.0:
            risk += 18
            flags.append(
                f"Extreme 7d sparkline volatility ({volatility:.1f}% per step) - "
                "erratic/manipulated price action"
            )
        elif volatility >= 2.0:
            risk += 8
            flags.append(f"High 7d sparkline volatility ({volatility:.1f}% per step)")
        elif volatility <= 0.8:
            reasons.append(f"Calm 7d price action (volatility {volatility:.2f}% per step)")

    # --- Solana on-chain risk (when checked) ---
    if solana is not None:
        if not solana.ok:
            flags.append(f"Solana check unavailable: {solana.error}")
            risk += 5
        else:
            if solana.mint_authority:
                risk += 25
                flags.append("Mint authority still active - supply can be inflated")
            if solana.freeze_authority:
                risk += 15
                flags.append("Freeze authority still active - accounts can be frozen")
            conc = solana.top10_concentration_pct
            if conc is not None:
                if conc >= 60:
                    risk += 30
                    flags.append(f"Top-10 wallets hold {conc:.0f}% of supply")
                elif conc >= 40:
                    risk += 18
                    flags.append(f"Top-10 wallets hold {conc:.0f}% of supply")
                elif conc >= 25:
                    risk += 8
                    flags.append(f"Top-10 concentration {conc:.0f}% - watch whales")
                else:
                    reasons.append(f"Healthy holder spread: top-10 hold {conc:.0f}%")

    opportunity = _clamp(opportunity)
    risk = _clamp(risk)

    if risk >= 60 or (ch7 is not None and ch7 > 150):
        verdict = "AVOID - HIGH RISK"
    elif opportunity >= 55 and risk < 40:
        verdict = "RESEARCH CANDIDATE"
    else:
        verdict = "WATCH"

    return ScoredToken(
        token=token,
        opportunity_score=round(opportunity, 1),
        risk_score=round(risk, 1),
        verdict=verdict,
        reasons=reasons,
        risk_flags=flags,
        solana=solana,
    )


def log_scale_note(value: float) -> str:
    """Helper kept for report annotations."""
    return f"10^{math.log10(value):.1f}" if value > 0 else "n/a"
