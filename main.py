#!/usr/bin/env python3
"""Trap-First long-tail token research agent - CLI entry point.

Three data modes, always labelled in every report:

  python3 main.py --sample                  # fictional SAMPLE data, offline
  python3 main.py --cache-dir DIR           # CACHED-LIVE: replay a real
                                            # CoinGecko capture, no key needed
  COINGECKO_API_KEY=... python3 main.py     # LIVE CoinGecko (Demo key)
  COINGECKO_API_KEY=... python3 main.py --save-cache-dir DIR
                                            # LIVE + save raw payloads so the
                                            # run can be replayed key-free

Read-only analysis. No trading, no signing, no keys stored anywhere.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from longtail.agent import AgentConfig, run_agent
from longtail.cache import load_cache_dir, save_cache_dir
from longtail.coingecko import CoinGeckoClient, CoinGeckoError, parse_market
from longtail.report import render_html, render_markdown, render_terminal
from longtail.sample_data import SAMPLE_BANNER, sample_tokens
from longtail.solana import SolanaClient
from longtail import watchlist


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true",
                        help="force fictional SAMPLE data (no network, no key)")
    parser.add_argument("--cache-dir", default=None,
                        help="replay a cached-live CoinGecko capture from DIR "
                             "(markets_page<N>.json + trending.json); real data, "
                             "not real-time, no API key needed")
    parser.add_argument("--save-cache-dir", default=None,
                        help="in LIVE mode, also save raw CoinGecko payloads "
                             "to DIR for later --cache-dir replay")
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
                        help="cap Solana RPC checks (rate budget)")
    parser.add_argument("--max-mint-lookups", type=int, default=60,
                        help="cap CoinGecko /coins/{id} mint lookups")
    parser.add_argument("--out", default="reports", help="report output directory")
    parser.add_argument("--format", choices=["md", "html", "both"], default="both")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.sample and args.cache_dir:
        print("ERROR: --sample and --cache-dir are different data modes; "
              "pick one.", file=sys.stderr)
        return 2
    config = AgentConfig(
        min_mcap=args.min_mcap,
        max_mcap=args.max_mcap,
        min_volume=args.min_volume,
        top_n=args.top,
        solana_check=not args.no_solana,
        max_solana_checks=args.max_solana_checks,
        max_mint_lookups=args.max_mint_lookups,
    )

    mode = "sample" if args.sample else "cached" if args.cache_dir else "live"
    tokens = []
    source_note = ""
    mint_resolver = None
    captured_at = None

    if mode == "cached":
        try:
            cache = load_cache_dir(args.cache_dir)
        except (ValueError, json.JSONDecodeError, OSError) as exc:
            print(f"ERROR: cannot load cache: {exc}", file=sys.stderr)
            return 1
        tokens = cache.tokens
        captured_at = cache.captured_at.isoformat() if cache.captured_at else None
        source_note = cache.source_note
        if config.solana_check:
            # Mints captured in the cache dir are used first; anything else
            # resolves via /coins/{id} (key from env if present, else keyless
            # attempt). Solana RPC itself is public and key-free.
            resolver_client = CoinGeckoClient()
            known = dict(cache.solana_mints)
            mint_resolver = lambda coin_id: known.get(coin_id) or \
                resolver_client.get_solana_mint(coin_id)

    elif mode == "live":
        client = CoinGeckoClient()
        try:
            raw_by_page = {page: client.get_markets_raw(page=page)
                           for page in args.pages}
            tokens = [parse_market(item)
                      for page in args.pages for item in raw_by_page[page]]
            credits = len(args.pages)
            trending_payload = None
            if not args.no_trending:
                try:
                    trending_payload = client.get_trending_raw()
                    credits += 1
                    trending_ids = {
                        str((row.get("item") or {}).get("id"))
                        for row in (trending_payload or {}).get("coins", [])
                        if (row.get("item") or {}).get("id")
                    }
                    for tok in tokens:
                        tok.trending = tok.id in trending_ids
                except CoinGeckoError as exc:
                    print(f"WARNING: trending lookup skipped: {exc}", file=sys.stderr)
            if args.save_cache_dir:
                save_cache_dir(args.save_cache_dir, raw_by_page, trending_payload)
                print(f"Cached-live capture saved to {args.save_cache_dir} "
                      f"(replay with --cache-dir {args.save_cache_dir})",
                      file=sys.stderr)
            key_note = f"{client.plan} key" if client.has_key else "no key"
            source_note = (
                f"CoinGecko LIVE /coins/markets pages {args.pages} + "
                f"/search/trending ({key_note}, ~{credits} credits + up to "
                f"{args.max_mint_lookups} coin-detail mint lookups; "
                f"Demo budget is 10k credits/month)"
            )
            mint_resolver = client.get_solana_mint
        except CoinGeckoError as exc:
            print(f"WARNING: live CoinGecko discovery failed: {exc}", file=sys.stderr)
            if args.no_fallback:
                return 1
            print(f"Falling back to {SAMPLE_BANNER}", file=sys.stderr)
            mode = "sample"

    if mode == "sample":
        tokens = sample_tokens()
        source_note = "built-in fictional sample set"
        mint_resolver = None

    result = run_agent(
        tokens,
        config,
        solana_client=None if mode == "sample" else SolanaClient(),
        mint_resolver=mint_resolver,
        mode=mode,
    )

    out_dir = Path(args.out)
    prefix = {"sample": "sample_", "cached": "cached_", "live": ""}[mode]
    watchlist_path = out_dir / f"{prefix}watchlist.json"
    current_snapshot = watchlist.snapshot(result.ranked, mode == "sample", mode=mode)
    changes = watchlist.diff(watchlist.load(watchlist_path), current_snapshot)

    print(render_terminal(result, mode == "sample", source_note, changes, mode=mode))
    out_dir.mkdir(parents=True, exist_ok=True)
    watchlist.save(watchlist_path, current_snapshot)
    manifest = {
        "generated_at": current_snapshot["generated_at"],
        "data_mode": mode,
        "sample_mode": mode == "sample",
        "captured_at": captured_at,
        "source": source_note,
        "config": vars(args),
        "trace": result.trace,
        "ranked_symbols": [s.token.symbol for s in result.ranked],
        "avoided_symbols": [s.token.symbol for s in result.avoided],
        "dropped_count": len(result.dropped),
        "dropped_reasons": dict(Counter(r for _, r in result.dropped)),
        "solana_checked": result.solana_checked,
        "solana_ok": result.solana_ok,
        "changes_since_last_run": changes,
    }
    (out_dir / f"{prefix}run_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    stem = f"{prefix}report"
    written = []
    if args.format in ("md", "both"):
        path = out_dir / f"{stem}.md"
        path.write_text(render_markdown(result, mode == "sample", source_note,
                                        changes, mode=mode), encoding="utf-8")
        written.append(str(path))
    if args.format in ("html", "both"):
        path = out_dir / f"{stem}.html"
        path.write_text(render_html(result, mode == "sample", source_note,
                                    changes, mode=mode), encoding="utf-8")
        written.append(str(path))
    print("\nReports written: " + ", ".join(written))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
