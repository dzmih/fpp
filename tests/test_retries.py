import httpx
import pytest

from football_h2h.utils.retries import retry_with_backoff


def test_retry_with_backoff_retries_rate_limit(monkeypatch):
    attempts = 0
    monkeypatch.setattr("football_h2h.utils.retries.time.sleep", lambda _delay: None)

    def request():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            req = httpx.Request("GET", "https://example.test")
            response = httpx.Response(429, headers={"Retry-After": "0"}, request=req)
            raise httpx.HTTPStatusError("rate limited", request=req, response=response)
        return "ok"

    assert retry_with_backoff(request, max_retries=2) == "ok"
    assert attempts == 3


def test_retry_with_backoff_does_not_retry_client_error(monkeypatch):
    attempts = 0
    monkeypatch.setattr("football_h2h.utils.retries.time.sleep", lambda _delay: None)

    def request():
        nonlocal attempts
        attempts += 1
        req = httpx.Request("GET", "https://example.test")
        response = httpx.Response(401, request=req)
        raise httpx.HTTPStatusError("unauthorized", request=req, response=response)

    with pytest.raises(httpx.HTTPStatusError):
        retry_with_backoff(request)
    assert attempts == 1
