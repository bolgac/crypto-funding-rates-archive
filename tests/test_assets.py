from __future__ import annotations

import unittest

from src.crypto_archive.assets import ASSETS, BY_SYMBOL, REGISTRY

EXPECTED_ASSETS = (
    "BTC", "ETH", "SOL", "XRP", "BNB",
    "DOGE", "SUI", "AVAX", "LINK", "USDT", "USDC",
)

FUTURES_ASSETS = (
    "BTC", "ETH", "SOL", "XRP", "BNB",
    "DOGE", "SUI", "AVAX", "LINK",
)

STABLECOINS = ("USDT", "USDC")


class TestRegistry(unittest.TestCase):
    def test_eleven_assets(self):
        self.assertEqual(len(ASSETS), 11)
        self.assertEqual(set(ASSETS), set(EXPECTED_ASSETS))
        self.assertEqual(len(REGISTRY), 11)

    def test_asset_order(self):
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


class TestStablecoins(unittest.TestCase):
    def test_flags(self):
        for sym in STABLECOINS:
            cfg = BY_SYMBOL[sym]
            self.assertTrue(cfg.is_stablecoin, f"{sym} not stablecoin")

    def test_no_binance_spot(self):
        for sym in STABLECOINS:
            cfg = BY_SYMBOL[sym]
            self.assertIsNone(cfg.binance_spot)

    def test_has_coinbase_usd_pair(self):
        for sym in STABLECOINS:
            cfg = BY_SYMBOL[sym]
            self.assertIsNotNone(cfg.coinbase_spot)
            self.assertTrue(cfg.coinbase_spot.endswith("-USD"))

    def test_has_usdcusdt_perp(self):
        for sym in STABLECOINS:
            cfg = BY_SYMBOL[sym]
            self.assertEqual(cfg.binance_futures, "USDCUSDT")
            self.assertEqual(cfg.bybit_linear, "USDCUSDT")
            self.assertTrue(cfg.has_futures)

    def test_display_symbol_is_bare(self):
        for sym in STABLECOINS:
            cfg = BY_SYMBOL[sym]
            self.assertEqual(cfg.display_symbol, sym)


class TestAssetLookup(unittest.TestCase):
    def test_unknown_returns_none(self):
        self.assertIsNone(BY_SYMBOL.get("DOGECOIN"))
        self.assertIsNone(BY_SYMBOL.get(""))


if __name__ == "__main__":
    unittest.main()