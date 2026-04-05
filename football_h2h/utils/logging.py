"""Structured logging configuration with API key redaction."""

import logging
import re
import sys
from typing import Optional


class RedactingFormatter(logging.Formatter):
    """Formatter that redacts sensitive API keys and tokens from log messages."""

    API_KEY_PATTERNS = [
        re.compile(r"(?i)(api[_-]?key|token|auth|bearer)\s*[:=]\s*['\"]?([a-zA-Z0-9_\-]+)['\"]?"),
        re.compile(r"X-Auth-Token:\s*([a-zA-Z0-9_\-]+)"),
    ]

    def format(self, record: logging.LogRecord) -> str:
        formatted = super().format(record)
        for pattern in self.API_KEY_PATTERNS:
            formatted = pattern.sub(r"\1=***REDACTED***", formatted)
        return formatted


def get_logger(name: str = "football_h2h", level: int = logging.INFO) -> logging.Logger:
    """Configures and returns a structured logger."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(level)
    handler = logging.StreamHandler(sys.stdout)
    formatter = RedactingFormatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


logger = get_logger()
