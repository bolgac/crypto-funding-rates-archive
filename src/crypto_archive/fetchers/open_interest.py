from __future__ import annotations

from decimal import Decimal
from typing import Optional

from ..assets import BY_SYMBOL
from ..normalization import normalize_open_interest
from .base import HttpClient


class OpenInterestFetcher:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def fetch_for(
        self, exchange: str, asset: str, mark_price: Optional[Decimal]
    ) -> tuple[Optional[Decimal], str]:
        cfg = BY_SYMBOL.get(asset)
        if cfg is None :
            return None, ""

        if exchange == "binance" and cfg.binance_futures:
            try:
                base = self._binance_current(cfg.binance_futures)
                return self._to_usd(base, mark_price), "binance-oi"
            except Exception:
                return None, ""

        if exchange == "bybit" and cfg.bybit_linear:
            try:
                base = self._bybit_current(cfg.bybit_linear)
                return self._to_usd(base, mark_price), "bybit-oi"
            except Exception:
                return None, ""

        return None, ""

    def fetch_daily_for(
        self, exchange: str, asset: str, mark_price: Optional[Decimal]
    ) -> tuple[Optional[Decimal], str]:
        cfg = BY_SYMBOL.get(asset)
        if cfg is None:
            return None, ""

        if exchange == "binance" and cfg.binance_futures:
            try:
                data = self._http.get_json(
                    f"https://fapi.binance.com/futures/data/openInterestHist"
                    f"?symbol={cfg.binance_futures}&period=1d&limit=2"
                )
                if data:
                    item = data[-2] if len(data) >= 2 else data[-1]
                    usd = Decimal(str(item["sumOpenInterestValue"]))
                    return normalize_open_interest(usd), "binance-oi-daily"
            except Exception:
                pass

        if exchange == "bybit" and cfg.bybit_linear:
            try:
                data = self._http.get_json(
                    f"https://api.bybit.com/v5/market/open-interest"
                    f"?category=linear&symbol={cfg.bybit_linear}"
                    f"&intervalTime=1d&limit=2"
                )
                items = data["result"]["list"]
                if len(items) >= 2:
                    base = Decimal(str(items[1]["openInterest"]))
                    return self._to_usd(base, mark_price), "bybit-oi-daily"
                if len(items) == 1:
                    base = Decimal(str(items[0]["openInterest"]))
                    return self._to_usd(base, mark_price), "bybit-oi-daily"
            except Exception:
                pass

        return None, ""

    @staticmethod
    def _to_usd(
        base: Decimal, mark_price: Optional[Decimal]
    ) -> Optional[Decimal]:
        if base is None or mark_price is None:
            return None
        return normalize_open_interest(base * mark_price)

    def _binance_current(self, sym: str) -> Decimal:
        data = self._http.get_json(
            f"https://fapi.binance.com/fapi/v1/openInterest?symbol={sym}"
        )
        return Decimal(str(data["openInterest"]))

    def _bybit_current(self, sym: str) -> Decimal:
        data = self._http.get_json(
            f"https://api.bybit.com/v5/market/open-interest"
            f"?category=linear&symbol={sym}&intervalTime=5min&limit=1"
        )
        return Decimal(str(data["result"]["list"][0]["openInterest"]))