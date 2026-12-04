from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Literal, Optional

Granularity = Literal["1h", "1d"]
SentimentLabel = Literal[
    "Extreme Fear", "Fear", "Neutral", "Greed", "Extreme Greed"
]

ASSETS: tuple[str, ...] = ("BTC", "ETH", "SOL", "XRP", "BNB", "DOGE", "SUI", "AVAX",  "LINK", "USDT", "USDC")
GRANULARITIES: tuple[Granularity, ...] = ("1h", "1d")
SENTIMENT_LABELS: tuple[str, ...] = (
    "Extreme Fear", "Fear", "Neutral", "Greed", "Extreme Greed"
)

SCHEMA_VERSION = "1.0.0"

CSV_FIELDS: tuple[str, ...] = (
    "timestamp_utc",
    "granularity",
    "asset",
    "source",
    "spot_price_usd",
    "volume_24h_usd",
    "funding_rate_pct",
    "funding_rate_8h_pct",
    "funding_interval_hours",
    "open_interest_usd",
    "open_interest_base",
    "usdt_circulating_supply",
    "usdt_supply_change_24h_pct",
    "sentiment_value",
    "sentiment_label",
)


@dataclass(frozen=True)
class MarketRecord:
    timestamp_utc: datetime
    granularity: Granularity
    asset: str
    source: str
    spot_price_usd: Optional[Decimal] = None
    volume_24h_usd: Optional[Decimal] = None
    funding_rate_pct: Optional[Decimal] = None
    funding_rate_8h_pct: Optional[Decimal] = None
    funding_interval_hours: Optional[int] = None
    open_interest_usd: Optional[Decimal] = None
    open_interest_base: Optional[Decimal] = None
    usdt_circulating_supply: Optional[Decimal] = None
    usdt_supply_change_24h_pct: Optional[Decimal] = None
    sentiment_value: Optional[int] = None
    sentiment_label: Optional[SentimentLabel] = None

    def as_dict(self) -> dict:
        return {
            "timestamp_utc": self.timestamp_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "granularity": self.granularity,
            "asset": self.asset,
            "source": self.source,
            "spot_price_usd": _s(self.spot_price_usd),
            "volume_24h_usd": _s(self.volume_24h_usd),
            "funding_rate_pct": _s(self.funding_rate_pct),
            "funding_rate_8h_pct": _s(self.funding_rate_8h_pct),
            "funding_interval_hours": self.funding_interval_hours,
            "open_interest_usd": _s(self.open_interest_usd),
            "open_interest_base": _s(self.open_interest_base),
            "usdt_circulating_supply": _s(self.usdt_circulating_supply),
            "usdt_supply_change_24h_pct": _s(self.usdt_supply_change_24h_pct),
            "sentiment_value": self.sentiment_value,
            "sentiment_label": self.sentiment_label,
        }


def _s(v: Optional[Decimal]) -> Optional[str]:
    return None if v is None else format(v, "f")