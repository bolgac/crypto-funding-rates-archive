from __future__ import annotations

import csv
import json
import tempfile
import unittest
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from src.crypto_archive.models import CSV_FIELDS, MarketRecord, SCHEMA_VERSION
from src.crypto_archive.writers import write_csv, write_json, write_min_json


def _btc_1h() -> MarketRecord:
    return MarketRecord(
        timestamp=datetime(2026, 12, 5, 20, 0, tzinfo=timezone.utc),
        granularity="1h",
        exchange="binance+binance-futures+binance-oi+coingecko+alternative.me",
        symbol="BTCUSDT",
        funding_rate=Decimal("0.00010000"),
        funding_rate_8h_pct=Decimal("0.01000000"),
        mark_price=Decimal("98500.12345678"),
        volume_24h_usd=Decimal("30001234567.89"),
        open_interest=Decimal("1523456789.00"),
        fear_greed_index=62,
        btc_dominance=Decimal("52.3400"),
    )


def _partial_record() -> MarketRecord:
    """Null değerlerin doğru işlendiğini test etmek için temsili kayıt."""
    return MarketRecord(
        timestamp=datetime(2026, 12, 5, 20, 0, tzinfo=timezone.utc),
        granularity="1h",
        exchange="bybit+coingecko+alternative.me",
        symbol="LINKUSDT",
        funding_rate=None,
        funding_rate_8h_pct=None,
        mark_price=None,  # Test için null
        volume_24h_usd=None,
        open_interest=None,
        fear_greed_index=62,
        btc_dominance=Decimal("52.3400"),
    )


class TestJsonWriter(unittest.TestCase):
    def test_envelope_fields(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.json"
            write_json([_btc_1h()], p)
            payload = json.loads(p.read_text(encoding="utf-8"))
            self.assertEqual(payload["schema_version"], SCHEMA_VERSION)
            self.assertIn("generated_at", payload)
            self.assertEqual(len(payload["records"]), 1)

    def test_null_preserved(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.json"
            write_json([_partial_record()], p)
            payload = json.loads(p.read_text(encoding="utf-8"))
            r = payload["records"][0]
            self.assertIsNone(r["funding_rate"])
            self.assertIsNone(r["funding_rate_8h_pct"])
            self.assertIsNone(r["mark_price"])
            self.assertIsNone(r["volume_24h_usd"])
            self.assertIsNone(r["open_interest"])

    def test_pretty_format(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.json"
            write_json([_btc_1h()], p)
            text = p.read_text(encoding="utf-8")
            # Pretty print → indent var
            self.assertIn("\n  ", text)


class TestMinJsonWriter(unittest.TestCase):
    def test_no_whitespace(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.min.json"
            write_min_json([_btc_1h()], p)
            text = p.read_text(encoding="utf-8").strip()
            # Tek satır, boşluk yok
            self.assertEqual(text.count("\n"), 0)
            self.assertNotIn(", ", text)

    def test_parseable(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.min.json"
            write_min_json([_btc_1h(), _partial_record()], p)
            payload = json.loads(p.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["records"]), 2)


class TestCsvWriter(unittest.TestCase):
    def test_header_matches_fields(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.csv"
            write_csv([_btc_1h()], p)
            with p.open(newline="") as f:
                reader = csv.DictReader(f)
                self.assertEqual(tuple(reader.fieldnames), CSV_FIELDS)

    def test_null_becomes_empty_string(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.csv"
            write_csv([_partial_record()], p)
            with p.open(newline="") as f:
                row = next(csv.DictReader(f))
            self.assertEqual(row["funding_rate"], "")
            self.assertEqual(row["funding_rate_8h_pct"], "")
            self.assertEqual(row["mark_price"], "")
            self.assertEqual(row["volume_24h_usd"], "")
            self.assertEqual(row["open_interest"], "")
            self.assertEqual(row["fear_greed_index"], "62")

    def test_no_blank_lines(self):
        """Windows \\r\\r\\n regresyon testi — boş satır olmamalı."""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.csv"
            write_csv([_btc_1h(), _partial_record()], p)
            raw = p.read_text(encoding="utf-8")
            lines = raw.splitlines()
            # 1 header + 2 record = 3 satır, boş satır yok
            self.assertEqual(len(lines), 3)
            for line in lines:
                self.assertNotEqual(line.strip(), "")
            # CRLF çift olmamalı
            self.assertNotIn("\r\r", raw)

    def test_lineterminator_is_lf(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.csv"
            write_csv([_btc_1h()], p)
            raw = p.read_bytes()
            self.assertNotIn(b"\r", raw)  # LF only

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "market.csv"
            write_csv([_btc_1h(), _partial_record()], p)
            with p.open(newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["symbol"], "BTCUSDT")
            self.assertEqual(rows[1]["symbol"], "LINKUSDT")
            self.assertEqual(
                rows[0]["funding_rate_8h_pct"], "0.01000000"
            )


class TestAllWritersAgree(unittest.TestCase):
    def test_json_and_csv_same_records(self):
        records = [_btc_1h(), _partial_record()]
        with tempfile.TemporaryDirectory() as td:
            j = Path(td) / "market.json"
            c = Path(td) / "market.csv"
            write_json(records, j)
            write_csv(records, c)

            json_payload = json.loads(j.read_text(encoding="utf-8"))
            with c.open(newline="") as f:
                csv_rows = list(csv.DictReader(f))

            self.assertEqual(
                len(json_payload["records"]), len(csv_rows)
            )
            # Aynı symbol sırası
            json_syms = [r["symbol"] for r in json_payload["records"]]
            csv_syms = [r["symbol"] for r in csv_rows]
            self.assertEqual(json_syms, csv_syms)


if __name__ == "__main__":
    unittest.main()