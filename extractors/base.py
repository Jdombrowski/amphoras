from abc import ABC, abstractmethod
from typing import Any


class BaseExtractor(ABC):
    """Common interface for all data source extractors."""

    source: str  # human-readable label used in logs and metadata

    @abstractmethod
    def extract(self) -> list[dict[str, Any]]:
        """Fetch raw records from the source."""
        ...

    def validate(self, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Override to filter or reject records before returning."""
        return records

    def run(self) -> list[dict[str, Any]]:
        records = self.extract()
        return self.validate(records)
