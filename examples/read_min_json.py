"""Read data/market.min.json (minified) using only the standard library."""
from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    path = Path(__file__).resolve().parent.parent / "data" / "market.min.json"
    with path.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)

    usdt_daily = [
        r
        for r in payload["records"]
        if r["asset"] == "USDT" and r["granularity"] == "1d"
    ]
    if usdt_daily:
        last = usdt_daily[-1]
        print("USDT daily snapshot:")
        print(f"  circulating  = {last['usdt_circulating_supply']}")
        print(f"  24h change % = {last['usdt_supply_change_24h_pct']}")


if __name__ == "__main__":
    main()