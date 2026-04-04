"""Custom exceptions for Football H2H Data Extractor."""


class FootballH2HError(Exception):
    """Base exception for all football_h2h errors."""
    pass


class ConfigurationError(FootballH2HError):
    """Raised when application configuration or credentials are invalid."""
    pass


class ProviderError(FootballH2HError):
    """Base exception for data provider errors."""
    pass


class APIProviderError(ProviderError):
    """Raised when an API request fails or returns invalid data."""
    def __init__(self, message: str, status_code: int | None = None, response_body: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class RateLimitError(APIProviderError):
    """Raised when an API provider rate limit is encountered."""
    pass


class URLProviderError(ProviderError):
    """Raised when URL fetching or web scraping fails."""
    pass


class UnsupportedPageError(URLProviderError):
    """Raised when a webpage structure is unsupported or data cannot be located."""
    pass


class BrowserServiceError(URLProviderError):
    """Raised when Playwright browser interactions fail."""
    pass


class NormalizationError(FootballH2HError):
    """Raised when match data normalization fails catastrophically."""
    pass


class ExportError(FootballH2HError):
    """Raised when exporting to CSV or Excel fails."""
    pass
