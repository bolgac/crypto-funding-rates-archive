from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from ..assets import BY_SYMBOL
from ..normalization import normalize_funding, normalize_price
from .base import HttpClient


class FundingFetcher:
    def __init__(self, http: HttpClient) -> None:
        self._http = http
        self._interval_cache: dict[str, int] = {}

    def fetch_for(
        self, exchange: str, asset: str
    ) -> tuple[Optional[Decimal], Optional[int], Optional[Decimal], str]:
        cfg = BY_SYMBOL.get(asset)
        if cfg is None:
            return None, None, None, ""

        if exchange == "binance":
            if not cfg.binance_futures:
                return None, None, None, ""
            try:
                return self._binance_current(cfg.binance_futures)
            except Exception:
                return None, None, None, ""

        if exchange == "bybit":
            if not cfg.bybit_linear:
                return None, None, None, ""
            try:
                return self._bybit_current(cfg.bybit_linear)
            except Exception:
                return None, None, None, ""

        return None, None, None, ""

    def fetch_daily_for(
        self, exchange: str, asset: str
    ) -> tuple[Optional[Decimal], Optional[int], str]:
        cfg = BY_SYMBOL.get(asset)
        if cfg is None:
            return None, None, ""

        if exchange == "binance":
            if not cfg.binance_futures:
                return None, None, ""
            try:
                return self._binance_daily_sum(cfg.binance_futures)
            except Exception:
                return None, None, ""

        if exchange == "bybit":
            if not cfg.bybit_linear:
                return None, None, ""
            try:
                return self._bybit_daily_sum(cfg.bybit_linear)
            except Exception:
                return None, None, ""

        return None, None, ""

    def _binance_current(self, sym: str):
        data = self._http.get_json(
            f"https://fapi.binance.com/fapi/v1/premiumIndex?symbol={sym}"
        )
        rate = normalize_funding(Decimal(str(data["lastFundingRate"])))
        mark = normalize_price(Decimal(str(data["markPrice"])))
        return rate, self._binance_interval(sym), mark, "binance-futures"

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

    def _binance_daily_sum(self, sym: str):
        data = self._http.get_json(
            f"https://fapi.binance.com/fapi/v1/fundingRate"
            f"?symbol={sym}&limit=100"
        )
        today_ms = int(
            datetime.now(timezone.utc)
            .replace(hour=0, minute=0, second=0, microsecond=0)
            .timestamp() * 1000
        )
        y_ms = today_ms - 24 * 3600 * 1000
        total = Decimal("0")
        found = False
        for item in data:
            if y_ms <= int(item["fundingTime"]) < today_ms:
                total += Decimal(str(item["fundingRate"]))
                found = True
        return (
            normalize_funding(total) if found else None,
            self._binance_interval(sym),
            "binance-futures-daily",
        )

    def _bybit_current(self, sym: str):
        hist = self._http.get_json(
            f"https://api.bybit.com/v5/market/funding/history"
            f"?category=linear&symbol={sym}&limit=1"
        )
        item = hist["result"]["list"][0]
        rate = normalize_funding(Decimal(str(item["fundingRate"])))

        mark = None
        try:
            tick = self._http.get_json(
                f"https://api.bybit.com/v5/market/tickers"
                f"?category=linear&symbol={sym}"
            )
            mark_raw = tick["result"]["list"][0].get("markPrice")
            if mark_raw:
                mark = normalize_price(Decimal(str(mark_raw)))
        except Exception:
            pass

        return rate, self._bybit_interval(sym), mark, "bybit-futures"

    def _bybit_interval(self, sym: str) -> int:
        if sym in self._interval_cache:
            return self._interval_cache[sym]
        try:
            data = self._http.get_json(
                f"https://api.bybit.com/v5/market/instruments-info"
                f"?category=linear&symbol={sym}"
            )
            info = data["result"]["list"][0]
            minutes = int(info.get("fundingInterval", 480))
            h = max(1, minutes // 60)
            self._interval_cache[sym] = h
            return h
        except Exception:
            self._interval_cache[sym] = 8
            return 8

    def _bybit_daily_sum(self, sym: str):
        data = self._http.get_json(
            f"https://api.bybit.com/v5/market/funding/history"
            f"?category=linear&symbol={sym}&limit=200"
        )
        today_ms = int(
            datetime.now(timezone.utc)
            .replace(hour=0, minute=0, second=0, microsecond=0)
            .timestamp() * 1000
        )
        y_ms = today_ms - 24 * 3600 * 1000
        total = Decimal("0")
        found = False
        for item in data["result"]["list"]:
            if y_ms <= int(item["fundingRateTimestamp"]) < today_ms:
                total += Decimal(str(item["fundingRate"]))
                found = True
        return (
            normalize_funding(total) if found else None,
            self._bybit_interval(sym),
            "bybit-futures-daily",
        )