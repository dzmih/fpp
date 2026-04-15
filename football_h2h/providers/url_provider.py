"""URL Provider for fetching H2H webpages with HTTPX and Playwright fallback."""

from typing import List, Any
import httpx
from football_h2h.providers.base import BaseProvider
from football_h2h.models import RawMatchRecord
from football_h2h.parsers.html_parser import GenericHTMLParser
from football_h2h.services.browser_service import BrowserService
from football_h2h.exceptions import ConfigurationError, URLProviderError, UnsupportedPageError
from football_h2h.utils.user_agent import get_default_headers
from football_h2h.utils.logging import logger
from football_h2h.config import settings


class URLProvider(BaseProvider):
    """Fetches H2H matches from a given URL using static HTTPX requests and Playwright fallback."""

    def __init__(self, url: str, force_browser: bool = False, interactive_login: bool = False):
        self.url = url
        self.force_browser = force_browser
        self.interactive_login = interactive_login
        self.html_parser = GenericHTMLParser()
        self.browser_service = BrowserService()

    def validate_input(self) -> None:
        if not self.url or not self.url.startswith(("http://", "https://")):
            raise ConfigurationError(f"Invalid URL provided: '{self.url}'. URL must start with http:// or https://")

    def fetch_raw_data(self) -> str:
        self.validate_input()

        if self.interactive_login:
            logger.info(f"Interactive login requested for URL: {self.url}")
            return self.browser_service.open_interactive_session(self.url)

        if self.force_browser:
            logger.info(f"Force browser flag active. Fetching URL with Playwright: {self.url}")
            return self.browser_service.fetch_rendered_html(self.url, headless=settings.headless_browser)

        # Step 1: Attempt static HTTP request with httpx
        logger.info(f"Attempting static HTTP fetch for URL: {self.url}")
        headers = get_default_headers()

        try:
            with httpx.Client(timeout=settings.default_timeout, follow_redirects=True) as client:
                response = client.get(self.url, headers=headers)
                response.raise_for_status()
                html_content = response.text

                # Check if static HTML contains structured table/cards
                try:
                    matches = self.html_parser.parse_h2h_matches(html_content, source_url=self.url)
                    if matches:
                        logger.info("Static HTML extraction succeeded.")
                        return html_content
                except UnsupportedPageError:
                    logger.info("Static HTML contained no identifiable H2H tables. Triggering Playwright fallback...")

        except Exception as exc:
            logger.warning(f"Static HTTP request failed ({exc}). Triggering Playwright browser fallback...")

        # Step 2: Fall back to Playwright browser rendering
        try:
            return self.browser_service.fetch_rendered_html(self.url, headless=settings.headless_browser)
        except Exception as exc:
            raise URLProviderError(f"Failed to fetch page data from {self.url} using static and browser modes: {exc}") from exc

    def parse_matches(self, raw_data: str) -> List[RawMatchRecord]:
        return self.html_parser.parse_h2h_matches(raw_data, source_url=self.url)

    def get_source_name(self) -> str:
        return f"URL Source ({self.url})"
