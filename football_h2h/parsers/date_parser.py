"""Robust date parser handling ISO dates, custom formats, and relative expressions."""

from datetime import datetime, timedelta, date
import re
from typing import Optional
from dateutil import parser as dateutil_parser


def parse_date_string(date_str: str) -> Optional[str]:
    """
    Parses a raw date string into standardized ISO 8601 'YYYY-MM-DD' format.
    Returns None if parsing fails.
    """
    if not date_str or not date_str.strip():
        return None

    cleaned = date_str.strip()
    lowered = cleaned.lower()

    # Handle relative date keywords
    today = date.today()
    if lowered == "today":
        return today.isoformat()
    if lowered == "yesterday":
        return (today - timedelta(days=1)).isoformat()
    if lowered == "tomorrow":
        return (today + timedelta(days=1)).isoformat()

    # Regex for standard ISO format (YYYY-MM-DD)
    iso_match = re.search(r"\b(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})\b", cleaned)
    if iso_match:
        year, month, day = iso_match.groups()
        try:
            parsed_dt = datetime(int(year), int(month), int(day))
            return parsed_dt.strftime("%Y-%m-%d")
        except ValueError:
            pass

    # Regex for DD/MM/YYYY or DD.MM.YYYY or DD-MM-YYYY
    eu_match = re.search(r"\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b", cleaned)
    if eu_match:
        day, month, year = eu_match.groups()
        try:
            parsed_dt = datetime(int(year), int(month), int(day))
            return parsed_dt.strftime("%Y-%m-%d")
        except ValueError:
            pass

    # Fallback to dateutil parser
    try:
        parsed_dt = dateutil_parser.parse(cleaned, dayfirst=True, fuzzy=True)
        return parsed_dt.strftime("%Y-%m-%d")
    except (ValueError, TypeError, OverflowError):
        pass

    return None
