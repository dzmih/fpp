"""Browser automation service using Playwright for JS-rendered pages and interactive logins."""

from typing import Optional
from football_h2h.config import settings
from football_h2h.exceptions import BrowserServiceError
from football_h2h.utils.logging import logger

try:
    from playwright.sync_api import sync_playwright, Playwright, Browser, Page
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class BrowserService:
    """Manages Playwright browser instances for JavaScript rendering and manual login handling."""

    def fetch_rendered_html(self, url: str, headless: bool = True, wait_selector: Optional[str] = None) -> str:
        """Navigates to URL, waits for network idle or selector, and returns page content."""
        if not PLAYWRIGHT_AVAILABLE:
            raise BrowserServiceError(
                "Playwright is not installed or available. Run 'pip install playwright && playwright install chromium'."
            )

        logger.info(f"Launching Playwright (headless={headless}) to render JS for URL: {url}")
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=headless)
                context = browser.new_context(
                    user_agent=settings.default_user_agent,
                    viewport={"width": 1280, "height": 800},
                )
                page = context.new_page()
                page.goto(url, timeout=settings.browser_timeout, wait_until="domcontentloaded")

                if wait_selector:
                    try:
                        page.wait_for_selector(wait_selector, timeout=10000)
                    except Exception:
                        logger.warning(f"Timeout waiting for selector '{wait_selector}', returning current page HTML.")
                else:
                    page.wait_for_timeout(2000)

                html_content = page.content()
                browser.close()
                return html_content
        except Exception as exc:
            logger.error(f"Playwright browser rendering failed for {url}: {exc}")
            raise BrowserServiceError(f"Browser rendering failed: {exc}") from exc

    def open_interactive_session(self, url: str) -> str:
        """Opens a visible browser for manual user login / CAPTCHA completion, then extracts rendered HTML."""
        if not PLAYWRIGHT_AVAILABLE:
            raise BrowserServiceError("Playwright is not installed.")

        logger.info(f"Opening interactive visible browser session for URL: {url}")
        print("\n" + "=" * 60)
        print("INTERACTIVE BROWSER SESSION STARTED")
        print("Please complete any required manual login, CAPTCHA, or navigation.")
        print("Press ENTER in this terminal when the H2H table is fully loaded...")
        print("=" * 60 + "\n")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(user_agent=settings.default_user_agent)
            page = context.new_page()
            page.goto(url)

            # Wait for user input in terminal
            input(">>> Press ENTER when ready to extract H2H match data: ")

            html_content = page.content()
            browser.close()
            return html_content
