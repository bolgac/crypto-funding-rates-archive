from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional

from .assets import ASSETS  # re-export

Granularity = Literal["1h", "1d"]
GRANULARITIES: tuple[Granularity, ...] = ("1h", "1d")
SCHEMA_VERSION = "1.2.0"

CSV_FIELDS: tuple[str, ...] = (
    "timestamp",
    "granularity",
    "exchange",
    "symbol",
    "funding_rate",
    "funding_rate_8h_pct",
    "mark_price",
    "volume_24h_usd",
    "open_interest",
    "fear_greed_index",
    "btc_dominance",
)


@dataclass(frozen=True)
class MarketRecord:
    timestamp: datetime
    granularity: Granularity
    exchange: str
    symbol: str
    funding_rate: Optional[Decimal] = None         # raw decimal per settlement
    funding_rate_8h_pct: Optional[Decimal] = None  # 8h-equivalent percent
    mark_price: Optional[Decimal] = None           # USD
    volume_24h_usd: Optional[Decimal] = None       # USD
    open_interest: Optional[Decimal] = None        # USD
    fear_greed_index: Optional[int] = None         # 0–100
    btc_dominance: Optional[Decimal] = None        # percent

    def as_dict(self) -> dict:
        return {
            "timestamp": self.timestamp.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "granularity": self.granularity,
            "exchange": self.exchange,
            "symbol": self.symbol,
            "funding_rate": _s(self.funding_rate),
            "funding_rate_8h_pct": _s(self.funding_rate_8h_pct),
            "mark_price": _s(self.mark_price),
            "volume_24h_usd": _s(self.volume_24h_usd),
            "open_interest": _s(self.open_interest),
            "fear_greed_index": self.fear_greed_index,
            "btc_dominance": _s(self.btc_dominance),
        }


def _s(v: Optional[Decimal]) -> Optional[str]:
    return None if v is None else format(v, "f")