# Submission Checklist — CoinGecko Long Tail (AI Agents track)

Deadline: 2026-12-16 07:59 Beijing time. Prizes: $3,000 / $2,000 / $1,250 USDC.
AI track already has ~757 submissions — differentiation is trap-first
screening + weekly watchlist diff + full traceability.
Status key: [x] done · [ ] todo · [?] waiting on user

## Deliverables (per verified rules)

- [x] Runnable agent (`main.py`, zero third-party dependencies, end-to-end)
- [x] CoinGecko core, Demo-key basic endpoints only
      (`/coins/markets`, `/search/trending`, `/coins/{id}`; ~18 credits/run)
- [x] Solana integration: read-only public RPC (mint/freeze authority,
      top-10 concentration) — no wallet connection or trading required
- [x] Sample mode runs offline, labelled SAMPLE DATA everywhere incl. images
- [x] Live numbers carry source, endpoint and timestamp; run manifest saved
- [x] Automated tests: 17, `python3 -m unittest discover -s tests -v`
- [x] README: setup steps, "How CoinGecko API is used",
      "How Solana is used", attribution, human-owner + AI-tools disclosure,
      built-after-1-Dec-2026 note
- [x] `.env.example` with no real key; `.env` git-ignored
- [x] Screenshots (3, real capture 2026-12-14, labelled): `docs/screenshots/`
- [x] Live-demo page: https://yue-jinquan.github.io/trap-first-longtail-agent/ (real captured report)
- [x] Demo video script (`demo_script.md`, ≤3 min, trap-first story)
- [x] Public GitHub repository: https://github.com/yue-jinquan/trap-first-longtail-agent
- [x] GitHub Pages enabled → https://yue-jinquan.github.io/trap-first-longtail-agent/
- [ ] ≤3-minute demo video recorded (YouTube/Loom/X); link: __________
- [x] Live run with real Demo key captured 2026-12-14 09:27 UTC
      (`/ping` 200; 500 tokens; Solana 11/11 authority checks ok,
      concentration 429-limited and labelled unavailable)

## Accounts / keys needed from the user

- [x] CoinGecko free Demo key created + verified (value in Secure Vault only)
- [?] Superteam Earn account (submission under this account)
- [?] Solana wallet address for USDC prize payout (user's own wallet;
      user said 2026-12-14 he has none yet — needs creating)
- [x] GitHub account exists (yue-jinquan); repo pushed

## Submission form fields (fill from the live listing — verify, don't guess)

- [ ] Project name: Trap-First Long-Tail Token Research Agent
- [ ] One-line description: Rejects illiquid/pumped/concentrated long-tail
      tokens first, then ranks survivors with explainable scores and a
      weekly watchlist diff.
- [x] GitHub repository URL: https://github.com/yue-jinquan/trap-first-longtail-agent
- [x] Live demo URL: https://yue-jinquan.github.io/trap-first-longtail-agent/
- [ ] Demo video URL: __________
- [ ] Track: AI Agents (confirm exact label)
- [ ] Team members / usernames: __________
- [ ] Solana wallet for payout: __________

## Final checks before submitting

- [ ] Fresh-clone test: `python3 main.py --sample` works from README alone
- [ ] No API key anywhere in repo history or screenshots
- [ ] Sample vs live data never mixed or mislabelled
- [ ] Video ≤ 3:00, discloses sample data if used on camera
- [ ] Region eligibility confirmed for the submitter
