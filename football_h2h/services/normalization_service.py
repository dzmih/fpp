"""Normalization service for validating, transforming, and deduplicating match records."""

import re
from typing import List, Tuple
from football_h2h.models import RawMatchRecord, MatchRecord, DiagnosticRecord
from football_h2h.parsers.date_parser import parse_date_string
from football_h2h.parsers.score_parser import parse_score
from football_h2h.parsers.competition_parser import parse_competition
from football_h2h.utils.logging import logger


class NormalizationService:
    """Transforms raw extracted match data into normalized MatchRecord objects."""

    def normalize_records(
        self, raw_records: List[RawMatchRecord]
    ) -> Tuple[List[MatchRecord], List[DiagnosticRecord], int]:
        """
        Normalizes a list of RawMatchRecords.
        Returns tuple of (valid_normalized_records, diagnostic_records, duplicates_removed_count).
        """
        normalized_records: List[MatchRecord] = []
        diagnostics: List[DiagnosticRecord] = []
        seen_keys: set[str] = set()
        duplicates_count = 0

        for raw in raw_records:
            try:
                # 1. Clean team names
                home_team = self._clean_team_name(raw.home_team)
                away_team = self._clean_team_name(raw.away_team)

                if not home_team or not away_team:
                    diagnostics.append(
                        DiagnosticRecord(
                            raw_record=raw,
                            error_message="Missing or invalid team name",
                        )
                    )
                    continue

                # 2. Parse date
                date_str = parse_date_string(raw.raw_date)
                if not date_str:
                    diagnostics.append(
                        DiagnosticRecord(
                            raw_record=raw,
                            error_message=f"Unrecognized date format: '{raw.raw_date}'",
                        )
                    )
                    continue

                # 3. Parse score & result
                score_res = parse_score(raw.raw_score)

                # 4. Parse competition
                competition = parse_competition(raw.raw_competition)

                # 5. Build normalized MatchRecord
                record = MatchRecord(
                    date=date_str,
                    home_team=home_team,
                    away_team=away_team,
                    match=f"{home_team} vs {away_team}",
                    score=score_res.normalized_score,
                    result=score_res.result,
                    competition=competition,
                )

                # 6. Deduplication check
                key = record.deduplication_key
                if key in seen_keys:
                    duplicates_count += 1
                    logger.debug(f"Duplicate match removed: {record.match} ({record.date})")
                    continue

                seen_keys.add(key)
                normalized_records.append(record)

            except Exception as exc:
                diagnostics.append(
                    DiagnosticRecord(
                        raw_record=raw,
                        error_message=f"Unexpected normalization error: {str(exc)}",
                    )
                )

        logger.info(
            f"Normalization complete: {len(normalized_records)} valid records, "
            f"{duplicates_count} duplicates removed, {len(diagnostics)} invalid rows skipped."
        )
        return normalized_records, diagnostics, duplicates_count

    @staticmethod
    def _clean_team_name(name: str) -> str:
        """Trims whitespace and removes duplicate internal spaces while preserving Unicode."""
        if not name:
            return ""
        cleaned = name.strip()
        cleaned = re.sub(r"\s+", " ", cleaned)
        return cleaned
