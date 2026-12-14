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
- [x] Automated tests: 14, `python3 -m unittest discover -s tests -v`
- [x] README: setup steps, "How CoinGecko API is used",
      "How Solana is used", attribution, human-owner + AI-tools disclosure,
      built-after-1-Dec-2026 note
- [x] `.env.example` with no real key; `.env` git-ignored
- [x] Screenshots (3, sample-labelled): `docs/screenshots/`
- [x] Live-demo page: `docs/demo.html` (publish via GitHub Pages for URL)
- [x] Demo video script (`demo_script.md`, ≤3 min, trap-first story)
- [ ] Public GitHub repository (push this folder; secret-scan first)
- [ ] GitHub Pages enabled → live demo URL: __________
- [ ] ≤3-minute demo video recorded (YouTube/Loom/X); link: __________
- [ ] Live run with real Demo key captured (screenshot or video segment)
      — replaces sample screenshots if time allows

## Accounts / keys needed from the user

- [?] CoinGecko free Demo key → `COINGECKO_API_KEY` (never commit it)
- [?] Superteam Earn account (submission under this account)
- [?] Solana wallet address for USDC prize payout (user's own wallet;
      user said 2026-12-14 he has none yet — needs creating)
- [x] GitHub account exists (yue-jinquan); repo not yet created for this

## Submission form fields (fill from the live listing — verify, don't guess)

- [ ] Project name: Trap-First Long-Tail Token Research Agent
- [ ] One-line description: Rejects illiquid/pumped/concentrated long-tail
      tokens first, then ranks survivors with explainable scores and a
      weekly watchlist diff.
- [ ] GitHub repository URL: __________
- [ ] Live demo URL: __________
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
