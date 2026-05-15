from typing import Any

import requests

from .base import BaseExtractor


class HttpExtractor(BaseExtractor):
    """Extractor for JSON REST APIs."""

    source = "http"

    def __init__(
        self,
        url: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        timeout: int = 30,
    ):
        self.url = url
        self.params = params or {}
        self.headers = headers or {}
        self.timeout = timeout

    def extract(self) -> list[dict[str, Any]]:
        response = requests.get(
            self.url, params=self.params, headers=self.headers, timeout=self.timeout
        )
        response.raise_for_status()
        data = response.json()
        return data if isinstance(data, list) else [data]
