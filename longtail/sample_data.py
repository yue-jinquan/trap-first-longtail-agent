"""Fictional SAMPLE tokens so the full pipeline runs with no key / no network.

These tokens do not exist. Every report built from them is stamped
"SAMPLE DATA" and must never be presented as real market data.
"""
from __future__ import annotations

import math

from .models import TokenSnapshot

SAMPLE_BANNER = "SAMPLE DATA - fictional tokens, not real market data"


def _series(start: float, drift_pct: float, jitter_pct: float, seed: int) -> list[float]:
    """Deterministic fictional 7d sparkline (~hourly, 168 points)."""
    prices = []
    price = start
    for i in range(168):
        step = drift_pct / 168 + jitter_pct * math.sin(i * 1.7 + seed) / 100
        price = max(price * (1 + step), start * 0.01)
        prices.append(round(price, 8))
    return prices


def sample_tokens() -> list[TokenSnapshot]:
    tokens = [
        TokenSnapshot(
            id="sample-aurora-cat", symbol="ACAT", name="Aurora Cat (sample)",
            price_usd=0.042, market_cap_usd=18_500_000, fdv_usd=21_000_000,
            volume_24h_usd=2_900_000, change_24h_pct=6.4, change_7d_pct=18.2,
            change_30d_pct=44.0, ath_change_pct=-38.0, market_cap_rank=412,
            solana_mint="SAMPLE_MINT_ACAT",
            solana_sample={"mint_authority": None, "freeze_authority": None,
                           "top10_concentration_pct": 24.5, "largest_account_pct": 6.1},
            source="sample",
        ),
        TokenSnapshot(
            id="sample-harbor-ai", symbol="HBAI", name="Harbor AI (sample)",
            price_usd=0.61, market_cap_usd=96_000_000, fdv_usd=240_000_000,
            volume_24h_usd=11_400_000, change_24h_pct=-3.1, change_7d_pct=9.7,
            change_30d_pct=71.0, ath_change_pct=-22.0, market_cap_rank=268,
            solana_mint="SAMPLE_MINT_HBAI",
            solana_sample={"mint_authority": None, "freeze_authority": None,
                           "top10_concentration_pct": 31.0, "largest_account_pct": 9.4},
            source="sample",
        ),
        TokenSnapshot(
            id="sample-moon-lottery", symbol="MOONL", name="Moon Lottery (sample)",
            price_usd=0.0009, market_cap_usd=2_300_000, fdv_usd=9_000_000,
            volume_24h_usd=4_800_000, change_24h_pct=182.0, change_7d_pct=640.0,
            change_30d_pct=1_900.0, ath_change_pct=-4.0, market_cap_rank=733,
            solana_mint="SAMPLE_MINT_MOONL",
            solana_sample={"mint_authority": "SAMPLE_AUTHORITY",
                           "freeze_authority": "SAMPLE_AUTHORITY",
                           "top10_concentration_pct": 78.0, "largest_account_pct": 41.0},
            source="sample",
        ),
        TokenSnapshot(
            id="sample-quiet-dex", symbol="QDEX", name="Quiet DEX (sample)",
            price_usd=1.18, market_cap_usd=54_000_000, fdv_usd=58_000_000,
            volume_24h_usd=620_000, change_24h_pct=0.8, change_7d_pct=2.4,
            change_30d_pct=-6.0, ath_change_pct=-57.0, market_cap_rank=331,
            solana_mint="SAMPLE_MINT_QDEX",
            solana_sample={"mint_authority": None, "freeze_authority": None,
                           "top10_concentration_pct": 19.0, "largest_account_pct": 4.2},
            source="sample",
        ),
        TokenSnapshot(
            id="sample-ghost-chain", symbol="GHOST", name="Ghost Chain (sample)",
            price_usd=0.007, market_cap_usd=4_100_000, fdv_usd=4_100_000,
            volume_24h_usd=38_000, change_24h_pct=-12.0, change_7d_pct=-31.0,
            change_30d_pct=-68.0, ath_change_pct=-93.0, market_cap_rank=689,
            source="sample",
        ),
        TokenSnapshot(
            id="sample-sol-pets", symbol="SPET", name="Sol Pets (sample)",
            price_usd=0.15, market_cap_usd=27_000_000, fdv_usd=30_000_000,
            volume_24h_usd=3_600_000, change_24h_pct=11.0, change_7d_pct=-8.0,
            change_30d_pct=25.0, ath_change_pct=-45.0, market_cap_rank=388,
            solana_mint="SAMPLE_MINT_SPET",
            solana_sample={"mint_authority": None, "freeze_authority": None,
                           "top10_concentration_pct": 42.0, "largest_account_pct": 15.0},
            source="sample",
        ),
        TokenSnapshot(
            id="sample-stable-peg", symbol="USDS", name="Sample Dollar (sample)",
            price_usd=1.0, market_cap_usd=800_000_000, fdv_usd=800_000_000,
            volume_24h_usd=90_000_000, change_24h_pct=0.01, change_7d_pct=0.02,
            change_30d_pct=0.0, ath_change_pct=-0.1, market_cap_rank=41,
            source="sample",
        ),
        TokenSnapshot(
            id="sample-tiny-oracle", symbol="TORC", name="Tiny Oracle (sample)",
            price_usd=2.35, market_cap_usd=12_800_000, fdv_usd=19_000_000,
            volume_24h_usd=1_050_000, change_24h_pct=4.2, change_7d_pct=12.5,
            change_30d_pct=19.0, ath_change_pct=-64.0, market_cap_rank=455,
            solana_mint="SAMPLE_MINT_TORC",
            solana_sample={"mint_authority": None, "freeze_authority": None,
                           "top10_concentration_pct": 27.5, "largest_account_pct": 7.8},
            source="sample",
        ),
    ]
    profiles = {  # symbol: (7d drift %, per-step jitter %)
        "ACAT": (18, 0.5), "HBAI": (10, 0.9), "MOONL": (640, 9.0),
        "QDEX": (2, 0.3), "GHOST": (-31, 1.6), "SPET": (-8, 1.4),
        "USDS": (0, 0.01), "TORC": (12, 0.6),
    }
    for i, tok in enumerate(tokens):
        drift, jitter = profiles.get(tok.symbol, (0, 0.5))
        tok.sparkline_7d = _series(tok.price_usd or 1.0, drift, jitter, seed=i * 13)
    tokens[0].trending = True  # ACAT is "trending" in the sample world
    return tokens
