from __future__ import annotations

import json
import unittest
from pathlib import Path

try:
    import jsonschema

    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schemas" / "market.schema.json"
DATA = ROOT / "data" / "market.json"


@unittest.skipUnless(HAS_JSONSCHEMA, "jsonschema not installed")
class TestSchemaStructure(unittest.TestCase):
    def test_schema_loads(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"],
                         "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(
            schema["properties"]["schema_version"]["const"], "1.2.0"
        )

    def test_schema_has_required_fields(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        required = schema["$defs"]["record"]["required"]
        expected = {
            "timestamp", "granularity", "exchange", "symbol",
            "funding_rate", "funding_rate_8h_pct",
            "mark_price", "volume_24h_usd",
            "open_interest", "fear_greed_index", "btc_dominance",
        }
        self.assertEqual(set(required), expected)

    def test_schema_granularity_enum(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        gran = schema["$defs"]["record"]["properties"]["granularity"]
        self.assertEqual(set(gran["enum"]), {"1h", "1d"})

    def test_schema_rejects_unknown_field(self):
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        bad = {
            "schema_version": "1.2.0",
            "generated_at": "2026-12-05T20:14:53Z",
            "records": [{
                "timestamp": "2026-12-05T20:00:00Z",
                "granularity": "1h",
                "exchange": "binance",
                "symbol": "BTCUSDT",
                "funding_rate": None,
                "funding_rate_8h_pct": None,
                "mark_price": None,
                "volume_24h_usd": None,
                "open_interest": None,
                "fear_greed_index": None,
                "btc_dominance": None,
                "unexpected_field": 123,
            }],
        }
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, schema)


@unittest.skipUnless(HAS_JSONSCHEMA, "jsonschema not installed")
class TestDataFile(unittest.TestCase):
    def test_market_json_matches_schema(self):
        if not DATA.exists():
            self.skipTest(f"{DATA} not found")
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        payload = json.loads(DATA.read_text(encoding="utf-8"))
        jsonschema.validate(instance=payload, schema=schema)

    def test_market_json_structure(self):
        if not DATA.exists():
            self.skipTest(f"{DATA} not found")
        payload = json.loads(DATA.read_text(encoding="utf-8"))
        self.assertIn("schema_version", payload)
        self.assertIn("generated_at", payload)
        self.assertIn("records", payload)
        self.assertIsInstance(payload["records"], list)

    def test_dual_exchange_coverage(self):
        """Boş olmayan veride her symbol için iki borsa kaydı."""
        if not DATA.exists():
            self.skipTest(f"{DATA} not found")
        payload = json.loads(DATA.read_text(encoding="utf-8"))
        records = payload["records"]
        if not records:
            self.skipTest("data file empty")

        keys: dict[tuple[str, str], set[str]] = {}
        for r in records:
            exchange = r["exchange"].split("+")[0]
            key = (r["symbol"], r["granularity"])
            keys.setdefault(key, set()).add(exchange)

        for (sym, gran), exchanges in keys.items():
            self.assertEqual(
                exchanges, {"binance", "bybit"},
                f"{sym}/{gran} missing exchange — got {exchanges}",
            )

    def test_all_granularities_present(self):
        if not DATA.exists():
            self.skipTest(f"{DATA} not found")
        payload = json.loads(DATA.read_text(encoding="utf-8"))
        grans = {r["granularity"] for r in payload["records"]}
        if grans:
            self.assertEqual(grans, {"1h", "1d"})

    def test_timestamps_format(self):
        if not DATA.exists():
            self.skipTest(f"{DATA} not found")
        import re
        payload = json.loads(DATA.read_text(encoding="utf-8"))
        pat = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
        for r in payload["records"]:
            self.assertRegex(r["timestamp"], pat)


if __name__ == "__main__":
    unittest.main()