# Football H2H Data Extractor

> **Portfolio Summary**: Football H2H Data Extractor is a production-ready Python application that retrieves historical football Head-to-Head (H2H) match data from sports APIs and supported websites, normalizes inconsistent source formats, and exports clean Excel (.xlsx) or CSV (.csv) reports.

---

## 🌟 Key Features

- **Dual Extraction Modes**:
  - **API Mode**: Fetch H2H match history using API keys (supports Football-Data.org and built-in Mock provider).
  - **URL Scraping Mode**: Extract H2H match tables directly from webpage URLs using `httpx` and `BeautifulSoup4` with automatic `Playwright` headless browser rendering fallback for JavaScript-rendered sites.
- **Robust Normalization Engine**:
  - Date normalization into standard ISO 8601 (`YYYY-MM-DD`).
  - Score parsing and match result derivation (`Home Win`, `Away Win`, `Draw`, `Unknown`).
  - Team name trimming and unicode preservation.
  - Automatic deduplication using stable multi-field keys.
- **Professional Spreadsheet Exporters**:
  - **Excel (.xlsx)**: Styled bold header, frozen top row (`A2`), autofilters, auto-fitted column widths, zebra striping, and centered alignments using `openpyxl`.
  - **CSV (.csv)**: Excel-compatible UTF-8 with BOM (`utf-8-sig`) encoding.
- **Interfaces**:
  - Command Line Interface (CLI) powered by `Typer` and `Rich`.
  - Graphical User Interface (GUI) powered by `PySide6`.
- **Reliability & Diagnostics**:
  - Exponential backoff retries and 429 rate-limit handling.
  - Redacted API logging to prevent credential leakage.
  - Diagnostics JSON output for invalid or rejected rows.

---

## 📐 Architecture & Project Structure

```
d:\foot_prj\
├── football_h2h/
│   ├── cli.py                  # Typer CLI application
│   ├── gui.py                  # PySide6 Desktop GUI application
│   ├── config.py               # Application settings & environment loader
│   ├── models.py               # Pydantic data schemas & export models
│   ├── exceptions.py           # Domain exception hierarchy
│   ├── providers/              # Extensible provider abstraction layer
│   │   ├── base.py             # BaseProvider interface protocol
│   │   ├── api_provider.py     # Mock and Football-Data.org API providers
│   │   ├── url_provider.py     # URL provider with HTTPX & Playwright fallback
│   │   └── generic_html_provider.py
│   ├── parsers/                # Specialized modular parsers
│   │   ├── date_parser.py
│   │   ├── score_parser.py
│   │   ├── competition_parser.py
│   │   └── html_parser.py
│   ├── services/               # Core business logic services
│   │   ├── h2h_service.py      # Main pipeline orchestrator
│   │   ├── normalization_service.py
│   │   ├── export_service.py
│   │   └── browser_service.py  # Playwright browser integration
│   ├── exporters/              # Spreadsheet generators
│   │   ├── csv_exporter.py
│   │   └── excel_exporter.py
│   └── utils/
│       ├── logging.py          # Redacting structured logger
│       ├── retries.py          # Exponential backoff retry engine
│       └── user_agent.py
├── tests/                      # Automated PyTest suite & offline fixtures
├── examples/                   # Usage scripts
├── pyproject.toml
└── README.md
```

---

## 📊 Required Output Format

All extracted matches are normalized into this target schema and exported into spreadsheet columns:

| Date | Match | Score | Result | Competition |
| :--- | :--- | :---: | :---: | :--- |
| `2026-04-23` | Arsenal vs Chelsea | `5-0` | `Home Win` | Premier League |
| `2025-10-21` | Chelsea vs Arsenal | `2-2` | `Draw` | Premier League |
| `2025-05-02` | Arsenal vs Chelsea | `3-1` | `Home Win` | Premier League |
| `2022-11-06` | Chelsea vs Arsenal | `0-1` | `Away Win` | Premier League |

---

## 🛠️ Installation

### 1. Clone & Setup Virtual Environment
```bash
git clone https://github.com/your-username/football-h2h-data-extractor.git
cd football-h2h-data-extractor

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate
```

### 2. Install Package Dependencies
```bash
pip install -e .[dev]
```

### 3. Install Playwright Browsers (Required for JS web scraping)
```bash
playwright install chromium
```

---

## 🔑 API Key Configuration

Create a `.env` file from `.env.example`:
```bash
cp .env.example .env
```
Add your API keys to `.env` or set environment variables:
```env
FOOTBALL_DATA_API_KEY=your_football_data_org_key
```

---

## 🚀 Usage Examples

### 1. CLI - API Mode (Mock Data)
```bash
football-h2h api --provider mock --home "Arsenal" --away "Chelsea" --limit 10 --output exports/arsenal_chelsea.xlsx
```

### 2. CLI - API Mode (Live API)
```bash
football-h2h api --provider football-data --api-key "$FOOTBALL_DATA_API_KEY" --limit 20 --output exports/live_h2h.xlsx
```
Football-Data.org requires a match ID for a direct H2H query. Alternatively, provide both team IDs and the extractor will find their latest completed meeting first:
```bash
football-h2h api --provider football-data --match-id 330299 --limit 20 --output exports/live_h2h.xlsx
football-h2h api --provider football-data --home-team-id 57 --away-team-id 61 --limit 20
```

### 3. CLI - URL Scraping Mode
```bash
football-h2h url --url "https://example.com/h2h/arsenal-chelsea" --output exports/web_h2h.xlsx
```
To force Playwright browser rendering for heavily obfuscated JS pages:
```bash
football-h2h url --url "https://example.com/h2h/arsenal-chelsea" --browser --format csv
```

### 4. Interactive Browser Mode (Manual Login Support)
```bash
football-h2h url --url "https://example.com/protected-h2h" --interactive
```

### 5. Launch PySide6 GUI
```bash
football-h2h gui
```

---

## 🧪 Testing

The project includes an offline unit test suite powered by `pytest` and pre-recorded JSON/HTML fixtures in `tests/fixtures/`:

```bash
pytest tests/ -v
```

---

## ⚖️ Legal & Ethical Web Scraping Note

This application is built for legitimate statistical data extraction. When scraping web pages:
- Always review and respect the target website's `robots.txt` and Terms of Service.
- Avoid excessive request frequencies; enforce rate-limiting.
- This application does not attempt to bypass CAPTCHA, paywalls, or authentication security controls. Interactive manual login mode is provided for user-authenticated sessions.

---

## 🗺️ Roadmap & Future Enhancements

- [ ] Support additional API providers (API-Football, SportsMonks, SofaScore).
- [ ] Add PDF summary report generator.
- [ ] Add direct database storage integration (SQLite / PostgreSQL).
