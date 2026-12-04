from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Optional

from . import __version__
from .assets import ASSETS, BY_SYMBOL
from .fetchers import (
    BtcDominanceFetcher,
    FundingFetcher,
    HttpClient,
    OpenInterestFetcher,
    SentimentFetcher,
    SpotFetcher,
)
from .models import GRANULARITIES, MarketRecord
from .normalization import funding_to_8h_pct
from .validation import validate_record
from .writers import write_csv, write_json, write_min_json

log = logging.getLogger("crypto_archive")

EXCHANGES: tuple[str, ...] = ("binance", "bybit")


def _bucket_1h(now: datetime) -> datetime:
    return now.replace(minute=0, second=0, microsecond=0)


def _bucket_1d(now: datetime) -> datetime:
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


def _exchange_label(exchange: str, extra_sources: list[str]) -> str:
    parts: list[str] = [exchange]
    for s in extra_sources + ["coingecko", "alternative.me"]:
        if s and s not in parts:
            parts.append(s)
    return "+".join(parts)


def _exchange_supports(cfg, exchange: str) -> bool:
    if exchange == "binance":
        return bool(cfg.binance_spot or cfg.binance_futures)
    if exchange == "bybit":
        return bool(cfg.bybit_linear)
    return False


def _resolve_mark_price(
    cfg,
    granularity: str,
    fut_mark: Optional[Decimal],
    spot_price: Optional[Decimal],
) -> Optional[Decimal]:
    if cfg.is_stablecoin:
        return spot_price if spot_price is not None else fut_mark

    if granularity == "1h" and fut_mark is not None:
        return fut_mark
    return spot_price if spot_price is not None else fut_mark

def _build_record(
    asset: str,
    exchange: str,
    granularity: str,
    ts: datetime,
    fear_greed: Optional[int],
    btc_dom: Optional[Decimal],
    spot: SpotFetcher,
    funding: FundingFetcher,
    oi: OpenInterestFetcher,
) -> Optional[MarketRecord]:
    cfg = BY_SYMBOL[asset]
    extra_sources: list[str] = []

    fut_mark: Optional[Decimal] = None
    f_rate: Optional[Decimal] = None
    interval: Optional[int] = None
    spot_price: Optional[Decimal] = None
    volume: Optional[Decimal] = None

    if granularity == "1h":
        f_rate, interval, fut_mark, fsrc = funding.fetch_for(exchange, asset)
        if fsrc:
            extra_sources.append(fsrc)

        spot_price, volume, ssrc = spot.fetch_for(exchange, asset)
        if ssrc:
            extra_sources.append(ssrc)
    else:  # 1d
        f_rate, interval, fsrc = funding.fetch_daily_for(exchange, asset)
        if fsrc:
            extra_sources.append(fsrc)

        spot_price, volume, ssrc = spot.fetch_daily_for(exchange, asset)
        if ssrc:
            extra_sources.append(ssrc)

    mark_price = _resolve_mark_price(cfg, granularity, fut_mark, spot_price)

    open_interest: Optional[Decimal] = None
    if mark_price is not None:
        if granularity == "1h":
            open_interest, osrc = oi.fetch_for(exchange, asset, mark_price)
        else:
            open_interest, osrc = oi.fetch_daily_for(exchange, asset, mark_price)
        if osrc:
            extra_sources.append(osrc)

    if all(v is None for v in (f_rate, mark_price, volume, open_interest)):
        return None

    f8 = funding_to_8h_pct(f_rate, interval) if f_rate is not None else None

    return MarketRecord(
        timestamp=ts,
        granularity=granularity,  # type: ignore[arg-type]
        exchange=_exchange_label(exchange, extra_sources),
        symbol=cfg.display_symbol,
        funding_rate=f_rate,
        funding_rate_8h_pct=f8,
        mark_price=mark_price,
        volume_24h_usd=volume,
        open_interest=open_interest,
        fear_greed_index=fear_greed,
        btc_dominance=btc_dom,
    )

def fetch_all(
    granularities: list[str], http: HttpClient
) -> list[MarketRecord]:
    spot = SpotFetcher(http)
    funding = FundingFetcher(http)
    oi = OpenInterestFetcher(http)
    sentiment = SentimentFetcher(http)
    btc_dom_fetcher = BtcDominanceFetcher(http)

    log.info("fetching fear & greed (alternative.me)...")
    fear_greed = sentiment.fetch()
    log.info("  fear_greed_index = %s", fear_greed)

    log.info("fetching BTC dominance (CoinGecko /global)...")
    btc_dom = btc_dom_fetcher.fetch()
    log.info("  btc_dominance = %s", btc_dom)

    now = datetime.now(timezone.utc)
    records: list[MarketRecord] = []

    for gran in granularities:
        ts = _bucket_1h(now) if gran == "1h" else _bucket_1d(now)
        log.info(
            "building %s records at %s",
            gran, ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        )

        for asset in ASSETS:
            cfg = BY_SYMBOL[asset]
            for exchange in EXCHANGES:
                if not _exchange_supports(cfg, exchange):
                    continue

                rec = _build_record(
                    asset, exchange, gran, ts,
                    fear_greed, btc_dom,
                    spot, funding, oi,
                )
                if rec is None:
                    log.warning(
                        "skip %s/%s/%s — no data from exchange",
                        asset, exchange, gran,
                    )
                    continue

                errors = validate_record(rec)
                if errors:
                    log.warning(
                        "skip %s/%s/%s: %s",
                        asset, exchange, gran, errors,
                    )
                    continue

                records.append(rec)
                log.info(
                    "  ✓ [%s] %-6s %-7s mark=%s fund8h=%s vol=%s oi=%s",
                    gran, asset, exchange,
                    rec.mark_price, rec.funding_rate_8h_pct,
                    rec.volume_24h_usd, rec.open_interest,
                )

    return records


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="crypto-archive",
        description="Standalone fetcher for the Crypto Funding Rates & Market Archive.",
    )
    p.add_argument(
        "--granularity", choices=["1h", "1d", "both"], default="both"
    )
    p.add_argument("--output", type=Path, default=Path("data"))
    p.add_argument(
        "--format", choices=["json", "min", "csv", "all"], default="all"
    )
    p.add_argument("--timeout", type=int, default=10)
    p.add_argument("--verbose", action="store_true")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
        force=True,
    )

    granularities = (
        list(GRANULARITIES)
        if args.granularity == "both"
        else [args.granularity]
    )

    log.info(
        "crypto-archive %s — gran=%s format=%s timeout=%ss output=%s",
        __version__, ",".join(granularities),
        args.format, args.timeout, args.output.resolve(),
    )

    http = HttpClient(timeout=args.timeout)
    try:
        records = fetch_all(granularities, http)
    except KeyboardInterrupt:
        log.warning("interrupted")
        return 130
    except Exception:
        log.exception("fetch failed")
        return 1

    if not records:
        log.error("no records fetched")
        return 1

    out = args.output
    out.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    if args.format in ("json", "all"):
        p = out / "market.json"
        write_json(records, p)
        written.append(p)
    if args.format in ("min", "all"):
        p = out / "market.min.json"
        write_min_json(records, p)
        written.append(p)
    if args.format in ("csv", "all"):
        p = out / "market.csv"
        write_csv(records, p)
        written.append(p)

    for p in written:
        log.info("wrote %s", p.resolve())

    by_exchange: dict[str, int] = {}
    for r in records:
        key = r.exchange.split("+")[0]
        by_exchange[key] = by_exchange.get(key, 0) + 1
    log.info(
        "done: %d records — by_exchange=%s", len(records), by_exchange
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())