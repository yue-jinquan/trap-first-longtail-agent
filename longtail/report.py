"""Terminal, Markdown and self-contained HTML research reports."""
from __future__ import annotations

import html
from datetime import datetime, timezone
from typing import Optional

from .agent import AgentResult
from .sample_data import SAMPLE_BANNER

ATTRIBUTION = "Market data: CoinGecko API (https://www.coingecko.com/en/api). On-chain data: Solana public RPC."
DISCLAIMER = (
    "Research triage only - not financial advice. Scores are heuristic and "
    "must be verified against primary sources before any decision."
)


def _fmt_usd(value: Optional[float]) -> str:
    if value is None:
        return "n/a"
    if abs(value) >= 1e9:
        return f"${value / 1e9:.2f}B"
    if abs(value) >= 1e6:
        return f"${value / 1e6:.1f}M"
    if abs(value) >= 1e3:
        return f"${value / 1e3:.1f}K"
    return f"${value:.4f}"


def _fmt_pct(value: Optional[float]) -> str:
    return "n/a" if value is None else f"{value:+.1f}%"


def _meta_lines(sample_mode: bool, source_note: str) -> list[str]:
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [f"Generated: {stamp}", f"Source: {source_note}"]
    if sample_mode:
        lines.append(f"*** {SAMPLE_BANNER} ***")
    return lines


def render_terminal(result: AgentResult, sample_mode: bool, source_note: str, changes: list[str] | None = None) -> str:
    out: list[str] = []
    out.append("=" * 78)
    out.append("LONG-TAIL TOKEN RESEARCH AGENT")
    out.extend(_meta_lines(sample_mode, source_note))
    out.append("=" * 78)
    out.append("\nAgent trace:")
    out.extend(f"  - {step}" for step in result.trace)
    out.append(
        f"\n{'#':<3}{'TOKEN':<14}{'MCAP':>9}{'VOL 24H':>10}{'7D':>8}"
        f"{'OPP':>6}{'RISK':>6}  VERDICT"
    )
    out.append("-" * 78)
    for i, s in enumerate(result.ranked, 1):
        t = s.token
        out.append(
            f"{i:<3}{t.symbol:<14}{_fmt_usd(t.market_cap_usd):>9}"
            f"{_fmt_usd(t.volume_24h_usd):>10}{_fmt_pct(t.change_7d_pct):>8}"
            f"{s.opportunity_score:>6.0f}{s.risk_score:>6.0f}  {s.verdict}"
        )
    for i, s in enumerate(result.ranked, 1):
        out.append(f"\n{i}. {s.token.name} ({s.token.symbol}) - {s.verdict} "
                   f"[opportunity {s.opportunity_score:.0f}/100, risk {s.risk_score:.0f}/100]")
        out.extend(f"   + {r}" for r in s.reasons)
        out.extend(f"   ! {f}" for f in s.risk_flags)
        if s.solana and s.solana.ok:
            tag = " (sample)" if s.solana.sampled else ""
            out.append(
                f"   Solana{tag}: top-10 concentration "
                f"{s.solana.top10_concentration_pct}%, "
                f"mint authority {'ACTIVE' if s.solana.mint_authority else 'revoked'}, "
                f"freeze authority {'ACTIVE' if s.solana.freeze_authority else 'revoked'}"
            )
    if result.dropped:
        out.append("\nDropped by filter:")
        out.extend(f"  - {sym}: {reason}" for sym, reason in result.dropped)
    if changes:
        out.append("\nSince last run (watchlist):")
        out.extend(f"  - {c}" for c in changes)
    out.append(f"\n{ATTRIBUTION if not sample_mode else 'Sample mode: all numbers are fictional.'}")
    out.append(DISCLAIMER)
    if sample_mode:
        out.append(f"*** {SAMPLE_BANNER} ***")
    return "\n".join(out)


def render_markdown(result: AgentResult, sample_mode: bool, source_note: str, changes: list[str] | None = None) -> str:
    out: list[str] = ["# Long-Tail Token Research Report", ""]
    out.extend(f"- {line}" for line in _meta_lines(sample_mode, source_note))
    out += ["", "## Agent trace", ""]
    out.extend(f"- {step}" for step in result.trace)
    out += [
        "", "## Ranked candidates", "",
        "| # | Token | Market cap | Vol 24h | 7d | Opportunity | Risk | Verdict |",
        "|---|-------|-----------:|--------:|---:|------------:|-----:|---------|",
    ]
    for i, s in enumerate(result.ranked, 1):
        t = s.token
        out.append(
            f"| {i} | {t.name} ({t.symbol}) | {_fmt_usd(t.market_cap_usd)} | "
            f"{_fmt_usd(t.volume_24h_usd)} | {_fmt_pct(t.change_7d_pct)} | "
            f"{s.opportunity_score:.0f} | {s.risk_score:.0f} | {s.verdict} |"
        )
    out += ["", "## Detail", ""]
    for i, s in enumerate(result.ranked, 1):
        out.append(f"### {i}. {s.token.name} ({s.token.symbol}) - {s.verdict}")
        if sample_mode:
            out.append(f"- Source: fictional sample token `{s.token.id}`, rank #{s.token.market_cap_rank}")
        else:
            out.append(
                f"- Source: CoinGecko [`{s.token.id}`](https://www.coingecko.com/en/coins/{s.token.id}), "
                f"rank #{s.token.market_cap_rank}, price {_fmt_usd(s.token.price_usd)}"
            )
        out.extend(f"- ✅ {r}" for r in s.reasons)
        out.extend(f"- ⚠️ {f}" for f in s.risk_flags)
        if s.solana and s.solana.ok:
            tag = " (sample metrics)" if s.solana.sampled else ""
            out.append(
                f"- Solana{tag}: top-10 concentration "
                f"{s.solana.top10_concentration_pct}%, mint authority "
                f"{'ACTIVE' if s.solana.mint_authority else 'revoked'}, freeze authority "
                f"{'ACTIVE' if s.solana.freeze_authority else 'revoked'}"
            )
        out.append("")
    if changes:
        out += ["## Since last run (watchlist)", ""]
        out.extend(f"- {c}" for c in changes)
        out.append("")
    if result.dropped:
        out += ["## Dropped by filter", ""]
        out.extend(f"- {sym}: {reason}" for sym, reason in result.dropped)
        out.append("")
    out.append(ATTRIBUTION if not sample_mode else "Sample mode: all numbers are fictional.")
    out.append(f"\n_{DISCLAIMER}_")
    if sample_mode:
        out.append(f"\n**{SAMPLE_BANNER}**")
    return "\n".join(out) + "\n"


def _bar(score: float, color: str) -> str:
    width = max(0.0, min(100.0, score))
    return (
        f'<div class="bar"><div class="fill" '
        f'style="width:{width:.0f}%;background:{color}"></div></div>'
    )


def render_html(result: AgentResult, sample_mode: bool, source_note: str, changes: list[str] | None = None) -> str:
    rows = []
    cards = []
    for i, s in enumerate(result.ranked, 1):
        t = s.token
        rows.append(
            f"<tr data-verdict='{html.escape(s.verdict)}'><td>{i}</td><td>{html.escape(t.name)} ({html.escape(t.symbol)})</td>"
            f"<td>{_fmt_usd(t.market_cap_usd)}</td><td>{_fmt_usd(t.volume_24h_usd)}</td>"
            f"<td>{_fmt_pct(t.change_7d_pct)}</td>"
            f"<td>{s.opportunity_score:.0f}{_bar(s.opportunity_score, '#2e9e5b')}</td>"
            f"<td>{s.risk_score:.0f}{_bar(s.risk_score, '#c0392b')}</td>"
            f"<td>{html.escape(s.verdict)}</td></tr>"
        )
        items = "".join(f"<li>✅ {html.escape(r)}</li>" for r in s.reasons)
        items += "".join(f"<li>⚠️ {html.escape(f)}</li>" for f in s.risk_flags)
        cards.append(
            f"<section class='card' data-verdict='{html.escape(s.verdict)}'><h3>{i}. {html.escape(t.name)} "
            f"({html.escape(t.symbol)}) - {html.escape(s.verdict)}</h3>"
            f"<ul>{items}</ul></section>"
        )
    changes_html = ""
    if changes:
        items = "".join(f"<li>{html.escape(c)}</li>" for c in changes)
        changes_html = f"<h2>Since last run (watchlist)</h2><ul>{items}</ul>"
    banner = (
        f"<p class='sample'>⚠️ {html.escape(SAMPLE_BANNER)}</p>" if sample_mode else ""
    )
    meta = "<br>".join(html.escape(line) for line in _meta_lines(sample_mode, source_note))
    trace = "".join(f"<li>{html.escape(step)}</li>" for step in result.trace)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Long-Tail Token Research Report</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem auto;max-width:960px;padding:0 1rem;color:#1a1a1a}}
table{{border-collapse:collapse;width:100%}}th,td{{border-bottom:1px solid #ddd;padding:.45rem;text-align:left}}
.bar{{height:6px;background:#eee;border-radius:3px;margin-top:3px;min-width:70px}}
.fill{{height:6px;border-radius:3px}}
.card{{border:1px solid #e3e3e3;border-radius:10px;padding:.6rem 1rem;margin:.8rem 0}}
.sample{{background:#fff3cd;border:1px solid #e0c36a;padding:.6rem;border-radius:8px;font-weight:600}}
</style></head><body>
<h1>Long-Tail Token Research Report</h1>
<p>{meta}</p>{banner}
<h2>Agent trace</h2><ul>{trace}</ul>
<h2>Ranked candidates</h2>
<p><input id="q" type="search" placeholder="Filter by name or symbol..." oninput="applyFilter()">
<button onclick="setVerdict('')">All</button>
<button onclick="setVerdict('RESEARCH CANDIDATE')">Candidates</button>
<button onclick="setVerdict('WATCH')">Watch</button>
<button onclick="setVerdict('AVOID - HIGH RISK')">Avoid</button></p>
<table><tr><th>#</th><th>Token</th><th>Market cap</th><th>Vol 24h</th><th>7d</th>
<th>Opportunity</th><th>Risk</th><th>Verdict</th></tr>{''.join(rows)}</table>
<h2>Detail</h2>{''.join(cards)}
{changes_html}
<p>{html.escape(ATTRIBUTION if not sample_mode else 'Sample mode: all numbers are fictional.')}</p>
<p><em>{html.escape(DISCLAIMER)}</em></p>
<script>
let verdict='';
function setVerdict(v){{verdict=v;applyFilter();}}
function applyFilter(){{
  const q=document.getElementById('q').value.toLowerCase();
  document.querySelectorAll('[data-verdict]').forEach(el=>{{
    const ok=(!verdict||el.dataset.verdict===verdict)&&el.textContent.toLowerCase().includes(q);
    el.style.display=ok?'':'none';
  }});
}}
</script>
</body></html>
"""
