#!/usr/bin/env python3
"""Long-tail token research agent - CLI entry point.

Examples:
  python3 main.py --sample                 # offline demo, fictional data
  COINGECKO_API_KEY=... python3 main.py    # live CoinGecko discovery
  python3 main.py --pages 2 3 4 --top 15 --out reports

Read-only analysis. No trading, no signing, no keys stored anywhere.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from longtail.agent import AgentConfig, run_agent
from longtail.coingecko import CoinGeckoClient, CoinGeckoError
from longtail.report import render_html, render_markdown, render_terminal
from longtail.sample_data import SAMPLE_BANNER, sample_tokens
from longtail.solana import SolanaClient
from longtail import watchlist


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true",
                        help="force fictional SAMPLE data (no network, no key)")
    parser.add_argument("--no-fallback", action="store_true",
                        help="fail instead of falling back to SAMPLE data")
    parser.add_argument("--pages", type=int, nargs="+", default=[2, 3],
                        help="CoinGecko /coins/markets pages to scan (default: 2 3)")
    parser.add_argument("--top", type=int, default=10, help="candidates to report")
    parser.add_argument("--min-mcap", type=float, default=1_000_000)
    parser.add_argument("--max-mcap", type=float, default=500_000_000)
    parser.add_argument("--min-volume", type=float, default=50_000)
    parser.add_argument("--no-solana", action="store_true",
                        help="skip Solana on-chain checks")
    parser.add_argument("--no-trending", action="store_true",
                        help="skip the CoinGecko /search/trending call")
    parser.add_argument("--max-solana-checks", type=int, default=15,
                        help="cap CoinGecko detail + Solana RPC checks (credit budget)")
    parser.add_argument("--out", default="reports", help="report output directory")
    parser.add_argument("--format", choices=["md", "html", "both"], default="both")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    config = AgentConfig(
        min_mcap=args.min_mcap,
        max_mcap=args.max_mcap,
        min_volume=args.min_volume,
        top_n=args.top,
        solana_check=not args.no_solana,
        max_solana_checks=args.max_solana_checks,
    )

    sample_mode = args.sample
    tokens = []
    source_note = ""
    mint_resolver = None

    if not sample_mode:
        client = CoinGeckoClient()
        try:
            tokens = client.discover_long_tail(pages=tuple(args.pages))
            credits = len(args.pages)
            if not args.no_trending:
                try:
                    trending_ids = client.get_trending_ids()
                    credits += 1
                    for tok in tokens:
                        tok.trending = tok.id in trending_ids
                except CoinGeckoError as exc:
                    print(f"WARNING: trending lookup skipped: {exc}", file=sys.stderr)
            key_note = f"{client.plan} key" if client.has_key else "no key"
            source_note = (
                f"CoinGecko /coins/markets pages {args.pages} + /search/trending "
                f"({key_note}, ~{credits} credits + up to {args.max_solana_checks} "
                f"coin-detail calls; Demo budget is 10k credits/month)"
            )
            mint_resolver = client.get_solana_mint
        except CoinGeckoError as exc:
            print(f"WARNING: live CoinGecko discovery failed: {exc}", file=sys.stderr)
            if args.no_fallback:
                return 1
            print(f"Falling back to {SAMPLE_BANNER}", file=sys.stderr)
            sample_mode = True

    if sample_mode:
        tokens = sample_tokens()
        source_note = "built-in fictional sample set"
        mint_resolver = None

    result = run_agent(
        tokens,
        config,
        solana_client=None if sample_mode else SolanaClient(),
        mint_resolver=mint_resolver,
        sample_mode=sample_mode,
    )

    out_dir = Path(args.out)
    watchlist_path = out_dir / ("sample_watchlist.json" if sample_mode else "watchlist.json")
    current_snapshot = watchlist.snapshot(result.ranked, sample_mode)
    changes = watchlist.diff(watchlist.load(watchlist_path), current_snapshot)

    print(render_terminal(result, sample_mode, source_note, changes))
    out_dir.mkdir(parents=True, exist_ok=True)
    watchlist.save(watchlist_path, current_snapshot)
    manifest = {
        "generated_at": current_snapshot["generated_at"],
        "sample_mode": sample_mode,
        "source": source_note,
        "config": vars(args),
        "trace": result.trace,
        "ranked_symbols": [s.token.symbol for s in result.ranked],
        "changes_since_last_run": changes,
    }
    manifest_name = "sample_run_manifest.json" if sample_mode else "run_manifest.json"
    (out_dir / manifest_name).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    stem = "sample_report" if sample_mode else "report"
    written = []
    if args.format in ("md", "both"):
        path = out_dir / f"{stem}.md"
        path.write_text(render_markdown(result, sample_mode, source_note, changes), encoding="utf-8")
        written.append(str(path))
    if args.format in ("html", "both"):
        path = out_dir / f"{stem}.html"
        path.write_text(render_html(result, sample_mode, source_note, changes), encoding="utf-8")
        written.append(str(path))
    print("\nReports written: " + ", ".join(written))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
