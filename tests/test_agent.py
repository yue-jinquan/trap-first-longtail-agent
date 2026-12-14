"""Unit + pipeline tests. Run: python3 -m unittest discover -s tests -v"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from longtail.agent import AgentConfig, run_agent
from longtail.cache import CACHED_BANNER, load_cache_dir, save_cache_dir
from longtail.coingecko import CoinGeckoClient, parse_market
from longtail.models import SolanaCheck, TokenSnapshot
from longtail.report import render_html, render_markdown, render_terminal
from longtail.sample_data import SAMPLE_BANNER, sample_tokens
from longtail import watchlist
from longtail.scoring import is_long_tail, score_token, sparkline_volatility_pct
from longtail.solana import concentration_pct


def token(**overrides):
    base = dict(
        id="t", symbol="TOK", name="Token", price_usd=1.0,
        market_cap_usd=20_000_000, fdv_usd=22_000_000,
        volume_24h_usd=2_000_000, change_24h_pct=5.0,
        change_7d_pct=15.0, change_30d_pct=30.0, ath_change_pct=-40.0,
    )
    base.update(overrides)
    return TokenSnapshot(**base)


class TestScoring(unittest.TestCase):
    def test_healthy_token_is_candidate(self):
        scored = score_token(token())
        self.assertEqual(scored.verdict, "RESEARCH CANDIDATE")
        self.assertGreaterEqual(scored.opportunity_score, 55)
        self.assertLess(scored.risk_score, 40)

    def test_vertical_pump_is_avoid(self):
        scored = score_token(token(change_7d_pct=640.0, change_24h_pct=182.0))
        self.assertEqual(scored.verdict, "AVOID - HIGH RISK")
        self.assertTrue(any("pump" in f for f in scored.risk_flags))

    def test_illiquid_and_diluted_flagged(self):
        scored = score_token(token(volume_24h_usd=10_000, fdv_usd=200_000_000))
        self.assertTrue(any("Illiquid" in f for f in scored.risk_flags))
        self.assertTrue(any("dilution" in f for f in scored.risk_flags))

    def test_scores_bounded(self):
        scored = score_token(token(change_7d_pct=5000.0, volume_24h_usd=0))
        self.assertTrue(0 <= scored.opportunity_score <= 100)
        self.assertTrue(0 <= scored.risk_score <= 100)

    def test_solana_authorities_and_concentration_add_risk(self):
        check = SolanaCheck(
            mint="m", ok=True, mint_authority="auth", freeze_authority="auth",
            top10_concentration_pct=78.0,
        )
        scored = score_token(token(), check)
        self.assertGreaterEqual(scored.risk_score, 60)
        self.assertEqual(scored.verdict, "AVOID - HIGH RISK")

    def test_long_tail_filter(self):
        self.assertTrue(is_long_tail(token())[0])
        self.assertFalse(is_long_tail(token(symbol="USDT"))[0])
        self.assertFalse(is_long_tail(token(market_cap_usd=5_000_000_000))[0])
        self.assertFalse(is_long_tail(token(volume_24h_usd=100))[0])
        # Real-data lesson: tokenized stocks / $1 pegs are not long-tail tokens
        self.assertFalse(is_long_tail(token(
            symbol="MUB", name="Micron Technology (bStocks Tokenized Stock)"))[0])
        self.assertFalse(is_long_tail(token(
            symbol="XUSD", name="StraitsX XUSD", price_usd=1.0))[0])


class TestParsingAndHelpers(unittest.TestCase):
    def test_parse_market_row(self):
        parsed = parse_market({
            "id": "x", "symbol": "abc", "name": "ABC", "current_price": 1.5,
            "market_cap": 10_000_000, "total_volume": 500_000,
            "price_change_percentage_24h_in_currency": 3.2,
            "price_change_percentage_7d_in_currency": -1.0,
            "market_cap_rank": 300,
        })
        self.assertEqual(parsed.symbol, "ABC")
        self.assertEqual(parsed.change_24h_pct, 3.2)
        self.assertAlmostEqual(parsed.turnover, 0.05)

    def test_concentration_pct(self):
        self.assertEqual(concentration_pct([10, 20, 30], 100), 60.0)
        self.assertIsNone(concentration_pct([10], 0))
        self.assertIsNone(concentration_pct([], 100))

    def test_api_key_header_by_plan(self):
        demo = CoinGeckoClient(api_key="k", plan="demo")
        self.assertEqual(demo.headers()["x-cg-demo-api-key"], "k")
        pro = CoinGeckoClient(api_key="k", plan="pro")
        self.assertEqual(pro.headers()["x-cg-pro-api-key"], "k")
        keyless = CoinGeckoClient(api_key="", plan="demo")
        self.assertNotIn("x-cg-demo-api-key", keyless.headers())


class TestSamplePipeline(unittest.TestCase):
    def test_sample_pipeline_end_to_end(self):
        result = run_agent(sample_tokens(), AgentConfig(), sample_mode=True)
        symbols = [s.token.symbol for s in result.ranked]
        self.assertNotIn("USDS", symbols)  # stablecoin filtered out
        self.assertIn("MOONL", symbols)
        moonl = next(s for s in result.ranked if s.token.symbol == "MOONL")
        self.assertEqual(moonl.verdict, "AVOID - HIGH RISK")
        # Ranked by composite, best first; the pump must not be on top.
        self.assertNotEqual(result.ranked[0].token.symbol, "MOONL")
        composites = [s.composite for s in result.ranked]
        self.assertEqual(composites, sorted(composites, reverse=True))

    def test_reports_label_sample_data(self):
        result = run_agent(sample_tokens(), AgentConfig(), sample_mode=True)
        for rendered in (
            render_terminal(result, True, "test"),
            render_markdown(result, True, "test"),
            render_html(result, True, "test"),
        ):
            self.assertIn(SAMPLE_BANNER, rendered)


if __name__ == "__main__":
    unittest.main()


class TestVolatilityTrendingWatchlist(unittest.TestCase):
    def test_volatility_calm_vs_wild(self):
        calm = [100 + (i % 2) * 0.2 for i in range(50)]
        wild = [100 * (1.12 if i % 2 else 0.9) for i in range(50)]
        self.assertLess(sparkline_volatility_pct(calm), 0.8)
        self.assertGreater(sparkline_volatility_pct(wild), 4.0)
        self.assertIsNone(sparkline_volatility_pct([1.0, 2.0]))

    def test_trending_adds_reason(self):
        scored = score_token(token(trending=True))
        self.assertTrue(any("trending" in r for r in scored.reasons))

    def test_watchlist_diff(self):
        ranked = run_agent(sample_tokens(), AgentConfig(), sample_mode=True).ranked
        snap = watchlist.snapshot(ranked, sample_mode=True)
        self.assertEqual(watchlist.diff(snap, snap),
                         ["No changes since the previous run."])
        shrunk = dict(snap, tokens=snap["tokens"][:-1])
        changes = watchlist.diff(snap, shrunk)
        self.assertTrue(any(c.startswith("DROPPED") for c in changes))
        self.assertIn("baseline", watchlist.diff(None, snap)[0])


class TestCachedLiveMode(unittest.TestCase):
    def _write_cache(self, root):
        markets = [{
            "id": "real-coin", "symbol": "real", "name": "Real Coin",
            "current_price": 1.5, "market_cap": 20_000_000,
            "fully_diluted_valuation": 22_000_000, "total_volume": 2_000_000,
            "price_change_percentage_24h_in_currency": 5.0,
            "price_change_percentage_7d_in_currency": 15.0,
            "price_change_percentage_30d_in_currency": 30.0,
            "ath_change_percentage": -40.0, "market_cap_rank": 300,
            "sparkline_in_7d": {"price": [1.0 + i * 0.01 for i in range(50)]},
        }, {
            "id": "trap-coin", "symbol": "trap", "name": "Trap Coin",
            "current_price": 0.1, "market_cap": 5_000_000,
            "fully_diluted_valuation": 100_000_000, "total_volume": 4_000_000,
            "price_change_percentage_24h_in_currency": 90.0,
            "price_change_percentage_7d_in_currency": 400.0,
            "ath_change_percentage": -5.0, "market_cap_rank": 400,
            "sparkline_in_7d": {"price": [1.0] * 50},
        }]
        trending = {"coins": [{"item": {"id": "real-coin"}}]}
        save_cache_dir(root, {2: markets}, trending,
                       solana_mints={"real-coin": "Mint111"})

    def test_cache_roundtrip_labels_and_trending(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self._write_cache(tmp)
            cache = load_cache_dir(tmp)
            self.assertEqual(len(cache.tokens), 2)
            real = next(t for t in cache.tokens if t.id == "real-coin")
            self.assertTrue(real.trending)
            self.assertEqual(real.solana_mint, "Mint111")
            self.assertEqual(real.source, "coingecko-cache")
            self.assertIsNotNone(cache.captured_at)
            self.assertIn("cached-live", cache.source_note)
            self.assertIn("captured", cache.source_note)

    def test_cached_reports_are_not_sample(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self._write_cache(tmp)
            cache = load_cache_dir(tmp)
            result = run_agent(cache.tokens, AgentConfig(), mode="cached")
            self.assertEqual(result.avoided[0].token.symbol, "TRAP")
            for rendered in (
                render_terminal(result, False, cache.source_note, mode="cached"),
                render_markdown(result, False, cache.source_note, mode="cached"),
                render_html(result, False, cache.source_note, mode="cached"),
            ):
                self.assertIn(CACHED_BANNER, rendered)
                self.assertIn("CACHED-LIVE", rendered)
                self.assertNotIn(SAMPLE_BANNER, rendered)

    def test_cache_dir_missing_or_empty(self):
        import tempfile
        with self.assertRaises(ValueError):
            load_cache_dir("/nonexistent-cache-dir")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                load_cache_dir(tmp)
