from __future__ import annotations

import unittest
from datetime import datetime, timezone
from decimal import Decimal

from src.crypto_archive.models import MarketRecord
from src.crypto_archive.normalization import (
    funding_to_8h,
    normalize_funding_pct,
    normalize_price,
    normalize_supply_change,
    sentiment_label_from_value,
    to_decimal,
)
from src.crypto_archive.validation import validate_record


class TestNormalization(unittest.TestCase):
    def test_to_decimal_half_up(self):
        self.assertEqual(to_decimal("1.005", 2), Decimal("1.01"))
        self.assertEqual(to_decimal("1.004", 2), Decimal("1.00"))
        self.assertEqual(to_decimal("1.015", 2), Decimal("1.02"))
        self.assertIsNone(to_decimal(None, 2))
        self.assertIsNone(to_decimal("", 2))

    def test_normalize_price(self):
        self.assertEqual(
            normalize_price("67000.1234567891"),
            Decimal("67000.12345679"),
        )
        self.assertEqual(normalize_price(0), Decimal("0.00000000"))

    def test_funding_to_8h(self):
        self.assertEqual(
            funding_to_8h(normalize_funding_pct("0.01000000"), 1),
            Decimal("0.08000000"),
        )
        self.assertEqual(
            funding_to_8h(normalize_funding_pct("0.01000000"), 8),
            Decimal("0.01000000"),
        )
        self.assertEqual(
            funding_to_8h(normalize_funding_pct("0.01000000"), 4),
            Decimal("0.02000000"),
        )
        self.assertIsNone(funding_to_8h(None, 8))

    def test_supply_change(self):
        self.assertEqual(
            normalize_supply_change("0.123456"), Decimal("0.1235")
        )
        self.assertEqual(
            normalize_supply_change("-1.23456"), Decimal("-1.2346")
        )

    def test_sentiment_labels(self):
        self.assertEqual(sentiment_label_from_value(0), "Extreme Fear")
        self.assertEqual(sentiment_label_from_value(24), "Extreme Fear")
        self.assertEqual(sentiment_label_from_value(25), "Fear")
        self.assertEqual(sentiment_label_from_value(50), "Neutral")
        self.assertEqual(sentiment_label_from_value(60), "Greed")
        self.assertEqual(sentiment_label_from_value(80), "Extreme Greed")
        self.assertIsNone(sentiment_label_from_value(None))


class TestValidation(unittest.TestCase):
    def _base(self, **kw):
        defaults = dict(
            timestamp_utc=datetime(2025, 1, 1, tzinfo=timezone.utc),
            granularity="1h",
            asset="BTC",
            source="binance-spot",
        )
        defaults.update(kw)
        return MarketRecord(**defaults)

    def test_valid_record(self):
        self.assertEqual(validate_record(self._base()), [])

    def test_invalid_granularity(self):
        errs = validate_record(self._base(granularity="5m"))
        self.assertTrue(any("granularity" in e for e in errs))

    def test_invalid_asset(self):
        errs = validate_record(self._base(asset="DOGE"))
        self.assertTrue(any("asset" in e for e in errs))

    def test_sentiment_out_of_range(self):
        errs = validate_record(self._base(sentiment_value=101))
        self.assertTrue(any("sentiment_value" in e for e in errs))

    def test_negative_supply(self):
        errs = validate_record(
            self._base(usdt_circulating_supply=Decimal("-1"))
        )
        self.assertTrue(
            any("usdt_circulating_supply" in e for e in errs)
        )


if __name__ == "__main__":
    unittest.main()