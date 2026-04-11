"""CSV Exporter for exporting normalized match data with UTF-8 BOM encoding."""

from pathlib import Path
from typing import List
import pandas as pd
from football_h2h.models import MatchRecord
from football_h2h.exporters.base_exporter import BaseExporter
from football_h2h.exceptions import ExportError
from football_h2h.utils.logging import logger


class CSVExporter(BaseExporter):
    """Exports match records to a CSV file formatted with UTF-8 BOM."""

    COLUMNS = ["Date", "Match", "Score", "Result", "Competition"]

    def export(self, records: List[MatchRecord], output_path: str | Path) -> Path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        try:
            data = [rec.to_export_dict() for rec in records]
            df = pd.DataFrame(data, columns=self.COLUMNS)

            # Save as UTF-8 with BOM (utf-8-sig) for seamless opening in Excel
            df.to_csv(path, index=False, encoding="utf-8-sig")
            logger.info(f"Successfully exported {len(records)} records to CSV: {path.resolve()}")
            return path.resolve()
        except Exception as exc:
            logger.error(f"Failed to export CSV to {output_path}: {exc}")
            raise ExportError(f"CSV Export failed: {exc}") from exc
