from __future__ import annotations

from decimal import Decimal
from typing import Optional

from ..normalization import normalize_oi_base, normalize_oi_usd
from .base import HttpClient

_SYMBOLS = {"BTC": "BTCUSDT",
    "ETH": "ETHUSDT",
    "SOL": "SOLUSDT",
    "XRP": "XRPUSDT",
    "BNB": "BNBUSDT",
    "DOGE": "DOGEUSDT",
    "SUI": "SUIUSDT",
    "AVAX": "AVAXUSDT",
    "LINK": "LINKUSDT",
    "USDC": "USDCUSDT"}

class OpenInterestFetcher:
    """Açık pozisyon. Primary: Binance Futures. Fallback: Bybit v5."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def fetch(
        self, asset: str, spot_price: Optional[Decimal]
    ) -> tuple[Optional[Decimal], Optional[Decimal], str]:
        if asset not in _SYMBOLS:
            return None, None, "oi-n/a"
        sym = _SYMBOLS[asset]

        for name, call in (
            ("binance-oi", self._binance),
            ("bybit-oi", self._bybit),
        ):
            try:
                base = call(sym)
                usd = (
                    normalize_oi_usd(base * spot_price)
                    if (base and spot_price)
                    else None
                )
                return normalize_oi_base(base), usd, name
            except Exception:
                continue
        return None, None, "oi-failed"

    def _binance(self, sym: str) -> Decimal:
        data = self._http.get_json(
            f"https://fapi.binance.com/fapi/v1/openInterest?symbol={sym}"
        )
        return Decimal(str(data["openInterest"]))

    def _bybit(self, sym: str) -> Decimal:
        data = self._http.get_json(
            f"https://api.bybit.com/v5/market/open-interest"
            f"?category=linear&symbol={sym}&intervalTime=5min&limit=1"
        )
        return Decimal(str(data["result"]["list"][0]["openInterest"]))