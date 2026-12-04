from __future__ import annotations

import unittest
from decimal import Decimal

from src.crypto_archive.normalization import (
    funding_to_8h_pct,
    normalize_btc_dominance,
    normalize_funding,
    normalize_open_interest,
    normalize_price,
    normalize_volume,
    to_decimal,
)


class TestToDecimal(unittest.TestCase):
    def test_round_half_up(self):
        self.assertEqual(to_decimal("1.005", 2), Decimal("1.01"))
        self.assertEqual(to_decimal("1.004", 2), Decimal("1.00"))
        self.assertEqual(to_decimal("1.015", 2), Decimal("1.02"))
        self.assertEqual(to_decimal("-1.005", 2), Decimal("-1.01"))

    def test_none_and_empty(self):
        self.assertIsNone(to_decimal(None, 2))
        self.assertIsNone(to_decimal("", 2))

    def test_decimal_passthrough(self):
        self.assertEqual(
            to_decimal(Decimal("1.234"), 2), Decimal("1.23")
        )

    def test_invalid_input(self):
        self.assertIsNone(to_decimal("not-a-number", 2))


class TestNormalizeFunding(unittest.TestCase):
    def test_eight_places(self):
        self.assertEqual(
            normalize_funding("0.00010000"), Decimal("0.00010000")
        )
        self.assertEqual(
            normalize_funding("0.000100001234"), Decimal("0.00010000")
        )


class TestNormalizePrice(unittest.TestCase):
    def test_eight_places(self):
        self.assertEqual(
            normalize_price("98500.1234567891"),
            Decimal("98500.12345679"),
        )
        self.assertEqual(normalize_price(0), Decimal("0.00000000"))


class TestNormalizeVolume(unittest.TestCase):
    def test_two_places(self):
        self.assertEqual(
            normalize_volume("30000000000.125"),
            Decimal("30000000000.13"),
        )
        self.assertEqual(normalize_volume("1234"), Decimal("1234.00"))


class TestNormalizeOpenInterest(unittest.TestCase):
    def test_two_places(self):
        self.assertEqual(
            normalize_open_interest("1523456789.123"),
            Decimal("1523456789.12"),
        )


class TestNormalizeBtcDominance(unittest.TestCase):
    def test_four_places(self):
        self.assertEqual(
            normalize_btc_dominance("52.345678"), Decimal("52.3457")
        )
        self.assertEqual(
            normalize_btc_dominance("52.34"), Decimal("52.3400")
        )


class TestFundingTo8hPct(unittest.TestCase):
    """funding_rate (decimal) + interval → 8h-equivalent percent."""

    def test_8h_interval(self):
        self.assertEqual(
            funding_to_8h_pct(Decimal("0.00010000"), 8),
            Decimal("0.01000000"),
        )

    def test_4h_interval(self):
        self.assertEqual(
            funding_to_8h_pct(Decimal("0.00010000"), 4),
            Decimal("0.02000000"),
        )

    def test_1h_interval(self):
        self.assertEqual(
            funding_to_8h_pct(Decimal("0.00010000"), 1),
            Decimal("0.08000000"),
        )

    def test_24h_period_daily_sum(self):
        self.assertEqual(
            funding_to_8h_pct(Decimal("0.00035000"), 24),
            Decimal("0.01166667"),
        )

    def test_default_interval(self):
        self.assertEqual(
            funding_to_8h_pct(Decimal("0.00010000"), None),
            Decimal("0.01000000"),
        )

    def test_none_input(self):
        self.assertIsNone(funding_to_8h_pct(None, 8))

    def test_negative_rate(self):
        self.assertEqual(
            funding_to_8h_pct(Decimal("-0.00010000"), 8),
            Decimal("-0.01000000"),
        )


if __name__ == "__main__":
    unittest.main()