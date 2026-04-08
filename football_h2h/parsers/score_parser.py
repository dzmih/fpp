"""Score parser and result calculation engine."""

import re
from typing import Optional, Tuple
from football_h2h.models import MatchResult


class ScoreParseResult:
    def __init__(
        self,
        normalized_score: str,
        result: MatchResult,
        home_goals: Optional[int] = None,
        away_goals: Optional[int] = None,
    ):
        self.normalized_score = normalized_score
        self.result = result
        self.home_goals = home_goals
        self.away_goals = away_goals


def parse_score(raw_score: str) -> ScoreParseResult:
    """
    Parses a raw score string, standardizes its representation,
    extracts home/away goals, and derives match result.
    """
    if not raw_score or not raw_score.strip():
        return ScoreParseResult(normalized_score="Unknown", result=MatchResult.UNKNOWN)

    cleaned = raw_score.strip()
    lowered = cleaned.lower()

    # Check for postponed/cancelled status
    if "postponed" in lowered or "pst" in lowered:
        return ScoreParseResult(normalized_score="Postponed", result=MatchResult.UNKNOWN)
    if "cancelled" in lowered or "canceled" in lowered or "canc" in lowered:
        return ScoreParseResult(normalized_score="Cancelled", result=MatchResult.UNKNOWN)

    # Clean out common prefix/suffixes e.g. "FT", "AET", "PEN", etc.
    # Look for digits separated by -, :, or –
    pattern = r"(\d+)\s*[:\-\u2013]\s*(\d+)"
    match = re.search(pattern, cleaned)

    if match:
        home_g = int(match.group(1))
        away_g = int(match.group(2))
        normalized = f"{home_g}-{away_g}"

        # Additional match modifiers check e.g. AET, PEN
        if "aet" in lowered or "after extra time" in lowered:
            normalized += " AET"
        elif "pen" in lowered or "penalties" in lowered:
            normalized += " PEN"

        # Determine result strictly based on home vs away goals
        if home_g > away_g:
            res = MatchResult.HOME_WIN
        elif away_g > home_g:
            res = MatchResult.AWAY_WIN
        else:
            res = MatchResult.DRAW

        return ScoreParseResult(
            normalized_score=normalized,
            result=res,
            home_goals=home_g,
            away_goals=away_g,
        )

    return ScoreParseResult(normalized_score=cleaned, result=MatchResult.UNKNOWN)
