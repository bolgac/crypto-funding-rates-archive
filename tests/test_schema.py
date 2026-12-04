"""Validate data/market.json against schemas/market.schema.json.

Runs only if `jsonschema` is installed; otherwise skipped.
"""
from __future__ import annotations

import json
import unittest
from pathlib import Path

try:
    import jsonschema  # type: ignore

    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schemas" / "market.schema.json"
DATA = ROOT / "data" / "market.json"


@unittest.skipUnless(HAS_JSONSCHEMA, "jsonschema not installed")
class TestSchema(unittest.TestCase):
    def test_market_json_matches_schema(self):
        if not DATA.exists():
            self.skipTest(f"{DATA} not found")
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        payload = json.loads(DATA.read_text(encoding="utf-8"))
        jsonschema.validate(instance=payload, schema=schema)


if __name__ == "__main__":
    unittest.main()