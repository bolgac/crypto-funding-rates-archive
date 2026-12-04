from __future__ import annotations

from decimal import Decimal
from typing import Optional

from ..normalization import funding_to_8h, normalize_funding_pct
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

class FundingFetcher:
    """Funding oranı. Primary: Binance Futures. Fallback: Bybit v5."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http
        self._interval_cache: dict[str, int] = {}

    def fetch(
        self, asset: str
    ) -> tuple[
        Optional[Decimal], Optional[Decimal], Optional[int], str
    ]:
        if asset not in _SYMBOLS:
            return None, None, None, "funding-n/a"
        sym = _SYMBOLS[asset]

        try:
            pct, interval, src = self._binance(sym)
            return pct, funding_to_8h(pct, interval), interval, src
        except Exception:
            pass

        try:
            pct, interval, src = self._bybit(sym)
            return pct, funding_to_8h(pct, interval), interval, src
        except Exception:
            return None, None, None, "funding-failed"

    def _binance(self, sym: str):
        data = self._http.get_json(
            f"https://fapi.binance.com/fapi/v1/premiumIndex?symbol={sym}"
        )
        pct = normalize_funding_pct(
            Decimal(str(data["lastFundingRate"])) * Decimal(100)
        )
        interval = self._binance_interval(sym)
        return pct, interval, "binance-futures"

    def _binance_interval(self, sym: str) -> int:
        if sym in self._interval_cache:
            return self._interval_cache[sym]
        try:
            data = self._http.get_json(
                "https://fapi.binance.com/fapi/v1/fundingInfo"
            )
            for item in data:
                if item.get("symbol") == sym:
                    h = int(item.get("fundingIntervalHours", 8))
                    self._interval_cache[sym] = h
                    return h
        except Exception:
            pass
        self._interval_cache[sym] = 8
        return 8

    def _bybit(self, sym: str):
        data = self._http.get_json(
            f"https://api.bybit.com/v5/market/tickers"
            f"?category=linear&symbol={sym}"
        )
        item = data["result"]["list"][0]
        pct = normalize_funding_pct(
            Decimal(str(item["fundingRate"])) * Decimal(100)
        )
        interval = self._bybit_interval(sym)
        return pct, interval, "bybit-futures"

    def _bybit_interval(self, sym: str) -> int:
        if sym in self._interval_cache:
            return self._interval_cache[sym]
        try:
            data = self._http.get_json(
                f"https://api.bybit.com/v5/market/instruments-info"
                f"?category=linear&symbol={sym}"
            )
            info = data["result"]["list"][0]
            h = max(1, int(info.get("fundingInterval", 480)) // 60)
            self._interval_cache[sym] = h
            return h
        except Exception:
            self._interval_cache[sym] = 8
            return 8