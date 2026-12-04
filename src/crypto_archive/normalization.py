from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

PLACES_FUNDING = 8
PLACES_PRICE = 8
PLACES_VOLUME = 2
PLACES_OI = 2
PLACES_DOMINANCE = 4


def to_decimal(value, places: int) -> Optional[Decimal]:
    if value is None or value == "":
        return None
    try:
        d = value if isinstance(value, Decimal) else Decimal(str(value))
    except Exception:
        return None
    return d.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def normalize_funding(v):       return to_decimal(v, PLACES_FUNDING)
def normalize_price(v):         return to_decimal(v, PLACES_PRICE)
def normalize_volume(v):        return to_decimal(v, PLACES_VOLUME)
def normalize_open_interest(v): return to_decimal(v, PLACES_OI)
def normalize_btc_dominance(v): return to_decimal(v, PLACES_DOMINANCE)


def funding_to_8h_pct(
    rate: Optional[Decimal], source_period_hours: Optional[int]
) -> Optional[Decimal]:
    if rate is None:
        return None
    period = source_period_hours if source_period_hours and source_period_hours > 0 else 8
    pct = rate * Decimal(8) / Decimal(period) * Decimal(100)
    return to_decimal(pct, PLACES_FUNDING)