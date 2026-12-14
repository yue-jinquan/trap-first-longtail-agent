# Long-Tail Token Research Report

- Data mode: CACHED-LIVE
- Generated: 2026-12-14 09:36 UTC
- Source: cached-live CoinGecko capture (markets_page2.json, markets_page3.json, trending.json, solana_mints.json, cache_manifest.json), captured 2026-12-14 09:27 UTC; endpoints /coins/markets (sparkline + 24h/7d/30d) and /search/trending
- *** CACHED-LIVE DATA - real CoinGecko capture, replayed offline; not sample data, not real-time ***

## Agent trace

- DISCOVER: 500 tokens from cached-live CoinGecko capture, 1 on CoinGecko trending
- FILTER: 340 long-tail candidates kept, 160 dropped (mcap $1M-$500M, volume >= $50,000, no stablecoins)
- ON-CHAIN: Solana read-only checks on 11 tokens (11 ok; public RPC)
- RANK: top 10 by composite score (opportunity discounted by risk); 4 traps rejected as AVOID, worst 4 listed

## Ranked candidates

| # | Token | Market cap | Vol 24h | 7d | Opportunity | Risk | Verdict |
|---|-------|-----------:|--------:|---:|------------:|-----:|---------|
| 1 | Claude Crab (CRABAI) | $20.9M | $744.1K | +20.1% | 92 | 0 | RESEARCH CANDIDATE |
| 2 | MEET48 (IDOL) | $61.4M | $6.6M | +8.5% | 85 | 10 | RESEARCH CANDIDATE |
| 3 | Treasure (MAGIC) | $26.6M | $5.6M | +6.7% | 85 | 15 | RESEARCH CANDIDATE |
| 4 | DUSK (DUSK) | $34.7M | $4.4M | +8.1% | 85 | 15 | RESEARCH CANDIDATE |
| 5 | Impossible Cloud Network Token (ICNT) | $78.7M | $15.1M | +19.2% | 85 | 18 | RESEARCH CANDIDATE |
| 6 | Allora (ALLO) | $62.3M | $7.6M | +44.5% | 85 | 23 | RESEARCH CANDIDATE |
| 7 | Artificial Inu (AI) | $22.8M | $2.3M | +44.0% | 85 | 23 | RESEARCH CANDIDATE |
| 8 | OpenGradient (OPG) | $34.2M | $3.5M | +10.4% | 80 | 20 | RESEARCH CANDIDATE |
| 9 | Incentiv (CENT) | $17.8M | $555.3K | +16.9% | 87 | 38 | RESEARCH CANDIDATE |
| 10 | Moonbirds (BIRB) | $19.0M | $12.7M | +13.9% | 80 | 25 | RESEARCH CANDIDATE |

## Detail

### 1. Claude Crab (CRABAI) - RESEARCH CANDIDATE
- Source: CoinGecko [`claude-crab`](https://www.coingecko.com/en/coins/claude-crab), rank #676, price $0.0022
- ✅ Decent liquidity: 24h turnover 4%
- ✅ Market cap $20.9M in the long-tail sweet spot
- ✅ Healthy 7d momentum +20.1%
- ✅ Constructive 24h move +9.4%
- ✅ Low dilution overhang: FDV 1.1x market cap
- ✅ -46% below ATH - room to recover if thesis holds

### 2. MEET48 (IDOL) - RESEARCH CANDIDATE
- Source: CoinGecko [`meet48`](https://www.coingecko.com/en/coins/meet48), rank #320, price $0.0270
- ✅ Strong liquidity: 24h turnover 11% of market cap
- ✅ Market cap $61.4M in the long-tail sweet spot
- ✅ Healthy 7d momentum +8.5%
- ✅ -42% below ATH - room to recover if thesis holds
- ⚠️ Moderate dilution: FDV is 2.1x market cap

### 3. Treasure (MAGIC) - RESEARCH CANDIDATE
- Source: CoinGecko [`magic`](https://www.coingecko.com/en/coins/magic), rank #565, price $0.0774
- ✅ Strong liquidity: 24h turnover 21% of market cap
- ✅ Market cap $26.6M in the long-tail sweet spot
- ✅ Healthy 7d momentum +6.7%
- ✅ Constructive 24h move +7.3%
- ✅ Low dilution overhang: FDV 1.0x market cap
- ✅ Calm 7d price action (volatility 0.66% per step)
- ⚠️ -99% below ATH - possibly abandoned

### 4. DUSK (DUSK) - RESEARCH CANDIDATE
- Source: CoinGecko [`dusk-network`](https://www.coingecko.com/en/coins/dusk-network), rank #467, price $0.0561
- ✅ Strong liquidity: 24h turnover 13% of market cap
- ✅ Market cap $34.7M in the long-tail sweet spot
- ✅ Healthy 7d momentum +8.1%
- ✅ Constructive 24h move +3.9%
- ✅ Low dilution overhang: FDV 1.0x market cap
- ⚠️ -95% below ATH - possibly abandoned

### 5. Impossible Cloud Network Token (ICNT) - RESEARCH CANDIDATE
- Source: CoinGecko [`impossible-cloud-network-token`](https://www.coingecko.com/en/coins/impossible-cloud-network-token), rank #261, price $0.3125
- ✅ Strong liquidity: 24h turnover 19% of market cap
- ✅ Market cap $78.7M in the long-tail sweet spot
- ✅ Healthy 7d momentum +19.2%
- ✅ -47% below ATH - room to recover if thesis holds
- ⚠️ Moderate dilution: FDV is 2.8x market cap
- ⚠️ High 7d sparkline volatility (2.7% per step)

### 6. Allora (ALLO) - RESEARCH CANDIDATE
- Source: CoinGecko [`allora`](https://www.coingecko.com/en/coins/allora), rank #316, price $0.1422
- ✅ Strong liquidity: 24h turnover 12% of market cap
- ✅ Market cap $62.3M in the long-tail sweet spot
- ✅ Healthy 7d momentum +44.5%
- ✅ Constructive 24h move +5.1%
- ✅ Low dilution overhang: FDV 1.8x market cap
- ⚠️ -91% below ATH - possibly abandoned
- ⚠️ High 7d sparkline volatility (2.5% per step)

### 7. Artificial Inu (AI) - RESEARCH CANDIDATE
- Source: CoinGecko [`artificial-inu-3`](https://www.coingecko.com/en/coins/artificial-inu-3), rank #645, price $0.0230
- ✅ Strong liquidity: 24h turnover 10% of market cap
- ✅ Market cap $22.8M in the long-tail sweet spot
- ✅ Healthy 7d momentum +44.0%
- ✅ Constructive 24h move +14.5%
- ✅ Low dilution overhang: FDV 1.0x market cap
- ⚠️ -94% below ATH - possibly abandoned
- ⚠️ High 7d sparkline volatility (3.0% per step)

### 8. OpenGradient (OPG) - RESEARCH CANDIDATE
- Source: CoinGecko [`opengradient`](https://www.coingecko.com/en/coins/opengradient), rank #475, price $0.1379
- ✅ Strong liquidity: 24h turnover 10% of market cap
- ✅ Market cap $34.2M in the long-tail sweet spot
- ✅ Healthy 7d momentum +10.4%
- ✅ Constructive 24h move +2.3%
- ⚠️ Heavy dilution ahead: FDV is 4.0x market cap

### 9. Incentiv (CENT) - RESEARCH CANDIDATE
- Source: CoinGecko [`incentiv`](https://www.coingecko.com/en/coins/incentiv), rank #748, price $0.0018
- ✅ Decent liquidity: 24h turnover 3%
- ✅ Market cap $17.8M in the long-tail sweet spot
- ✅ Healthy 7d momentum +16.9%
- ✅ Constructive 24h move +3.9%
- ✅ -53% below ATH - room to recover if thesis holds
- ⚠️ Heavy dilution ahead: FDV is 10.2x market cap
- ⚠️ Extreme 7d sparkline volatility (5.8% per step) - erratic/manipulated price action

### 10. Moonbirds (BIRB) - RESEARCH CANDIDATE
- Source: CoinGecko [`moonbirds`](https://www.coingecko.com/en/coins/moonbirds), rank #717, price $0.0665
- ✅ Strong liquidity: 24h turnover 67% of market cap
- ✅ Market cap $19.0M in the long-tail sweet spot
- ✅ Healthy 7d momentum +13.9%
- ✅ Constructive 24h move +8.6%
- ⚠️ Moderate dilution: FDV is 3.5x market cap
- ⚠️ -86% below ATH - possibly abandoned
- Solana: top-10 concentration unavailable (public RPC rate limit), mint authority revoked, freeze authority revoked [holder concentration unavailable (Solana RPC unreachable after retries: Remote end closed connection without response)]

## Since last run (watchlist)

- No comparable previous run - this run becomes the baseline.

## Trap rejects (worst AVOID, not ranked)

### WOO (WOO) - AVOID - HIGH RISK
- Source: CoinGecko [`woo-network`](https://www.coingecko.com/en/coins/woo-network), rank #579, opportunity 75/100, risk 78/100
- ⚠️ Hot 7d move +65% - late-entry risk
- ⚠️ -99% below ATH - possibly abandoned
- ⚠️ High 7d sparkline volatility (2.7% per step)
- ⚠️ Mint authority still active - supply can be inflated
- ⚠️ Freeze authority still active - accounts can be frozen

### OpenEden (EDEN) - AVOID - HIGH RISK
- Source: CoinGecko [`openeden`](https://www.coingecko.com/en/coins/openeden), rank #355, opportunity 50/100, risk 78/100
- ⚠️ Vertical 7d pump +230% - classic exit-liquidity pattern
- ⚠️ Moderate dilution: FDV is 2.5x market cap
- ⚠️ -90% below ATH - possibly abandoned
- ⚠️ Extreme 7d sparkline volatility (5.9% per step) - erratic/manipulated price action

### FIGHT (FIGHT) - AVOID - HIGH RISK
- Source: CoinGecko [`fight-2`](https://www.coingecko.com/en/coins/fight-2), rank #275, opportunity 70/100, risk 76/100
- ⚠️ Hot 7d move +86% - late-entry risk
- ⚠️ Heavy dilution ahead: FDV is 4.9x market cap
- ⚠️ Near all-time high - poor entry asymmetry
- ⚠️ High 7d sparkline volatility (3.1% per step)
- ⚠️ Mint authority still active - supply can be inflated

### Stronghold (SHX) - AVOID - HIGH RISK
- Source: CoinGecko [`stronghold-token`](https://www.coingecko.com/en/coins/stronghold-token), rank #339, opportunity 29/100, risk 60/100
- ⚠️ Illiquid: 24h turnover 0.43% - exits will move price
- ⚠️ Heavy dilution ahead: FDV is 5.2x market cap
- ⚠️ -95% below ATH - possibly abandoned

## Dropped by filter

- 160 dropped total - 111 x 24h volume below $50,000, 28 x stablecoin, 21 x tokenized stock (different asset class)
- FRXUSD: stablecoin
- PC0000019: 24h volume below $50,000
- GOOGLB: tokenized stock (different asset class)
- PC0000101: 24h volume below $50,000
- ACRED: 24h volume below $50,000
- GGBR: 24h volume below $50,000
- GBPSAFO: 24h volume below $50,000
- FEUSD: stablecoin
- CGUSD: stablecoin
- LISUSD: stablecoin
- PGOLD: 24h volume below $50,000
- PC0000049: 24h volume below $50,000
- USDAT: stablecoin
- WM: 24h volume below $50,000
- USDON: stablecoin
- NXM: 24h volume below $50,000
- MF-ONE: 24h volume below $50,000
- BGBTC: 24h volume below $50,000
- USDSUI: stablecoin
- BRLV: 24h volume below $50,000
- ... and 140 more (see run manifest counts)

Market data: CoinGecko API (https://www.coingecko.com/en/api). On-chain data: Solana public RPC.

_Research triage only - not financial advice. Scores are heuristic and must be verified against primary sources before any decision._

**CACHED-LIVE DATA - real CoinGecko capture, replayed offline; not sample data, not real-time**
