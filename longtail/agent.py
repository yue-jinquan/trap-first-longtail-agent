"""Agent pipeline: discover -> filter -> on-chain check -> score -> rank.

Each step appends to a human-readable trace so a demo (or a judge) can see
exactly what the agent did and why tokens were kept or dropped.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .models import ScoredToken, SolanaCheck, TokenSnapshot
from .scoring import is_long_tail, score_token
from .solana import SolanaClient


@dataclass
class AgentConfig:
    min_mcap: float = 1_000_000
    max_mcap: float = 500_000_000
    min_volume: float = 50_000
    top_n: int = 10
    solana_check: bool = True
    max_solana_checks: int = 15  # RPC + CoinGecko detail calls are rate-limited


@dataclass
class AgentResult:
    ranked: list[ScoredToken]
    trace: list[str] = field(default_factory=list)
    dropped: list[tuple[str, str]] = field(default_factory=list)  # (symbol, reason)


def _sample_solana_check(token: TokenSnapshot) -> Optional[SolanaCheck]:
    if not token.solana_sample or not token.solana_mint:
        return None
    data = token.solana_sample
    return SolanaCheck(
        mint=token.solana_mint,
        ok=True,
        mint_authority=data.get("mint_authority"),
        freeze_authority=data.get("freeze_authority"),
        top10_concentration_pct=data.get("top10_concentration_pct"),
        largest_account_pct=data.get("largest_account_pct"),
        sampled=True,
    )


def run_agent(
    tokens: list[TokenSnapshot],
    config: AgentConfig,
    solana_client: Optional[SolanaClient] = None,
    mint_resolver=None,
    sample_mode: bool = False,
) -> AgentResult:
    """Run the full research pipeline over already-discovered tokens.

    mint_resolver: optional callable(coin_id) -> Solana mint | None, used to
    enrich live CoinGecko rows that do not carry a mint address.
    """
    trace: list[str] = []
    dropped: list[tuple[str, str]] = []

    trending = sum(1 for t in tokens if t.trending)
    trace.append(
        f"DISCOVER: {len(tokens)} tokens from "
        f"{'SAMPLE data' if sample_mode else 'CoinGecko'}"
        + (f", {trending} on CoinGecko trending" if trending else "")
    )

    kept: list[TokenSnapshot] = []
    for token in tokens:
        ok, reason = is_long_tail(
            token, config.min_mcap, config.max_mcap, config.min_volume
        )
        if ok:
            kept.append(token)
        else:
            dropped.append((token.symbol or token.id, reason))
    trace.append(
        f"FILTER: {len(kept)} long-tail candidates kept, {len(dropped)} dropped "
        f"(mcap ${config.min_mcap / 1e6:.0f}M-${config.max_mcap / 1e6:.0f}M, "
        f"volume >= ${config.min_volume:,.0f}, no stablecoins)"
    )

    # Pre-rank by liquidity so the limited on-chain checks go to the best names.
    kept.sort(key=lambda t: t.turnover or 0, reverse=True)

    scored: list[ScoredToken] = []
    checks_done = 0
    for token in kept:
        check: Optional[SolanaCheck] = None
        if config.solana_check:
            if sample_mode:
                check = _sample_solana_check(token)
                if check:
                    checks_done += 1
            elif checks_done < config.max_solana_checks:
                mint = token.solana_mint
                if not mint and mint_resolver is not None:
                    try:
                        mint = mint_resolver(token.id)
                    except Exception as exc:  # enrichment must never kill the run
                        trace.append(f"ENRICH: {token.symbol} mint lookup failed: {exc}")
                if mint:
                    client = solana_client or SolanaClient()
                    check = client.check_mint(mint)
                    checks_done += 1
        scored.append(score_token(token, check))

    trace.append(
        f"ON-CHAIN: Solana read-only checks on {checks_done} tokens "
        f"({'sample metrics' if sample_mode else 'public RPC'})"
    )

    scored.sort(key=lambda s: s.composite, reverse=True)
    ranked = scored[: config.top_n]
    trace.append(
        f"RANK: top {len(ranked)} by composite score "
        "(opportunity discounted by risk)"
    )
    return AgentResult(ranked=ranked, trace=trace, dropped=dropped)
