"""BaseProvider interface definition for H2H data sources."""

from abc import ABC, abstractmethod
from typing import List, Any
from football_h2h.models import RawMatchRecord


class BaseProvider(ABC):
    """Abstract base class for all H2H data providers."""

    @abstractmethod
    def validate_input(self) -> None:
        """Validates provider-specific inputs, credentials, or parameters."""
        pass

    @abstractmethod
    def fetch_raw_data(self) -> Any:
        """Fetches raw data (JSON object, HTML string, API response) from source."""
        pass

    @abstractmethod
    def parse_matches(self, raw_data: Any) -> List[RawMatchRecord]:
        """Parses raw source data into a list of RawMatchRecords."""
        pass

    @abstractmethod
    def get_source_name(self) -> str:
        """Returns descriptive name of the provider."""
        pass
