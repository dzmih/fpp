"""Base exporter interface."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List
from football_h2h.models import MatchRecord


class BaseExporter(ABC):
    """Abstract base class for all file exporters."""

    @abstractmethod
    def export(self, records: List[MatchRecord], output_path: str | Path) -> Path:
        """Exports normalized records to the specified path and returns the resolved Path."""
        pass
