from __future__ import annotations

from decimal import Decimal
from typing import Optional

from ..normalization import normalize_price, normalize_volume
from .base import HttpClient

_BINANCE: dict[str, str] = {
    "BTC": "BTCUSDT",
    "ETH": "ETHUSDT",
    "SOL": "SOLUSDT",
    "XRP": "XRPUSDT",
    "BNB": "BNBUSDT",
    "DOGE": "DOGEUSDT",
    "SUI": "SUIUSDT",
    "AVAX": "AVAXUSDT",
    "LINK": "LINKUSDT",
    "USDC": "USDCUSDT"
}
_COINBASE: dict[str, str] = {
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
    "SOL": "SOL-USD",
    "XRP": "XRP-USD",
    "DOGE": "DOGE-USD",
    "SUI": "SUI-USD",
    "AVAX": "AVAX-USD",
    "LINK": "LINK-USD",
    "USDC": "USDC-USD"
}

class SpotFetcher:
    """Spot fiyat & 24s USD hacim.

    Primary: Binance. Fallback: Coinbase Exchange.
    USDT için peg kabul edilir (1.0).
    """

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def fetch(
        self, asset: str
    ) -> tuple[Optional[Decimal], Optional[Decimal], str]:
        if asset == "USDT":
            return Decimal("1.00000000"), None, "usdt-peg"

        try:
            p, v = self._binance(asset)
            return p, v, "binance-spot"
        except Exception:
            pass

        try:
            p, v = self._coinbase(asset)
            return p, v, "coinbase-spot"
        except Exception:
            return None, None, "spot-failed"

    def _binance(self, asset: str):
        data = self._http.get_json(
            f"https://api.binance.com/api/v3/ticker/24hr?symbol={_BINANCE[asset]}"
        )
        return (
            normalize_price(data["lastPrice"]),
            normalize_volume(data["quoteVolume"]),
        )

    def _coinbase(self, asset: str):
        sym = _COINBASE[asset]
        tick = self._http.get_json(
            f"https://api.exchange.coinbase.com/products/{sym}/ticker"
        )
        price = normalize_price(tick["price"])
        stats = self._http.get_json(
            f"https://api.exchange.coinbase.com/products/{sym}/stats"
        )
        base_vol = Decimal(str(stats.get("volume", "0")))
        volume = normalize_volume(base_vol * price) if price else None
        return price, volume