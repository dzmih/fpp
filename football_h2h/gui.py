"""PySide6 Graphical User Interface for Football H2H Data Extractor."""

import sys
from pathlib import Path
from typing import List, Optional

try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
        QComboBox, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
        QTextEdit, QLabel, QFileDialog, QSpinBox, QProgressBar, QMessageBox, QGroupBox, QHeaderView
    )
    from PySide6.QtCore import Qt, QThread, Signal
    from PySide6.QtGui import QFont
    PYSIDE_AVAILABLE = True
except ImportError:
    PYSIDE_AVAILABLE = False

from football_h2h.services.h2h_service import H2HService
from football_h2h.providers.api_provider import MockApiProvider, FootballDataOrgProvider
from football_h2h.providers.url_provider import URLProvider
from football_h2h.models import MatchRecord, ExtractionSummary
from football_h2h.utils.logging import logger


class ExtractionThread(QThread):
    """Background worker thread to run extraction without blocking the UI looper."""

    finished_signal = Signal(object, object)  # (records, summary)
    error_signal = Signal(str)

    def __init__(self, provider, output_path: str):
        super().__init__()
        self.provider = provider
        self.output_path = output_path

    def run(self):
        try:
            service = H2HService()
            records, summary = service.process_and_export(self.provider, self.output_path)
            self.finished_signal.emit(records, summary)
        except Exception as exc:
            self.error_signal.emit(str(exc))


class FootballH2HGui(QMainWindow):
    """Main window for Football H2H Data Extractor GUI."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Football H2H Data Extractor")
        self.resize(1000, 700)
        self.extracted_records: List[MatchRecord] = []

        self._init_ui()

    def _init_ui(self):
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)

        # Title Header
        title_label = QLabel("Football H2H Data Extractor")
        title_font = QFont("Segoe UI", 16, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        # Config Panel Group
        config_group = QGroupBox("Extraction Parameters")
        config_layout = QFormLayout(config_group)

        # Source Mode
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["API Mode (Mock)", "API Mode (Football-Data.org)", "URL Mode (Web Scraping)"])
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)
        config_layout.addRow("Source Mode:", self.mode_combo)

        # API Key
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("Enter API Key (Optional for Mock)")
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        config_layout.addRow("API Key:", self.api_key_input)

        self.match_id_input = QLineEdit()
        self.match_id_input.setPlaceholderText("Match ID (recommended for Football-Data.org)")
        self.match_id_input.setEnabled(False)
        config_layout.addRow("Football-Data Match ID:", self.match_id_input)

        team_ids_layout = QHBoxLayout()
        self.home_team_id_input = QLineEdit()
        self.away_team_id_input = QLineEdit()
        self.home_team_id_input.setPlaceholderText("Home team ID")
        self.away_team_id_input.setPlaceholderText("Away team ID")
        self.home_team_id_input.setEnabled(False)
        self.away_team_id_input.setEnabled(False)
        team_ids_layout.addWidget(self.home_team_id_input)
        team_ids_layout.addWidget(self.away_team_id_input)
        config_layout.addRow("Football-Data Team IDs:", team_ids_layout)

        # Teams
        teams_layout = QHBoxLayout()
        self.home_input = QLineEdit("Arsenal")
        self.away_input = QLineEdit("Chelsea")
        teams_layout.addWidget(QLabel("Home:"))
        teams_layout.addWidget(self.home_input)
        teams_layout.addWidget(QLabel("Away:"))
        teams_layout.addWidget(self.away_input)
        config_layout.addRow("Teams:", teams_layout)

        # URL Field
        self.url_input = QLineEdit("https://example.com/h2h/arsenal-chelsea")
        self.url_input.setEnabled(False)
        config_layout.addRow("Webpage URL:", self.url_input)

        # Output Path selection
        output_layout = QHBoxLayout()
        self.output_input = QLineEdit("exports/h2h_results.xlsx")
        self.browse_btn = QPushButton("Browse...")
        self.browse_btn.clicked.connect(self._browse_output_file)
        output_layout.addWidget(self.output_input)
        output_layout.addWidget(self.browse_btn)
        config_layout.addRow("Output File:", output_layout)

        main_layout.addWidget(config_group)

        # Action Buttons & Progress Bar
        action_layout = QHBoxLayout()
        self.fetch_btn = QPushButton("Fetch & Extract Data")
        self.fetch_btn.setFixedHeight(40)
        self.fetch_btn.setStyleSheet("font-weight: bold; background-color: #1F4E78; color: white;")
        self.fetch_btn.clicked.connect(self._start_extraction)
        action_layout.addWidget(self.fetch_btn)

        main_layout.addLayout(action_layout)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate mode
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        # Preview Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Date", "Match", "Score", "Result", "Competition"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        main_layout.addWidget(self.table)

        # Status Log Console
        self.log_console = QTextEdit()
        self.log_console.setReadOnly(True)
        self.log_console.setMaximumHeight(120)
        main_layout.addWidget(self.log_console)

        self.setCentralWidget(main_widget)

    def _on_mode_changed(self, index: int):
        is_url_mode = (index == 2)
        self.url_input.setEnabled(is_url_mode)
        self.home_input.setEnabled(not is_url_mode)
        self.away_input.setEnabled(not is_url_mode)
        self.api_key_input.setEnabled(index == 1)
        for field in (self.match_id_input, self.home_team_id_input, self.away_team_id_input):
            field.setEnabled(index == 1)

    def _browse_output_file(self):
        filename, _ = QFileDialog.getSaveFileName(
            self, "Select Output File", "exports/h2h_results.xlsx", "Excel Files (*.xlsx);;CSV Files (*.csv)"
        )
        if filename:
            self.output_input.setText(filename)

    def _start_extraction(self):
        mode_idx = self.mode_combo.currentIndex()
        output_path = self.output_input.text().strip()

        try:
            if mode_idx == 0:
                provider = MockApiProvider(
                    home_team=self.home_input.text().strip(),
                    away_team=self.away_input.text().strip(),
                )
            elif mode_idx == 1:
                provider = FootballDataOrgProvider(
                    api_key=self.api_key_input.text().strip() or None,
                    match_id=int(self.match_id_input.text()) if self.match_id_input.text().strip() else None,
                    home_team_id=int(self.home_team_id_input.text()) if self.home_team_id_input.text().strip() else None,
                    away_team_id=int(self.away_team_id_input.text()) if self.away_team_id_input.text().strip() else None,
                )
            else:
                provider = URLProvider(url=self.url_input.text().strip())
        except Exception as exc:
            QMessageBox.critical(self, "Configuration Error", str(exc))
            return

        self.fetch_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.log_console.append(f"Starting extraction using {provider.get_source_name()}...")

        self.worker = ExtractionThread(provider, output_path)
        self.worker.finished_signal.connect(self._on_extraction_finished)
        self.worker.error_signal.connect(self._on_extraction_error)
        self.worker.start()

    def _on_extraction_finished(self, records: List[MatchRecord], summary: ExtractionSummary):
        self.fetch_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.extracted_records = records

        # Populate Preview Table
        self.table.setRowCount(len(records))
        for row_idx, rec in enumerate(records):
            self.table.setItem(row_idx, 0, QTableWidgetItem(rec.date))
            self.table.setItem(row_idx, 1, QTableWidgetItem(rec.match))
            self.table.setItem(row_idx, 2, QTableWidgetItem(rec.score))
            self.table.setItem(row_idx, 3, QTableWidgetItem(rec.result.value))
            self.table.setItem(row_idx, 4, QTableWidgetItem(rec.competition))

        self.log_console.append("[OK] Extraction complete!")
        self.log_console.append(summary.display_report())
        QMessageBox.information(self, "Success", f"Successfully exported {len(records)} matches to:\n{summary.output_path}")

    def _on_extraction_error(self, err_msg: str):
        self.fetch_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.log_console.append(f"[ERROR] {err_msg}")
        QMessageBox.critical(self, "Extraction Error", err_msg)


def launch_gui():
    if not PYSIDE_AVAILABLE:
        print("PySide6 is not installed. Run 'pip install PySide6' to use the GUI interface.")
        return

    app = QApplication(sys.argv)
    gui = FootballH2HGui()
    gui.show()
    sys.exit(app.exec())
