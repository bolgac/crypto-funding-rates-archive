from __future__ import annotations

import unittest

from src.crypto_archive.assets import ASSETS, BY_SYMBOL, REGISTRY

EXPECTED_ASSETS = (
    "BTC", "ETH", "SOL", "XRP", "BNB", 
    "DOGE", "SUI", "AVAX", "LINK", "LTC", 
    "MATIC", "DOT", "ADA"
)

FUTURES_ASSETS = EXPECTED_ASSETS


class TestRegistry(unittest.TestCase):
    def test_thirteen_assets(self):
        self.assertEqual(len(ASSETS), 13)
        self.assertEqual(set(ASSETS), set(EXPECTED_ASSETS))
        self.assertEqual(len(REGISTRY), 13)

    def test_asset_order(self):
        # REGISTRY sırası = ASSETS sırası
        self.assertEqual(ASSETS, tuple(a.symbol for a in REGISTRY))

    def test_by_symbol_consistency(self):
        for a in REGISTRY:
            self.assertIs(BY_SYMBOL[a.symbol], a)


class TestFuturesAssets(unittest.TestCase):
    def test_has_both_exchanges(self):
        for sym in FUTURES_ASSETS:
            cfg = BY_SYMBOL[sym]
            self.assertIsNotNone(
                cfg.binance_futures,
                f"{sym} missing binance_futures",
            )
            self.assertIsNotNone(
                cfg.bybit_linear,
                f"{sym} missing bybit_linear",
            )
            self.assertTrue(cfg.has_futures)
            self.assertFalse(cfg.is_stablecoin)

    def test_spot_also_present(self):
        for sym in FUTURES_ASSETS:
            cfg = BY_SYMBOL[sym]
            self.assertIsNotNone(
                cfg.binance_spot,
                f"{sym} missing binance_spot",
            )

    def test_display_symbol(self):
        for sym in FUTURES_ASSETS:
            cfg = BY_SYMBOL[sym]
            self.assertEqual(cfg.display_symbol, f"{sym}USDT")


class TestAssetLookup(unittest.TestCase):
    def test_unknown_returns_none(self):
        self.assertIsNone(BY_SYMBOL.get("USDT"))
        self.assertIsNone(BY_SYMBOL.get("USDC"))
        self.assertIsNone(BY_SYMBOL.get(""))


if __name__ == "__main__":
    unittest.main()