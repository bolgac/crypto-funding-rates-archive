from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any


class HttpError(Exception):
    pass


class HttpClient:
    def __init__(
        self, timeout: int = 20, user_agent: str = "crypto-archive/1.0"
    ) -> None:
        self._timeout = timeout
        self._ua = user_agent

    def get_json(self, url: str) -> Any:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": self._ua,
                "Accept": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self._timeout) as resp:
                body = resp.read().decode("utf-8")
        except (
            urllib.error.HTTPError,
            urllib.error.URLError,
            TimeoutError,
        ) as exc:
            raise HttpError(f"GET {url} failed: {exc}") from exc
        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise HttpError(f"GET {url}: invalid JSON") from exc