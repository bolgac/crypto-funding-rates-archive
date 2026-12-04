"""Read data/market.json with only the Python standard library."""
from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path


def main() -> None:
    path = Path(__file__).resolve().parent.parent / "data" / "market.json"
    with path.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)

    print(f"schema_version={payload['schema_version']}")
    print(f"generated_at={payload['generated_at']}")
    print(f"records={len(payload['records'])}")

    latest_btc = next(
        (
            r
            for r in reversed(payload["records"])
            if r["asset"] == "BTC" and r["granularity"] == "1h"
        ),
        None,
    )
    if latest_btc:
        print("latest BTC 1h snapshot:")
        print(f"  timestamp_utc        = {latest_btc['timestamp_utc']}")
        print(f"  spot_price_usd       = {Decimal(latest_btc['spot_price_usd'])}")
        print(f"  funding_rate_8h_pct  = {latest_btc['funding_rate_8h_pct']}")
        print(f"  sentiment_label      = {latest_btc['sentiment_label']}")


if __name__ == "__main__":
    main()