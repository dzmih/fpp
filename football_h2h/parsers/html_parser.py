"""Static HTML parser for extracting raw match records from H2H web tables."""

import re
from typing import List, Optional
from bs4 import BeautifulSoup, Tag
from football_h2h.models import RawMatchRecord
from football_h2h.exceptions import UnsupportedPageError
from football_h2h.utils.logging import logger


class GenericHTMLParser:
    """Parses static HTML pages to identify and extract football H2H tables."""

    def parse_h2h_matches(self, html_content: str, source_url: str = "") -> List[RawMatchRecord]:
        """
        Parses HTML string and returns list of raw match records.
        Throws UnsupportedPageError if no match rows can be identified.
        """
        soup = BeautifulSoup(html_content, "html.parser")
        raw_records: List[RawMatchRecord] = []

        # Strategy 1: Look for table rows <tr>
        tables = soup.find_all("table")
        for table in tables:
            rows = table.find_all("tr")
            for row in rows:
                record = self._extract_from_tr(row, source_url)
                if record:
                    raw_records.append(record)

        # Strategy 2: Look for flexbox/grid rows or div match cards if Strategy 1 found < 2 records
        if len(raw_records) < 2:
            card_rows = soup.find_all(class_=re.compile(r"(match|h2h|event|row|fixture)", re.I))
            for card in card_rows:
                record = self._extract_from_card(card, source_url)
                if record:
                    raw_records.append(record)

        if not raw_records:
            logger.warning(f"No match rows extracted from HTML source: {source_url}")
            raise UnsupportedPageError(f"Could not locate structured H2H match rows in page HTML ({source_url})")

        logger.info(f"Extracted {len(raw_records)} raw match records from HTML ({source_url}).")
        return raw_records

    def _extract_from_tr(self, tr: Tag, source_url: str) -> Optional[RawMatchRecord]:
        cells = tr.find_all(["td", "th"])
        if len(cells) < 3:
            return None

        cell_texts = [re.sub(r"\s+", " ", cell.get_text(strip=True)) for cell in cells]
        # Filter out header rows
        if any(h in cell_texts[0].lower() for h in ["date", "time", "match", "home"]):
            return None

        # Look for score cell (e.g. 2-1 or 2 : 1), avoiding 4-digit years like 2025-12
        score_idx = -1
        raw_score = ""
        for idx, text in enumerate(cell_texts):
            # Match 1-3 digit scores, not 4-digit years
            if re.search(r"(?<!\d)\d{1,2}\s*[:\-\u2013]\s*\d{1,2}(?!\d)", text) or text.lower() in ["postponed", "cancelled"]:
                # Ensure it's not a full date string like YYYY-MM-DD
                if not re.search(r"\d{4}[-/.]\d{1,2}[-/.]\d{1,2}", text):
                    score_idx = idx
                    raw_score = text
                    break

        if score_idx == -1 or len(cell_texts) < 4:
            return None

        # Extract date (usually cell 0 or 1)
        raw_date = cell_texts[0]

        # Extract team names relative to score_idx or cells
        # Case A: Date | Home Team | Score | Away Team | Competition
        if score_idx >= 2 and score_idx + 1 < len(cell_texts):
            home_team = cell_texts[score_idx - 1]
            away_team = cell_texts[score_idx + 1]
            competition = cell_texts[-1] if len(cell_texts) > score_idx + 2 else "Unknown"
        else:
            return None

        if not home_team or not away_team:
            return None

        return RawMatchRecord(
            raw_date=raw_date,
            home_team=home_team,
            away_team=away_team,
            raw_score=raw_score,
            raw_competition=competition,
            source_info=source_url,
        )

    def _extract_from_card(self, card: Tag, source_url: str) -> Optional[RawMatchRecord]:
        text = card.get_text(separator=" ", strip=True)
        score_match = re.search(r"(\d+\s*[:\-\u2013]\s*\d+)", text)
        if not score_match:
            return None

        # Look for date pattern YYYY-MM-DD or DD/MM/YYYY or DD.MM.YYYY
        date_match = re.search(r"(\d{2,4}[-/.]\d{1,2}[-/.]\d{2,4})", text)
        if not date_match:
            return None

        raw_score = score_match.group(1)
        raw_date = date_match.group(1)

        # Look for team elements or text split
        teams = card.find_all(class_=re.compile(r"(team|club|participant)", re.I))
        if len(teams) >= 2:
            home_team = teams[0].get_text(strip=True)
            away_team = teams[1].get_text(strip=True)
            comp_elem = card.find(class_=re.compile(r"(league|comp|tournament)", re.I))
            competition = comp_elem.get_text(strip=True) if comp_elem else "Unknown"

            return RawMatchRecord(
                raw_date=raw_date,
                home_team=home_team,
                away_team=away_team,
                raw_score=raw_score,
                raw_competition=competition,
                source_info=source_url,
            )

        return None
