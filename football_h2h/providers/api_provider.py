"""API providers for fetching H2H match history via REST APIs."""

from typing import List, Optional, Any
import httpx

from football_h2h.providers.base import BaseProvider
from football_h2h.models import RawMatchRecord
from football_h2h.exceptions import ConfigurationError, APIProviderError, RateLimitError
from football_h2h.utils.retries import retry_with_backoff
from football_h2h.utils.logging import logger
from football_h2h.config import settings


class MockApiProvider(BaseProvider):
    """Mock API provider returning sample H2H data for local testing."""

    def __init__(self, home_team: str = "Arsenal", away_team: str = "Chelsea", limit: int = 10):
        self.home_team = home_team
        self.away_team = away_team
        self.limit = limit

    def validate_input(self) -> None:
        if not self.home_team or not self.away_team:
            raise ConfigurationError("Both home_team and away_team must be specified for Mock API.")

    def fetch_raw_data(self) -> List[dict[str, Any]]:
        self.validate_input()
        sample_matches = [
            {
                "utcDate": "2026-04-23T19:00:00Z",
                "homeTeam": {"name": self.home_team},
                "awayTeam": {"name": self.away_team},
                "score": {"fullTime": {"home": 5, "away": 0}},
                "competition": {"name": "Premier League"},
            },
            {
                "utcDate": "2025-10-21T16:30:00Z",
                "homeTeam": {"name": self.away_team},
                "awayTeam": {"name": self.home_team},
                "score": {"fullTime": {"home": 2, "away": 2}},
                "competition": {"name": "Premier League"},
            },
            {
                "utcDate": "2025-05-02T19:00:00Z",
                "homeTeam": {"name": self.home_team},
                "awayTeam": {"name": self.away_team},
                "score": {"fullTime": {"home": 3, "away": 1}},
                "competition": {"name": "Premier League"},
            },
            {
                "utcDate": "2024-11-10T16:30:00Z",
                "homeTeam": {"name": self.away_team},
                "awayTeam": {"name": self.home_team},
                "score": {"fullTime": {"home": 1, "away": 1}},
                "competition": {"name": "Premier League"},
            },
            {
                "utcDate": "2024-04-23T19:00:00Z",
                "homeTeam": {"name": self.home_team},
                "awayTeam": {"name": self.away_team},
                "score": {"fullTime": {"home": 5, "away": 0}},
                "competition": {"name": "Premier League"},
            },
            {
                "utcDate": "2023-10-21T16:30:00Z",
                "homeTeam": {"name": self.away_team},
                "awayTeam": {"name": self.home_team},
                "score": {"fullTime": {"home": 2, "away": 2}},
                "competition": {"name": "Premier League"},
            },
            {
                "utcDate": "2023-05-02T19:00:00Z",
                "homeTeam": {"name": self.home_team},
                "awayTeam": {"name": self.away_team},
                "score": {"fullTime": {"home": 3, "away": 1}},
                "competition": {"name": "FA Cup"},
            },
            {
                "utcDate": "2022-11-06T12:00:00Z",
                "homeTeam": {"name": self.away_team},
                "awayTeam": {"name": self.home_team},
                "score": {"fullTime": {"home": 0, "away": 1}},
                "competition": {"name": "Premier League"},
            },
        ]
        return sample_matches[: self.limit]

    def parse_matches(self, raw_data: List[dict[str, Any]]) -> List[RawMatchRecord]:
        records: List[RawMatchRecord] = []
        for item in raw_data:
            home = item.get("homeTeam", {}).get("name", "Unknown Home")
            away = item.get("awayTeam", {}).get("name", "Unknown Away")
            ft = item.get("score", {}).get("fullTime", {})
            h_score = ft.get("home")
            a_score = ft.get("away")
            raw_score = f"{h_score}-{a_score}" if h_score is not None and a_score is not None else "N/A"
            comp = item.get("competition", {}).get("name", "Unknown")

            records.append(
                RawMatchRecord(
                    raw_date=item.get("utcDate", ""),
                    home_team=home,
                    away_team=away,
                    raw_score=raw_score,
                    raw_competition=comp,
                    source_info="Mock API Provider",
                )
            )
        return records

    def get_source_name(self) -> str:
        return "Mock API Provider"


class FootballDataOrgProvider(BaseProvider):
    """Football-Data.org API provider."""

    BASE_URL = "https://api.football-data.org/v4"

    def __init__(
        self,
        api_key: Optional[str] = None,
        match_id: Optional[int] = None,
        home_team_id: Optional[int] = None,
        away_team_id: Optional[int] = None,
        limit: int = 20,
    ):
        self.api_key = api_key or settings.football_data_api_key
        self.match_id = match_id
        self.home_team_id = home_team_id
        self.away_team_id = away_team_id
        self.limit = limit

    def validate_input(self) -> None:
        if not self.api_key:
            raise ConfigurationError(
                "API Key is required for Football-Data.org. Set FOOTBALL_DATA_API_KEY environment variable or pass --api-key."
            )
        if not self.match_id and not (self.home_team_id and self.away_team_id):
            raise ConfigurationError("Either match_id or both home_team_id and away_team_id must be specified.")
        if self.match_id is not None and self.match_id <= 0:
            raise ConfigurationError("match_id must be a positive integer.")
        if any(team_id is not None and team_id <= 0 for team_id in (self.home_team_id, self.away_team_id)):
            raise ConfigurationError("Team IDs must be positive integers.")
        if not 1 <= self.limit <= 500:
            raise ConfigurationError("limit must be between 1 and 500.")

    def fetch_raw_data(self) -> dict[str, Any]:
        self.validate_input()
        headers = {"X-Auth-Token": self.api_key}

        def _do_request(url: str) -> dict[str, Any]:
            with httpx.Client(timeout=settings.default_timeout) as client:
                resp = client.get(url, headers=headers)
                resp.raise_for_status()
                return resp.json()

        try:
            logger.info(f"Fetching H2H data from Football-Data.org (limit={self.limit})...")
            if self.match_id:
                return retry_with_backoff(
                    lambda: _do_request(f"{self.BASE_URL}/matches/{self.match_id}/head2head?limit={self.limit}"),
                    max_retries=settings.max_retries,
                    backoff_factor=settings.retry_backoff_factor,
                )

            team_matches = retry_with_backoff(
                lambda: _do_request(f"{self.BASE_URL}/teams/{self.home_team_id}/matches?status=FINISHED&limit=500"),
                max_retries=settings.max_retries,
                backoff_factor=settings.retry_backoff_factor,
            )
            meetings = [
                match for match in team_matches.get("matches", [])
                if self.away_team_id in {match.get("homeTeam", {}).get("id"), match.get("awayTeam", {}).get("id")}
            ]
            if not meetings:
                raise APIProviderError("No completed match found between the supplied team IDs.")
            match_id = max(meetings, key=lambda match: match.get("utcDate", "")).get("id")
            if not match_id:
                raise APIProviderError("Football-Data.org returned a match without an ID.")
            return retry_with_backoff(
                lambda: _do_request(f"{self.BASE_URL}/matches/{match_id}/head2head?limit={self.limit}"),
                max_retries=settings.max_retries,
                backoff_factor=settings.retry_backoff_factor,
            )
        except RateLimitError:
            raise
        except APIProviderError:
            raise
        except httpx.HTTPStatusError as exc:
            raise APIProviderError(
                f"Football-Data.org API HTTP error: {exc.response.status_code}",
                status_code=exc.response.status_code,
                response_body=exc.response.text,
            ) from exc
        except Exception as exc:
            raise APIProviderError(f"Failed to fetch data from Football-Data.org: {exc}") from exc

    def parse_matches(self, raw_data: dict[str, Any]) -> List[RawMatchRecord]:
        matches = raw_data.get("matches", [])
        if not matches and "h2h" in raw_data:
            matches = raw_data.get("h2h", {}).get("matches", [])

        records: List[RawMatchRecord] = []
        for item in matches:
            home = item.get("homeTeam", {}).get("name", "Unknown Home")
            away = item.get("awayTeam", {}).get("name", "Unknown Away")
            ft = item.get("score", {}).get("fullTime", {})
            h_score = ft.get("home")
            a_score = ft.get("away")
            raw_score = f"{h_score}-{a_score}" if h_score is not None and a_score is not None else "N/A"
            comp = item.get("competition", {}).get("name", "Unknown")

            records.append(
                RawMatchRecord(
                    raw_date=item.get("utcDate", ""),
                    home_team=home,
                    away_team=away,
                    raw_score=raw_score,
                    raw_competition=comp,
                    source_info="Football-Data.org API",
                )
            )
        return records

    def get_source_name(self) -> str:
        return "Football-Data.org API"
