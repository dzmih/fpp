"""Orchestration service for executing complete H2H extraction workflows."""

from pathlib import Path
from typing import Optional, List, Tuple
from football_h2h.providers.base import BaseProvider
from football_h2h.services.normalization_service import NormalizationService
from football_h2h.services.export_service import ExportService
from football_h2h.models import MatchRecord, ExtractionSummary, DiagnosticRecord
from football_h2h.utils.logging import logger
from football_h2h.config import settings


class H2HService:
    """Orchestrates data fetching, normalization, deduplication, export, and reporting."""

    def __init__(self):
        self.normalization_service = NormalizationService()
        self.export_service = ExportService()

    def process_and_export(
        self,
        provider: BaseProvider,
        output_path: str | Path,
        save_diagnostics: bool = True,
    ) -> Tuple[List[MatchRecord], ExtractionSummary]:
        """
        Executes complete H2H pipeline:
        1. Fetch raw data from provider
        2. Parse raw match records
        3. Normalize fields and remove duplicates
        4. Export to CSV/Excel
        5. Save diagnostics if errors exist
        6. Return normalized records and summary report
        """
        source_name = provider.get_source_name()
        logger.info(f"Starting H2H extraction workflow for source: {source_name}")

        # Step 1 & 2: Fetch & Parse
        provider.validate_input()
        raw_data = provider.fetch_raw_data()
        raw_records = provider.parse_matches(raw_data)
        rows_found = len(raw_records)

        # Step 3: Normalize & Deduplicate
        normalized_records, diagnostics, dupes_removed = self.normalization_service.normalize_records(raw_records)
        rows_exported = len(normalized_records)
        rows_skipped = len(diagnostics)

        # Step 4: Export Main Data
        exported_path = self.export_service.export_matches(normalized_records, output_path)

        # Step 5: Save Diagnostics
        diag_path: Optional[Path] = None
        if save_diagnostics and diagnostics:
            diag_file_name = f"diagnostics_{Path(output_path).stem}.json"
            diag_full_path = Path(settings.diagnostics_dir) / diag_file_name
            diag_path = self.export_service.save_diagnostics(diagnostics, diag_full_path)

        # Step 6: Build Summary
        source_type = "API" if "API" in source_name else "URL"
        summary = ExtractionSummary(
            source_type=source_type,
            source_name=source_name,
            rows_found=rows_found,
            rows_exported=rows_exported,
            duplicates_removed=dupes_removed,
            invalid_rows_skipped=rows_skipped,
            output_path=str(exported_path),
            diagnostics_path=str(diag_path) if diag_path else None,
        )

        logger.info(f"\nWorkflow Finished Successfully!\n{summary.display_report()}")
        return normalized_records, summary
