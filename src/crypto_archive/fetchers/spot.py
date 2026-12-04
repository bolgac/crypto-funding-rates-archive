from __future__ import annotations

from decimal import Decimal
from typing import Optional

from ..assets import BY_SYMBOL
from ..normalization import normalize_price, normalize_volume
from .base import HttpClient

_CG_IDS = {"USDT": "tether", "USDC": "usd-coin"}


class SpotFetcher:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def fetch_for(
        self, exchange: str, asset: str
    ) -> tuple[Optional[Decimal], Optional[Decimal], str]:
        cfg = BY_SYMBOL.get(asset)
        if cfg is None:
            return None, None, ""

        if cfg.is_stablecoin:
            return self._stablecoin_spot(asset)

        if exchange == "binance" and cfg.binance_spot:
            try:
                data = self._http.get_json(
                    f"https://api.binance.com/api/v3/ticker/24hr"
                    f"?symbol={cfg.binance_spot}"
                )
                return (
                    normalize_price(data["lastPrice"]),
                    normalize_volume(data["quoteVolume"]),
                    "binance-spot",
                )
            except Exception:
                pass

        if exchange == "bybit" and cfg.bybit_linear:
            try:
                data = self._http.get_json(
                    f"https://api.bybit.com/v5/market/tickers"
                    f"?category=linear&symbol={cfg.bybit_linear}"
                )
                item = data["result"]["list"][0]
                return (
                    normalize_price(item["lastPrice"]),
                    normalize_volume(item.get("turnover24h")),
                    "bybit-spot",
                )
            except Exception:
                pass

        if cfg.coinbase_spot:
            try:
                tick = self._http.get_json(
                    f"https://api.exchange.coinbase.com/products/"
                    f"{cfg.coinbase_spot}/ticker"
                )
                price = normalize_price(tick["price"])
                stats = self._http.get_json(
                    f"https://api.exchange.coinbase.com/products/"
                    f"{cfg.coinbase_spot}/stats"
                )
                base_vol = Decimal(str(stats.get("volume", "0")))
                vol = normalize_volume(base_vol * price) if price else None
                return price, vol, "coinbase-spot"
            except Exception:
                pass

        return None, None, ""

    def fetch_daily_for(
        self, exchange: str, asset: str
    ) -> tuple[Optional[Decimal], Optional[Decimal], str]:
        cfg = BY_SYMBOL.get(asset)
        if cfg is None:
            return None, None, ""

        if cfg.is_stablecoin:
            return self._stablecoin_spot_daily(asset)

        if exchange == "binance" and cfg.binance_futures:
            try:
                klines = self._http.get_json(
                    f"https://fapi.binance.com/fapi/v1/klines"
                    f"?symbol={cfg.binance_futures}&interval=1d&limit=2"
                )
                if len(klines) >= 2:
                    return (
                        normalize_price(Decimal(str(klines[-2][4]))),
                        normalize_volume(Decimal(str(klines[-2][7]))),
                        "binance-daily-close",
                    )
            except Exception:
                pass

        if exchange == "bybit" and cfg.bybit_linear:
            try:
                data = self._http.get_json(
                    f"https://api.bybit.com/v5/market/kline"
                    f"?category=linear&symbol={cfg.bybit_linear}"
                    f"&interval=D&limit=2"
                )
                items = data["result"]["list"]
                if len(items) >= 2:
                    y = items[1]
                    return (
                        normalize_price(Decimal(str(y[4]))),
                        normalize_volume(Decimal(str(y[6]))),
                        "bybit-daily-close",
                    )
            except Exception:
                pass

        if cfg.coinbase_spot:
            try:
                candles = self._http.get_json(
                    f"https://api.exchange.coinbase.com/products/"
                    f"{cfg.coinbase_spot}/candles?granularity=86400"
                )
                if len(candles) >= 2:
                    y = candles[1]
                    close = normalize_price(Decimal(str(y[4])))
                    base_vol = Decimal(str(y[5]))
                    vol = normalize_volume(base_vol * close) if close else None
                    return close, vol, "coinbase-daily"
            except Exception:
                pass

        return None, None, ""

    def _stablecoin_spot(self, asset: str):
        cfg = BY_SYMBOL[asset]
        if cfg.coinbase_spot:
            try:
                tick = self._http.get_json(
                    f"https://api.exchange.coinbase.com/products/"
                    f"{cfg.coinbase_spot}/ticker"
                )
                stats = self._http.get_json(
                    f"https://api.exchange.coinbase.com/products/"
                    f"{cfg.coinbase_spot}/stats"
                )
                price = normalize_price(tick["price"])
                base_vol = Decimal(str(stats.get("volume", "0")))
                vol = normalize_volume(base_vol * price) if price else None
                return price, vol, "coinbase-spot"
            except Exception:
                pass

        cg_id = _CG_IDS.get(asset)
        if cg_id:
            try:
                data = self._http.get_json(
                    f"https://api.coingecko.com/api/v3/simple/price"
                    f"?ids={cg_id}&vs_currencies=usd&include_24hr_vol=true"
                )
                price = normalize_price(Decimal(str(data[cg_id]["usd"])))
                vol = normalize_volume(Decimal(str(data[cg_id]["usd_24h_vol"])))
                return price, vol, "coingecko-simple"
            except Exception:
                pass

        return Decimal("1.00000000"), None, "stablecoin-peg"

    def _stablecoin_spot_daily(self, asset: str):
        cfg = BY_SYMBOL[asset]
        if cfg.coinbase_spot:
            try:
                candles = self._http.get_json(
                    f"https://api.exchange.coinbase.com/products/"
                    f"{cfg.coinbase_spot}/candles?granularity=86400"
                )
                if len(candles) >= 2:
                    y = candles[1]
                    close = normalize_price(Decimal(str(y[4])))
                    base_vol = Decimal(str(y[5]))
                    vol = normalize_volume(base_vol * close) if close else None
                    return close, vol, "coinbase-daily"
            except Exception:
                pass
        return self._stablecoin_spot(asset)