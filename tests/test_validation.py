from __future__ import annotations

import unittest
from datetime import datetime, timezone
from decimal import Decimal

from src.crypto_archive.models import MarketRecord
from src.crypto_archive.validation import validate_record


def _rec(**kw) -> MarketRecord:
    defaults = dict(
        timestamp=datetime(2026, 12, 5, 20, 0, tzinfo=timezone.utc),
        granularity="1h",
        exchange="binance+coingecko+alternative.me",
        symbol="BTCUSDT",
    )
    defaults.update(kw)
    return MarketRecord(**defaults)


class TestValidRecords(unittest.TestCase):
    def test_minimal_valid(self):
        self.assertEqual(validate_record(_rec()), [])

    def test_fully_populated(self):
        r = _rec(
            funding_rate=Decimal("0.00010000"),
            funding_rate_8h_pct=Decimal("0.01000000"),
            mark_price=Decimal("98500.12345678"),
            volume_24h_usd=Decimal("30000000000.00"),
            open_interest=Decimal("1500000000.00"),
            fear_greed_index=62,
            btc_dominance=Decimal("52.3400"),
        )
        self.assertEqual(validate_record(r), [])

    def test_stablecoin_no_futures_fields(self):
        # USDT: funding/OI null — geçerli
        r = _rec(
            symbol="USDT",
            mark_price=Decimal("0.99982000"),
            volume_24h_usd=Decimal("50000000000.00"),
            funding_rate=None,
            funding_rate_8h_pct=None,
            open_interest=None,
        )
        self.assertEqual(validate_record(r), [])

    def test_1d_record(self):
        r = _rec(
            granularity="1d",
            timestamp=datetime(2026, 12, 5, 0, 0, tzinfo=timezone.utc),
            funding_rate=Decimal("0.00035000"),
            funding_rate_8h_pct=Decimal("0.01166667"),
        )
        self.assertEqual(validate_record(r), [])


class TestInvalidRecords(unittest.TestCase):
    def test_bad_granularity(self):
        errs = validate_record(_rec(granularity="5m"))
        self.assertTrue(any("granularity" in e for e in errs))

    def test_empty_symbol(self):
        errs = validate_record(_rec(symbol=""))
        self.assertTrue(any("symbol" in e for e in errs))

    def test_none_symbol(self):
        errs = validate_record(_rec(symbol=None))
        self.assertTrue(any("symbol" in e for e in errs))

    def test_empty_exchange(self):
        errs = validate_record(_rec(exchange=""))
        self.assertTrue(any("exchange" in e for e in errs))

    def test_fear_greed_over_100(self):
        errs = validate_record(_rec(fear_greed_index=101))
        self.assertTrue(any("fear_greed_index" in e for e in errs))

    def test_fear_greed_negative(self):
        errs = validate_record(_rec(fear_greed_index=-1))
        self.assertTrue(any("fear_greed_index" in e for e in errs))

    def test_btc_dominance_over_100(self):
        errs = validate_record(_rec(btc_dominance=Decimal("150")))
        self.assertTrue(any("btc_dominance" in e for e in errs))

    def test_btc_dominance_negative(self):
        errs = validate_record(_rec(btc_dominance=Decimal("-5")))
        self.assertTrue(any("btc_dominance" in e for e in errs))

    def test_negative_mark_price(self):
        errs = validate_record(_rec(mark_price=Decimal("-1")))
        self.assertTrue(any("mark_price" in e for e in errs))

    def test_negative_volume(self):
        errs = validate_record(_rec(volume_24h_usd=Decimal("-1")))
        self.assertTrue(any("volume_24h_usd" in e for e in errs))

    def test_negative_oi(self):
        errs = validate_record(_rec(open_interest=Decimal("-1")))
        self.assertTrue(any("open_interest" in e for e in errs))

    def test_multiple_errors(self):
        errs = validate_record(
            _rec(
                granularity="5m",
                fear_greed_index=200,
                mark_price=Decimal("-1"),
            )
        )
        self.assertGreaterEqual(len(errs), 3)


class TestEdgeValues(unittest.TestCase):
    def test_fear_greed_boundaries(self):
        for v in (0, 50, 100):
            self.assertEqual(validate_record(_rec(fear_greed_index=v)), [])

    def test_btc_dominance_boundaries(self):
        for v in ("0", "50.0000", "100"):
            self.assertEqual(
                validate_record(_rec(btc_dominance=Decimal(v))),
                [],
            )

    def test_zero_values_allowed(self):
        r = _rec(
            mark_price=Decimal("0"),
            volume_24h_usd=Decimal("0"),
            open_interest=Decimal("0"),
        )
        self.assertEqual(validate_record(r), [])


if __name__ == "__main__":
    unittest.main()