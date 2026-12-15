# Trap-First Long-Tail Token Research Agent

Most token screeners rank by hype and hand you the pump. This agent does the
opposite: **it rejects traps first, then ranks what survives.**

It discovers long-tail tokens (roughly rank 250–750) with the CoinGecko API,
screens out the classic long-tail failure modes — illiquidity, vertical
pumps, dilution overhang, erratic sparkline volatility, concentrated
holders, live mint/freeze authorities on Solana — scores the survivors with
a fully explainable model, remembers last week's list, and reports **what
changed**. Every number is traceable to a source and a timestamp; every
score point is explained in plain text.

Built in December 2026 (after 1 Dec 2026) for the Superteam Earn *CoinGecko
Long Tail* bounty, AI Agents track.

> ⚠️ Research triage only — not financial advice. The agent never trades,
> never signs transactions, and never stores keys.

![Terminal run](docs/screenshots/terminal.png)
![Ranked report](docs/screenshots/html-report.png)
![Why the agent says AVOID](docs/screenshots/avoid-detail.png)

*Screenshots above are from a real CoinGecko capture (2026-12-14 09:27 UTC,
cached-live replay, labelled on every image).*

**Live demo:** https://yue-jinquan.github.io/trap-first-longtail-agent/
(real captured report, labelled CACHED-LIVE with capture time).
**Demo video:** https://youtu.be/-_WXJZK6rbo (script: `demo_script.md`).

## Verified on real data (2026-12-14)

The Demo key was verified against CoinGecko (`/ping` 200), then a real
capture was taken at 2026-12-14 09:27 UTC (~17:27 Beijing): `/coins/markets`
pages 2–3 (500 tokens, ranks ~252–751) + `/search/trending`. Replaying that
capture through the full pipeline:

- **340** long-tail candidates kept; **160** dropped (111 illiquid,
  28 stablecoins, 21 tokenized stocks — see below).
- **Top ranked:** Claude Crab (CRABAI, opportunity 92 / risk 0), MEET48
  (IDOL, 85/10), Treasure (MAGIC, 85/15), DUSK (85/15), Impossible Cloud
  (ICNT, 85/18).
- **Trap rejects:** WOO (risk 78 — hot 7d move, -99% below ATH, **mint and
  freeze authorities still active on Solana**), OpenEden (EDEN, risk 78 —
  +230% vertical 7d pump), FIGHT (risk 76 — mint authority active), SHX (60).
- **Solana:** 11 mints checked read-only via public RPC, 11 ok for
  mint/freeze authority. Holder concentration (`getTokenLargestAccounts`)
  was rate-limited (429) on the public RPC during this run, so concentration
  is reported as unavailable rather than guessed.
- **Real-data lesson baked into the filter:** tokenized stocks (bStocks,
  Robinhood tokens) and $1-pegged stablecoins initially ranked as "calm,
  liquid, low dilution" and crowded the top 10. They are a different asset
  class, so the filter now rejects them by name/peg — that change came from
  this live run, not from theory.

Full report: [`reports/cached_report.md`](reports/cached_report.md) ·
[HTML](reports/cached_report.html) · manifest with trace and counts:
[`reports/cached_run_manifest.json`](reports/cached_run_manifest.json).

## The problem, and why you'd run it again next week

The top 250 tokens are priced in. The research surface is the long tail —
small enough to still move, big enough to exit — but manually screening
hundreds of small caps is where people get hurt: a token up 600% in a week
with 78% of supply in ten wallets looks exciting on a gainers list and is
usually exit liquidity. This agent does that first pass in seconds, and
because it persists a watchlist, next week's run answers the question that
actually matters: *what entered, what dropped out, and whose verdict
changed?*

## Setup

Requires Python 3.10+. **Zero third-party dependencies** (standard library only).

```bash
git clone <this-repo> && cd <this-repo>

# 1) Offline demo — fictional sample data, clearly labelled, no key needed
python3 main.py --sample

# 2) Live mode with a free CoinGecko Demo key
cp .env.example .env        # then fill in COINGECKO_API_KEY, or export it:
export COINGECKO_API_KEY="your-demo-key"     # never commit this
python3 main.py                              # scans market pages 2-3

# 3) Tune the hunt
python3 main.py --pages 2 3 4 --top 15 --min-mcap 5000000 --max-mcap 300000000

# Tests (17 tests, offline)
python3 -m unittest discover -s tests -v
```

Outputs land in `reports/`: Markdown + interactive HTML report (filter by
verdict, search by name), a watchlist for week-over-week diffs, and a run
manifest recording config, source, trace and timestamp for traceability.
File prefixes keep modes apart (`sample_*`, `cached_*`, plain for live) so
demo data can never contaminate a real watchlist.

## How CoinGecko API is used

CoinGecko data is the product core — discovery, liquidity, momentum,
volatility and attention signals all come from it. Only **basic endpoints**
available on the free Demo key are used (no Analyst-only endpoints):

| Endpoint | What it drives |
|---|---|
| `GET /coins/markets` (pages 2–3, `sparkline=true`, 24h/7d/30d changes) | Long-tail discovery; market cap, FDV, volume/turnover, momentum, ATH distance, 7d sparkline volatility |
| `GET /search/trending` | Attention signal: is this token trending right now? |
| `GET /coins/{id}` (top candidates only, capped) | Solana contract address for the on-chain check |

Credit budget: a default run costs ~3 credits for discovery plus capped
coin-detail mint lookups (`--max-mint-lookups`, default 60, only until
`--max-solana-checks` Solana mints are found) — well under 1% of the Demo
plan's 10,000 credits/month for a weekly run. Cached-live replay costs
zero CoinGecko credits.

Key handling: `COINGECKO_API_KEY` from the environment only, sent as
`x-cg-demo-api-key` (or `x-cg-pro-api-key` with `COINGECKO_API_PLAN=pro`),
never logged, never written to disk. No key / no network / rate-limited →
the agent falls back to fictional sample data and stamps every output
`SAMPLE DATA` (use `--no-fallback` to fail hard instead).

**Data attribution:** Market data provided by the
[CoinGecko API](https://www.coingecko.com/en/api). Reports carry the
generation timestamp, the exact endpoints/pages used, and per-token links
back to CoinGecko.

## How Solana is used

Solana integration is **read-only on-chain risk screening** via public
JSON-RPC (`SOLANA_RPC_URL`, default mainnet-beta public endpoint). No wallet
connection, no signing, no trading. For each top candidate with a Solana
mint (resolved from CoinGecko platform data), the agent calls:

- `getAccountInfo` (jsonParsed) — is the **mint authority** still active
  (supply can be inflated)? Is the **freeze authority** still active
  (holder accounts can be frozen)?
- `getTokenSupply` + `getTokenLargestAccounts` — **top-10 holder
  concentration**: what share of supply can a handful of wallets dump?
  (This call is aggressively rate-limited on the public RPC; when it 429s,
  the check still reports mint/freeze authority and marks concentration
  unavailable instead of failing or guessing.)

These three signals are exactly the ones a price chart cannot show you, and
they feed directly into the risk score (+25 / +15 / up to +30).

## Scoring model

Two independent 0–100 scores; ranking uses opportunity discounted by risk.
Trap-first means risk can veto: risk ≥ 60 or a 7d move above +150% is an
automatic `AVOID - HIGH RISK`, no matter how exciting the chart looks.

**Opportunity** — liquidity (24h turnover = volume ÷ market cap, up to 30),
market-cap sweet spot $5M–$150M (20), healthy 7d momentum +5–60% (20),
constructive 24h move (10), low dilution overhang (5), 25–70% below ATH
(15), CoinGecko trending (5).

**Risk** — illiquidity, very small market cap, hot/vertical pumps, 24h
spikes, FDV ≥ 2–4× market cap, >85% below ATH, extreme 7d sparkline
volatility, and the Solana signals above.

**Verdicts** — `RESEARCH CANDIDATE` (opportunity ≥55, risk <40), `WATCH`,
`AVOID - HIGH RISK`.

## Architecture

```
CoinGecko /coins/markets (pages 2-3) + /search/trending
        │  discover
Long-tail filter  ($1M-$500M mcap, volume floor, no stablecoins,
                   no tokenized stocks)
        │  enrich top candidates
CoinGecko /coins/{id} → Solana mint → public RPC read-only checks
        │  score (trap-first, every point explained)
Rank → terminal / Markdown / interactive HTML report
        + watchlist diff vs previous run + run manifest (traceability)
```

## Project layout

```
main.py                  CLI entry point
longtail/
  coingecko.py           CoinGecko client (demo/pro key, basic endpoints only)
  cache.py               Cached-live capture save/load (key-free replay)
  solana.py              Read-only Solana JSON-RPC checks
  scoring.py             Long-tail filter + trap-first scoring model
  agent.py               Pipeline: discover → filter → check → score → rank
  watchlist.py           Week-over-week persistence and diff
  report.py              Terminal / Markdown / HTML reports
  sample_data.py         Fictional tokens for the offline demo
tests/test_agent.py      17 unit + end-to-end tests
docs/demo.html           Static demo report (real capture, labelled)
docs/screenshots/        README screenshots (real capture, labelled)
tools/make_screenshots.py  Regenerate screenshots from a run
demo_script.md           3-minute demo video script
SUBMISSION_CHECKLIST.md  Bounty submission checklist
```

## Ownership and AI disclosure

This project is owned and submitted by a human, who is responsible for the
submission and any prize. AI coding tools were used to help write and test
the code; all design decisions, rule compliance and final review are the
human owner's. The agent itself is deterministic — no LLM is in the scoring
loop, so identical inputs always produce identical, auditable outputs.

## Safety

- Read-only everywhere: no trading, no orders, no transaction signing.
- API keys come from the environment only; `.env` is git-ignored and
  `.env.example` contains no real key.
- Sample data is fictional and labelled in every output format and image.
- Cached-live data is a real capture replayed offline, labelled with its
  capture time — never presented as real-time, never mixed with sample data.
- Live numbers always carry source, endpoint and timestamp; nothing is
  fabricated or back-filled. Raw captures and keys never enter git.
