"""Unit tests for normalization service and deduplication logic."""

import pytest
from football_h2h.models import RawMatchRecord, MatchResult
from football_h2h.services.normalization_service import NormalizationService


def test_normalization_and_deduplication():
    raw_list = [
        RawMatchRecord(
            raw_date="25/07/2026",
            home_team="  Arsenal FC ",
            away_team="Chelsea  FC ",
            raw_score="2-1",
            raw_competition="Premier League",
        ),
        # Duplicate record with slight formatting differences
        RawMatchRecord(
            raw_date="2026-07-25",
            home_team="Arsenal FC",
            away_team="Chelsea FC",
            raw_score="2 - 1",
            raw_competition=" Premier League ",
        ),
        # Invalid date record
        RawMatchRecord(
            raw_date="BadDateStr",
            home_team="Real Madrid",
            away_team="Barcelona",
            raw_score="3-2",
            raw_competition="La Liga",
        ),
    ]

    service = NormalizationService()
    records, diagnostics, dupes_count = service.normalize_records(raw_list)

    assert len(records) == 1
    assert dupes_count == 1
    assert len(diagnostics) == 1

    rec = records[0]
    assert rec.date == "2026-07-25"
    assert rec.home_team == "Arsenal FC"
    assert rec.away_team == "Chelsea FC"
    assert rec.match == "Arsenal FC vs Chelsea FC"
    assert rec.score == "2-1"
    assert rec.result == MatchResult.HOME_WIN
    assert rec.competition == "Premier League"
