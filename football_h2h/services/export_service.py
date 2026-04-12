"""Export service factory for routing exports based on file extension or format flag."""

import json
from pathlib import Path
from typing import List, Optional
from football_h2h.models import MatchRecord, DiagnosticRecord
from football_h2h.exporters.csv_exporter import CSVExporter
from football_h2h.exporters.excel_exporter import ExcelExporter
from football_h2h.exceptions import ExportError
from football_h2h.utils.logging import logger


class ExportService:
    """Service to handle output file exports and diagnostic logs."""

    def __init__(self):
        self.csv_exporter = CSVExporter()
        self.excel_exporter = ExcelExporter()

    def export_matches(self, records: List[MatchRecord], output_path: str | Path) -> Path:
        path = Path(output_path)
        ext = path.suffix.lower()

        if ext in [".xlsx", ".xls"]:
            return self.excel_exporter.export(records, path)
        elif ext == ".csv":
            return self.csv_exporter.export(records, path)
        else:
            # Default to Excel if extension missing or unknown
            target_path = path.with_suffix(".xlsx")
            logger.info(f"Extension '{ext}' not recognized, defaulting to Excel: {target_path}")
            return self.excel_exporter.export(records, target_path)

    def save_diagnostics(self, diagnostics: List[DiagnosticRecord], output_path: str | Path) -> Optional[Path]:
        if not diagnostics:
            return None

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        diag_data = [diag.model_dump() for diag in diagnostics]
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(diag_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(diagnostics)} diagnostic records to {path.resolve()}")
            return path.resolve()
        except Exception as exc:
            logger.error(f"Failed to save diagnostics file to {path}: {exc}")
            return None
