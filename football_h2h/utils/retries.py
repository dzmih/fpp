"""Retry utilities with exponential backoff and rate limit handling."""

import asyncio
import time
from typing import Callable, TypeVar, Any
import httpx
from football_h2h.exceptions import RateLimitError, APIProviderError
from football_h2h.utils.logging import logger

T = TypeVar("T")


def retry_with_backoff(
    func: Callable[..., T],
    max_retries: int = 3,
    backoff_factor: float = 2.0,
    exceptions: tuple[type[BaseException], ...] = (httpx.RequestError, httpx.HTTPStatusError),
) -> T:
    """Synchronous retry execution with exponential backoff."""
    attempt = 0
    while True:
        try:
            return func()
        except exceptions as exc:
            attempt += 1
            if isinstance(exc, httpx.HTTPStatusError):
                if 400 <= exc.response.status_code < 500 and exc.response.status_code != 429:
                    raise
                if exc.response.status_code == 429:
                    retry_after = exc.response.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after and retry_after.isdigit() else backoff_factor ** attempt
                    logger.warning(f"Rate limit 429 encountered. Waiting {delay:.2f}s before retry {attempt}/{max_retries}.")
                    if attempt > max_retries:
                        raise RateLimitError("Rate limit exceeded maximum retries", status_code=429) from exc
                    time.sleep(delay)
                    continue
                elif exc.response.status_code >= 500:
                    delay = backoff_factor ** attempt
                    logger.warning(f"HTTP Server Error {exc.response.status_code}. Retrying in {delay:.2f}s ({attempt}/{max_retries}).")
                    if attempt > max_retries:
                        raise APIProviderError(f"HTTP {exc.response.status_code} after retries", status_code=exc.response.status_code) from exc
                    time.sleep(delay)
                    continue
            
            if attempt > max_retries:
                raise exc
            
            delay = backoff_factor ** attempt
            logger.warning(f"Request failed: {exc}. Retrying in {delay:.2f}s ({attempt}/{max_retries}).")
            time.sleep(delay)


async def async_retry_with_backoff(
    func: Callable[..., Any],
    max_retries: int = 3,
    backoff_factor: float = 2.0,
    exceptions: tuple[type[BaseException], ...] = (httpx.RequestError, httpx.HTTPStatusError),
) -> Any:
    """Asynchronous retry execution with exponential backoff."""
    attempt = 0
    while True:
        try:
            return await func()
        except exceptions as exc:
            attempt += 1
            if isinstance(exc, httpx.HTTPStatusError):
                if 400 <= exc.response.status_code < 500 and exc.response.status_code != 429:
                    raise
                if exc.response.status_code == 429:
                    retry_after = exc.response.headers.get("Retry-After")
                    delay = float(retry_after) if retry_after and retry_after.isdigit() else backoff_factor ** attempt
                    logger.warning(f"Rate limit 429 encountered. Waiting {delay:.2f}s before retry {attempt}/{max_retries}.")
                    if attempt > max_retries:
                        raise RateLimitError("Rate limit exceeded maximum retries", status_code=429) from exc
                    await asyncio.sleep(delay)
                    continue
                elif exc.response.status_code >= 500:
                    delay = backoff_factor ** attempt
                    logger.warning(f"HTTP Server Error {exc.response.status_code}. Retrying in {delay:.2f}s ({attempt}/{max_retries}).")
                    if attempt > max_retries:
                        raise APIProviderError(f"HTTP {exc.response.status_code} after retries", status_code=exc.response.status_code) from exc
                    await asyncio.sleep(delay)
                    continue
            
            if attempt > max_retries:
                raise exc
            
            delay = backoff_factor ** attempt
            logger.warning(f"Request failed: {exc}. Retrying in {delay:.2f}s ({attempt}/{max_retries}).")
            await asyncio.sleep(delay)
