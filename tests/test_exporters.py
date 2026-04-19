"""Unit tests for CSV and Excel exporters."""

from pathlib import Path
import pytest
import pandas as pd
import openpyxl

from football_h2h.models import MatchRecord, MatchResult
from football_h2h.exporters.csv_exporter import CSVExporter
from football_h2h.exporters.excel_exporter import ExcelExporter


@pytest.fixture
def sample_records():
    return [
        MatchRecord(
            date="2026-07-25",
            home_team="Arsenal",
            away_team="Chelsea",
            match="Arsenal vs Chelsea",
            score="2-1",
            result=MatchResult.HOME_WIN,
            competition="Premier League",
        ),
        MatchRecord(
            date="2025-12-10",
            home_team="Chelsea",
            away_team="Arsenal",
            match="Chelsea vs Arsenal",
            score="0-1",
            result=MatchResult.AWAY_WIN,
            competition="Premier League",
        ),
    ]


def test_csv_exporter(tmp_path: Path, sample_records):
    csv_file = tmp_path / "test_output.csv"
    exporter = CSVExporter()
    out_path = exporter.export(sample_records, csv_file)

    assert out_path.exists()
    df = pd.read_csv(out_path, encoding="utf-8-sig")

    assert list(df.columns) == ["Date", "Match", "Score", "Result", "Competition"]
    assert len(df) == 2
    assert df.iloc[0]["Match"] == "Arsenal vs Chelsea"
    assert df.iloc[0]["Result"] == "Home Win"


def test_excel_exporter(tmp_path: Path, sample_records):
    excel_file = tmp_path / "test_output.xlsx"
    exporter = ExcelExporter()
    out_path = exporter.export(sample_records, excel_file)

    assert out_path.exists()
    wb = openpyxl.load_workbook(out_path)
    ws = wb.active

    # Check header
    header_vals = [ws.cell(1, col).value for col in range(1, 6)]
    assert header_vals == ["Date", "Match", "Score", "Result", "Competition"]

    # Check freeze panes and auto filter
    assert ws.freeze_panes == "A2"
    assert ws.auto_filter.ref is not None
    assert ws.cell(2, 2).value == "Arsenal vs Chelsea"
