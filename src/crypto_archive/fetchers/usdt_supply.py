from __future__ import annotations

from decimal import Decimal
from typing import Optional

from ..normalization import normalize_supply, normalize_supply_change
from .base import HttpClient


class UsdtSupplyFetcher:
    """USDT dolaşımdaki arz. Primary: DefiLlama. Fallback: CoinGecko."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def fetch(self) -> dict[str, Optional[Decimal]]:
        try:
            circ, change = self._defillama()
            return {
                "circulating": normalize_supply(circ),
                "change_24h": normalize_supply_change(change),
            }
        except Exception:
            pass
        try:
            circ = self._coingecko()
            return {
                "circulating": normalize_supply(circ),
                "change_24h": None,
            }
        except Exception:
            return {"circulating": None, "change_24h": None}

    def _defillama(self) -> tuple[Decimal, Optional[Decimal]]:
        data = self._http.get_json(
            "https://stablecoins.llama.fi/stablecoins?includePrices=false"
        )
        for coin in data.get("peggedAssets", []):
            if coin.get("symbol") == "USDT":
                current = Decimal(str(coin["circulating"]["peggedUSD"]))
                prev = coin.get("circulatingPrevDay", {}).get("peggedUSD")
                change: Optional[Decimal] = None
                if prev:
                    prev_d = Decimal(str(prev))
                    if prev_d > 0:
                        change = (
                            (current - prev_d) / prev_d * Decimal(100)
                        )
                return current, change
        raise RuntimeError("USDT not found in DefiLlama payload")

    def _coingecko(self) -> Decimal:
        data = self._http.get_json(
            "https://api.coingecko.com/api/v3/coins/tether"
            "?localization=false&tickers=false&market_data=true"
            "&community_data=false&developer_data=false"
        )
        return Decimal(str(data["market_data"]["circulating_supply"]))