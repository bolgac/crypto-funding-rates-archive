from __future__ import annotations

from decimal import Decimal
from typing import Optional

from ..normalization import normalize_btc_dominance
from .base import HttpClient


class BtcDominanceFetcher:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def fetch(self) -> Optional[Decimal]:
        try:
            data = self._http.get_json("https://api.coingecko.com/api/v3/global")
            raw = data["data"]["market_cap_percentage"]["btc"]
            return normalize_btc_dominance(Decimal(str(raw)))
        except Exception:
            return None