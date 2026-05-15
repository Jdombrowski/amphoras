from typing import Any, Literal

import requests

from .base import BaseExtractor

BASE_URL = "https://api.openbrewerydb.org/v1"
MAX_PER_PAGE = 200

BreweryType = Literal[
    "micro", "nano", "regional", "brewpub", "large",
    "planning", "bar", "contract", "proprietor", "taproom", "closed",
]


class BreweryApiExtractor(BaseExtractor):
    """Fetches breweries from the Open Brewery DB API.

    Handles pagination automatically. All filter parameters are optional;
    omitting them returns all breweries.

    Usage::

        extractor = BreweryApiExtractor(by_state="california", by_type="micro")
        records = extractor.run()
    """

    source = "open_brewery_db"

    def __init__(
        self,
        by_city: str | None = None,
        by_country: str | None = None,
        by_name: str | None = None,
        by_state: str | None = None,
        by_postal: str | None = None,
        by_type: BreweryType | None = None,
        per_page: int = MAX_PER_PAGE,
    ):
        self.filters: dict[str, Any] = {
            k: v
            for k, v in {
                "by_city": by_city,
                "by_country": by_country,
                "by_name": by_name,
                "by_state": by_state,
                "by_postal": by_postal,
                "by_type": by_type,
            }.items()
            if v is not None
        }
        self.per_page = min(per_page, MAX_PER_PAGE)

    def extract(self) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        page = 1

        while True:
            response = requests.get(
                f"{BASE_URL}/breweries",
                params={**self.filters, "per_page": self.per_page, "page": page},
                timeout=30,
            )
            response.raise_for_status()
            batch: list[dict[str, Any]] = response.json()

            if not batch:
                break

            results.extend(batch)

            if len(batch) < self.per_page:
                break

            page += 1

        return results
