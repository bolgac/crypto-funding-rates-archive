from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Optional

from .fetchers import (
    FundingFetcher,
    HttpClient,
    OpenInterestFetcher,
    SentimentFetcher,
    SpotFetcher,
    UsdtSupplyFetcher,
)
from .models import ASSETS, GRANULARITIES, MarketRecord
from .normalization import normalize_supply, normalize_supply_change
from .validation import validate_record
from .writers import write_csv, write_json, write_min_json

log = logging.getLogger("crypto_archive")


def _bucket(now: datetime, granularity: str) -> datetime:
    if granularity == "1h":
        return now.replace(minute=0, second=0, microsecond=0)
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


def _compute_change(
    current: Optional[Decimal], previous: Optional[Decimal]
) -> Optional[Decimal]:
    if current is None or previous is None or previous <= 0:
        return None
    return (current - previous) / previous * Decimal(100)


def fetch_all(granularity: str, http: HttpClient) -> list[MarketRecord]:
    spot = SpotFetcher(http)
    funding = FundingFetcher(http)
    oi = OpenInterestFetcher(http)
    supply = UsdtSupplyFetcher(http)
    sentiment = SentimentFetcher(http)

    snap = sentiment.fetch()
    supply_snap = supply.fetch()
    supply_change = supply_snap.get("change_24h")

    ts = _bucket(datetime.now(timezone.utc), granularity)
    records: list[MarketRecord] = []

    for asset in ASSETS:
        sources: list[str] = []

        spot_price, volume, s_src = spot.fetch(asset)
        sources.append(s_src)

        f_pct = f_8h = None
        f_int: Optional[int] = None
        oi_usd = oi_base = None

        if asset != "USDT":
            f_pct, f_8h, f_int, fsrc = funding.fetch(asset)
            sources.append(fsrc)
            oi_base, oi_usd, osrc = oi.fetch(asset, spot_price)
            sources.append(osrc)

        circ = supply_snap.get("circulating") if asset == "USDT" else None
        change = supply_change if asset == "USDT" else None

        rec = MarketRecord(
            timestamp_utc=ts,
            granularity=granularity,  # type: ignore[arg-type]
            asset=asset,
            source="+".join(s for s in sources if s),
            spot_price_usd=spot_price,
            volume_24h_usd=volume,
            funding_rate_pct=f_pct,
            funding_rate_8h_pct=f_8h,
            funding_interval_hours=f_int,
            open_interest_usd=oi_usd,
            open_interest_base=oi_base,
            usdt_circulating_supply=normalize_supply(circ),
            usdt_supply_change_24h_pct=normalize_supply_change(change),
            sentiment_value=snap.get("value"),
            sentiment_label=snap.get("label"),
        )
        errors = validate_record(rec)
        if errors:
            log.warning("skip %s: %s", asset, errors)
            continue
        records.append(rec)
    return records


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="crypto-archive",
        description="Standalone fetcher/normalizer for the Crypto Funding Rates & Market Archive.",
    )
    parser.add_argument(
        "--granularity",
        choices=list(GRANULARITIES),
        default="1h",
        help="1h veya 1d",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data"),
        help="Output directory (default: ./data)",
    )
    parser.add_argument(
        "--format",
        choices=["json", "min", "csv", "all"],
        default="all",
    )
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    http = HttpClient()
    records = fetch_all(args.granularity, http)
    if not records:
        log.error("no records fetched")
        return 1

    out = args.output
    out.mkdir(parents=True, exist_ok=True)

    if args.format in ("json", "all"):
        write_json(records, out / "market.json")
        log.info("wrote %s", out / "market.json")
    if args.format in ("min", "all"):
        write_min_json(records, out / "market.min.json")
        log.info("wrote %s", out / "market.min.json")
    if args.format in ("csv", "all"):
        write_csv(records, out / "market.csv")
        log.info("wrote %s", out / "market.csv")

    return 0


if __name__ == "__main__":
    sys.exit(main())