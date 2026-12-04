from __future__ import annotations

from .models import GRANULARITIES, MarketRecord


def validate_record(record: MarketRecord) -> list[str]:
    errors: list[str] = []

    if record.granularity not in GRANULARITIES:
        errors.append(f"invalid granularity: {record.granularity!r}")
    if not record.symbol or not isinstance(record.symbol, str):
        errors.append("symbol must be a non-empty string")
    if not record.exchange:
        errors.append("exchange must be a non-empty string")

    if record.fear_greed_index is not None and not (
        0 <= record.fear_greed_index <= 100
    ):
        errors.append(f"fear_greed_index out of range: {record.fear_greed_index}")

    if record.btc_dominance is not None and not (
        0 <= record.btc_dominance <= 100
    ):
        errors.append(f"btc_dominance out of range: {record.btc_dominance}")

    for name in ("mark_price", "volume_24h_usd", "open_interest"):
        v = getattr(record, name)
        if v is not None and v < 0:
            errors.append(f"{name} must be >= 0")

    return errors