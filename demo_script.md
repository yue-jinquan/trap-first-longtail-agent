# 3-Minute Demo Video Script (English)

Total runtime target: 2:50-3:00. Record terminal at large font, then the
HTML report in a browser. Real data is available: run the cached-live
capture (`python3 main.py --cache-dir live-data --max-mint-lookups 0`) or a
fresh live run, and say the capture date on camera. Never present sample
or cached data as real-time.

| Time | Shot | Narration |
|------|------|-----------|
| 0:00-0:20 | Title card + README header | "Most screeners rank by hype and hand you the pump. This agent rejects traps first, then ranks what survives. The research edge is in rank 250 to 750 — and so are the traps." |
| 0:20-0:45 | Architecture diagram in README | "It discovers tokens with the CoinGecko markets API, filters to the long tail — one to five hundred million market cap, a real volume floor, no stablecoins — then enriches the best candidates with read-only Solana on-chain checks, scores everything, and writes a report." |
| 0:45-1:20 | Terminal: cached-live run | "One command, real CoinGecko data captured December 14. Five hundred tokens discovered, three hundred forty kept, eleven Solana mints checked on-chain. Every dropped token has a reason. Here is the ranked table — opportunity score, risk score, verdict." |
| 1:20-2:00 | Zoom into CRABAI + WOO AVOID | "Top ranked: Claude Crab, opportunity ninety-two, risk zero. Now the trap it rejected: WOO — hot seven-day move, ninety-nine percent below its all-time high, and on Solana both mint and freeze authority are still active. A price chart cannot show you that. The agent flags it AVOID. That's the whole point: not just finding tokens, but rejecting traps." |
| 2:00-2:30 | HTML report in browser | "The same run produces a shareable HTML report — filter by verdict, search by name — plus a watchlist. Run it again next week and it tells you what entered, what dropped out, and whose verdict changed. That is why it stays useful after demo day." |
| 2:30-2:50 | Code: scoring.py + solana.py briefly | "Under the hood: zero dependencies, Python standard library. CoinGecko demo or pro key from the environment, Solana public RPC for mint and freeze authority and holder concentration. Read-only everywhere — it never trades and never signs." |
| 2:50-3:00 | Closing card: repo URL | "Trap-first long-tail research, with the receipts: every number sourced and timestamped. Repo and live demo links below. Thanks for watching." |

## Recording checklist

- [ ] Terminal font ≥ 16pt, window maximised, notifications off
- [ ] Decide live vs sample run; if sample, narration must disclose it
- [ ] Pre-run once so reports exist; keep the recorded run under 3:00
- [ ] Export 1080p, check audio levels, add captions if the platform allows
- [ ] Upload (YouTube unlisted or as the bounty form requires), paste link
      into SUBMISSION_CHECKLIST.md
