from __future__ import annotations

from ..normalization import sentiment_label_from_value
from .base import HttpClient


class SentimentFetcher:
    """Crypto Fear & Greed index. Primary: alternative.me."""

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    def fetch(self) -> dict:
        try:
            data = self._http.get_json(
                "https://api.alternative.me/fng/?limit=1"
            )
            item = data["data"][0]
            value = int(item["value"])
            label = item.get("value_classification")
            if label not in {
                "Extreme Fear",
                "Fear",
                "Neutral",
                "Greed",
                "Extreme Greed",
            }:
                label = sentiment_label_from_value(value)
            return {"value": value, "label": label}
        except Exception:
            return {"value": None, "label": None}