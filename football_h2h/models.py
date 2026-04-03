"""Data models and Pydantic schemas for H2H data processing."""

from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field, field_validator


class MatchResult(str, Enum):
    HOME_WIN = "Home Win"
    AWAY_WIN = "Away Win"
    DRAW = "Draw"
    UNKNOWN = "Unknown"


class RawMatchRecord(BaseModel):
    """Raw extracted match data prior to normalization."""
    raw_date: str = Field(..., description="Raw unparsed date string from source")
    home_team: str = Field(..., description="Raw home team name")
    away_team: str = Field(..., description="Raw away team name")
    raw_score: str = Field(..., description="Raw unparsed score string")
    raw_competition: Optional[str] = Field(default=None, description="Raw competition or league name")
    source_info: Optional[str] = Field(default=None, description="Provider or URL source metadata")


class MatchRecord(BaseModel):
    """Normalized match record matching required target output format."""
    date: str = Field(..., description="Normalized date string in YYYY-MM-DD format")
    home_team: str = Field(..., description="Normalized home team name")
    away_team: str = Field(..., description="Normalized away team name")
    match: str = Field(..., description="Formatted match name: 'Home Team vs Away Team'")
    score: str = Field(..., description="Normalized score string: e.g. '2-1'")
    result: MatchResult = Field(..., description="Derived match result")
    competition: str = Field(default="Unknown", description="Normalized competition name")

    @field_validator("match", mode="before")
    @classmethod
    def set_match_field(cls, v: Any, info: Any) -> str:
        if isinstance(v, str) and v.strip():
            return v
        data = info.data
        home = data.get("home_team", "").strip()
        away = data.get("away_team", "").strip()
        return f"{home} vs {away}"

    def to_export_dict(self) -> dict[str, str]:
        """Returns key-value mapping with exact spreadsheet column names."""
        return {
            "Date": self.date,
            "Match": self.match,
            "Score": self.score,
            "Result": self.result.value if isinstance(self.result, MatchResult) else str(self.result),
            "Competition": self.competition,
        }

    @property
    def deduplication_key(self) -> str:
        """Stable key for deduplicating identical matches."""
        return f"{self.date}|{self.home_team.lower()}|{self.away_team.lower()}|{self.score.strip()}|{self.competition.lower()}"


class DiagnosticRecord(BaseModel):
    """Details on unparseable or rejected raw match rows."""
    raw_record: RawMatchRecord
    error_message: str
    stage: str = "normalization"


class ExtractionSummary(BaseModel):
    """Summary metrics of an H2H extraction operation."""
    source_type: str
    source_name: str
    rows_found: int = 0
    rows_exported: int = 0
    duplicates_removed: int = 0
    invalid_rows_skipped: int = 0
    output_path: Optional[str] = None
    diagnostics_path: Optional[str] = None

    def display_report(self) -> str:
        return (
            f"Source: {self.source_type} ({self.source_name})\n"
            f"Rows found: {self.rows_found}\n"
            f"Rows exported: {self.rows_exported}\n"
            f"Duplicates removed: {self.duplicates_removed}\n"
            f"Invalid rows skipped: {self.invalid_rows_skipped}\n"
            f"Output: {self.output_path or 'N/A'}"
        )
