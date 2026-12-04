from __future__ import annotations

from .models import ASSETS, GRANULARITIES, SENTIMENT_LABELS, MarketRecord


def validate_record(record: MarketRecord) -> list[str]:
    errors: list[str] = []

    if record.granularity not in GRANULARITIES:
        errors.append(f"invalid granularity: {record.granularity!r}")
    if record.asset not in ASSETS:
        errors.append(f"invalid asset: {record.asset!r}")

    if record.sentiment_value is not None:
        if not (0 <= record.sentiment_value <= 100):
            errors.append(
                f"sentiment_value out of range: {record.sentiment_value}"
            )
    if (
        record.sentiment_label is not None
        and record.sentiment_label not in SENTIMENT_LABELS
    ):
        errors.append(f"invalid sentiment_label: {record.sentiment_label!r}")

    if (
        record.funding_interval_hours is not None
        and record.funding_interval_hours <= 0
    ):
        errors.append("funding_interval_hours must be > 0")

    for name in (
        "spot_price_usd",
        "volume_24h_usd",
        "open_interest_usd",
        "open_interest_base",
        "usdt_circulating_supply",
    ):
        v = getattr(record, name)
        if v is not None and v < 0:
            errors.append(f"{name} must be >= 0")

    return errors