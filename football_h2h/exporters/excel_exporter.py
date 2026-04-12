"""Excel Exporter with professional formatting using openpyxl."""

from pathlib import Path
from typing import List
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from football_h2h.models import MatchRecord
from football_h2h.exporters.base_exporter import BaseExporter
from football_h2h.exceptions import ExportError
from football_h2h.utils.logging import logger


class ExcelExporter(BaseExporter):
    """Exports match records to styled Excel (.xlsx) file using openpyxl."""

    COLUMNS = ["Date", "Match", "Score", "Result", "Competition"]

    def export(self, records: List[MatchRecord], output_path: str | Path) -> Path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        try:
            data = [rec.to_export_dict() for rec in records]
            df = pd.DataFrame(data, columns=self.COLUMNS)

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "H2H Matches"

            # 1. Write Header Row
            ws.append(self.COLUMNS)
            header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center")

            for col_idx in range(1, len(self.COLUMNS) + 1):
                cell = ws.cell(row=1, column=col_idx)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment

            # 2. Write Data Rows
            thin_border = Border(
                left=Side(style="thin", color="D9D9D9"),
                right=Side(style="thin", color="D9D9D9"),
                top=Side(style="thin", color="D9D9D9"),
                bottom=Side(style="thin", color="D9D9D9"),
            )
            data_font = Font(name="Segoe UI", size=10)
            center_align = Alignment(horizontal="center", vertical="center")
            left_align = Alignment(horizontal="left", vertical="center")

            for row_idx, record in enumerate(data, start=2):
                row_values = [
                    record["Date"],
                    record["Match"],
                    record["Score"],
                    record["Result"],
                    record["Competition"],
                ]
                ws.append(row_values)

                # Zebra striping
                fill_color = "F2F5F9" if row_idx % 2 == 0 else "FFFFFF"
                row_fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")

                for col_idx in range(1, len(self.COLUMNS) + 1):
                    cell = ws.cell(row=row_idx, column=col_idx)
                    cell.font = data_font
                    cell.fill = row_fill
                    cell.border = thin_border
                    # Alignments: Date, Score, Result centered; Match, Competition left-aligned
                    if col_idx in [1, 3, 4]:
                        cell.alignment = center_align
                    else:
                        cell.alignment = left_align

            # 3. Freeze Header Row
            ws.freeze_panes = "A2"

            # 4. Enable AutoFilter
            if len(data) > 0:
                ws.auto_filter.ref = ws.dimensions

            # 5. Adjust Column Widths Automatically
            for col in ws.columns:
                max_len = 0
                col_letter = get_column_letter(col[0].column)
                for cell in col:
                    val_str = str(cell.value or "")
                    if len(val_str) > max_len:
                        max_len = len(val_str)
                # Add padding
                ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

            wb.save(path)
            logger.info(f"Successfully exported {len(records)} records to Excel: {path.resolve()}")
            return path.resolve()

        except Exception as exc:
            logger.error(f"Failed to export Excel to {output_path}: {exc}")
            raise ExportError(f"Excel Export failed: {exc}") from exc
