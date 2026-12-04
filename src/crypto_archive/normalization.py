from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

PLACES_PRICE = 8
PLACES_VOLUME = 2
PLACES_FUNDING = 8
PLACES_OI_BASE = 8
PLACES_OI_USD = 2
PLACES_SUPPLY = 2
PLACES_SUPPLY_CHANGE = 4


def to_decimal(value, places: int) -> Optional[Decimal]:
    if value is None or value == "":
        return None
    try:
        d = value if isinstance(value, Decimal) else Decimal(str(value))
    except Exception:
        return None
    quantum = Decimal(1).scaleb(-places)
    return d.quantize(quantum, rounding=ROUND_HALF_UP)


def normalize_price(v):         return to_decimal(v, PLACES_PRICE)
def normalize_volume(v):        return to_decimal(v, PLACES_VOLUME)
def normalize_funding_pct(v):   return to_decimal(v, PLACES_FUNDING)
def normalize_oi_base(v):       return to_decimal(v, PLACES_OI_BASE)
def normalize_oi_usd(v):        return to_decimal(v, PLACES_OI_USD)
def normalize_supply(v):        return to_decimal(v, PLACES_SUPPLY)
def normalize_supply_change(v): return to_decimal(v, PLACES_SUPPLY_CHANGE)


def funding_to_8h(
    rate_pct: Optional[Decimal], interval_hours: int
) -> Optional[Decimal]:
    """Per-interval funding yüzdesini 8 saatlik eşdeğere çevir."""
    if rate_pct is None:
        return None
    interval = interval_hours if interval_hours and interval_hours > 0 else 8
    return to_decimal(
        rate_pct * Decimal(8) / Decimal(interval), PLACES_FUNDING
    )


def sentiment_label_from_value(value: Optional[int]) -> Optional[str]:
    if value is None or value < 0:
        return None
    if value <= 24:
        return "Extreme Fear"
    if value <= 44:
        return "Fear"
    if value <= 55:
        return "Neutral"
    if value <= 75:
        return "Greed"
    return "Extreme Greed"