"""Unit tests for Mock API and JSON fixture providers."""

from pathlib import Path
import json
import pytest
import football_h2h.providers.api_provider as api_provider_module
from football_h2h.providers.api_provider import MockApiProvider, FootballDataOrgProvider
from football_h2h.providers.generic_html_provider import GenericHTMLProvider
from football_h2h.services.h2h_service import H2HService


def test_mock_api_provider(tmp_path: Path):
    provider = MockApiProvider(home_team="Arsenal", away_team="Chelsea", limit=5)
    out_file = tmp_path / "mock_export.xlsx"

    service = H2HService()
    records, summary = service.process_and_export(provider, output_path=out_file)

    assert len(records) > 0
    assert summary.rows_found == 5
    assert summary.rows_exported > 0
    assert out_file.exists()


def test_api_fixture_parsing():
    fixture_path = Path(__file__).parent / "fixtures" / "sample_api_h2h.json"
    raw_data = json.loads(fixture_path.read_text(encoding="utf-8"))

    provider = FootballDataOrgProvider(api_key="dummy_key", match_id=100)
    raw_records = provider.parse_matches(raw_data)

    assert len(raw_records) == 3
    assert raw_records[0].home_team == "Arsenal FC"
    assert raw_records[0].away_team == "Chelsea FC"
    assert raw_records[0].raw_score == "5-0"


def test_team_ids_resolve_to_latest_h2h_match(monkeypatch):
    responses = iter([
        {"matches": [
            {"id": 10, "utcDate": "2024-01-01T00:00:00Z", "homeTeam": {"id": 1}, "awayTeam": {"id": 2}},
            {"id": 20, "utcDate": "2025-01-01T00:00:00Z", "homeTeam": {"id": 2}, "awayTeam": {"id": 1}},
        ]},
        {"matches": []},
    ])
    requested_urls = []

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return next(responses)

    class FakeClient:
        def __init__(self, **_kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def get(self, url, **_kwargs):
            requested_urls.append(url)
            return FakeResponse()

    monkeypatch.setattr(api_provider_module.httpx, "Client", FakeClient)
    provider = FootballDataOrgProvider(api_key="token", home_team_id=1, away_team_id=2, limit=3)

    assert provider.fetch_raw_data() == {"matches": []}
    assert requested_urls == [
        "https://api.football-data.org/v4/teams/1/matches?status=FINISHED&limit=500",
        "https://api.football-data.org/v4/matches/20/head2head?limit=3",
    ]
