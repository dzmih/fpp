"""Generic HTML provider wrapping static parser and fallback browser engine."""

from typing import List, Any
from football_h2h.providers.base import BaseProvider
from football_h2h.models import RawMatchRecord
from football_h2h.parsers.html_parser import GenericHTMLParser


class GenericHTMLProvider(BaseProvider):
    """Parses static or pre-rendered HTML string into RawMatchRecords."""

    def __init__(self, html_content: str, source_url: str = ""):
        self.html_content = html_content
        self.source_url = source_url
        self.parser = GenericHTMLParser()

    def validate_input(self) -> None:
        if not self.html_content or not self.html_content.strip():
            raise ValueError("HTML content cannot be empty.")

    def fetch_raw_data(self) -> str:
        self.validate_input()
        return self.html_content

    def parse_matches(self, raw_data: str) -> List[RawMatchRecord]:
        return self.parser.parse_h2h_matches(raw_data, source_url=self.source_url)

    def get_source_name(self) -> str:
        return f"HTML Provider ({self.source_url or 'Inline HTML'})"
