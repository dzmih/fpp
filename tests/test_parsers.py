"""Unit tests for date, score, competition, and HTML parsers."""

from pathlib import Path
import pytest
from football_h2h.parsers.date_parser import parse_date_string
from football_h2h.parsers.score_parser import parse_score
from football_h2h.parsers.competition_parser import parse_competition
from football_h2h.parsers.html_parser import GenericHTMLParser
from football_h2h.models import MatchResult


def test_date_parser():
    assert parse_date_string("2026-07-25") == "2026-07-25"
    assert parse_date_string("25/07/2026") == "2026-07-25"
    assert parse_date_string("25.07.2026") == "2026-07-25"
    assert parse_date_string("Jul 25, 2026") == "2026-07-25"
    assert parse_date_string("2026.07.25") == "2026-07-25"
    assert parse_date_string("InvalidDate") is None


def test_score_parser():
    res1 = parse_score("2-1")
    assert res1.normalized_score == "2-1"
    assert res1.result == MatchResult.HOME_WIN

    res2 = parse_score("0 : 2")
    assert res2.normalized_score == "0-2"
    assert res2.result == MatchResult.AWAY_WIN

    res3 = parse_score("FT 1-1")
    assert res3.normalized_score == "1-1"
    assert res3.result == MatchResult.DRAW

    res4 = parse_score("postponed")
    assert res4.normalized_score == "Postponed"
    assert res4.result == MatchResult.UNKNOWN

    res5 = parse_score("2-1 AET")
    assert res5.normalized_score == "2-1 AET"
    assert res5.result == MatchResult.HOME_WIN


def test_competition_parser():
    assert parse_competition(" Premier League ") == "Premier League"
    assert parse_competition(" UEFA  Champions   League ") == "UEFA Champions League"
    assert parse_competition(None) == "Unknown"
    assert parse_competition("") == "Unknown"


def test_html_parser_with_fixture():
    fixture_path = Path(__file__).parent / "fixtures" / "sample_h2h.html"
    html_content = fixture_path.read_text(encoding="utf-8")

    parser = GenericHTMLParser()
    raw_records = parser.parse_h2h_matches(html_content, source_url="http://fixture.local")

    assert len(raw_records) == 4
    assert raw_records[0].home_team == "Arsenal FC"
    assert raw_records[0].away_team == "Chelsea FC"
    assert raw_records[0].raw_score == "2-1"
