"""Competition/League parser."""

import re
from typing import Optional


def parse_competition(raw_competition: Optional[str]) -> str:
    """
    Cleans raw competition string while preserving original source text.
    Returns 'Unknown' if raw_competition is empty or missing.
    """
    if not raw_competition or not raw_competition.strip():
        return "Unknown"

    cleaned = raw_competition.strip()

    # Normalize multiple whitespace characters
    cleaned = re.sub(r"\s+", " ", cleaned)

    return cleaned if cleaned else "Unknown"
