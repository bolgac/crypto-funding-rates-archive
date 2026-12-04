from __future__ import annotations

from typing import Optional

from .base import HttpClient


class SentimentFetcher:
    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def fetch(self) -> Optional[int]:
        try:
            data = self._http.get_json(
                "https://api.alternative.me/fng/?limit=1"
            )
            value = int(data["data"][0]["value"])
            return value if 0 <= value <= 100 else None
        except Exception:
            return None