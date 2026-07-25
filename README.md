# Football H2H Data Extractor

Python utility for extracting Head-to-Head (H2H) football match history from sports APIs or webpage URLs, normalizing raw date/score data, and exporting clean reports to Excel (.xlsx) or CSV (.csv).

## Features

- **Data Sources**:
  - API Mode: Fetch match history via REST APIs (Football-Data.org v4 or built-in mock provider).
  - URL Mode: Extract H2H data directly from web pages using static HTML parsing (`httpx` + `BeautifulSoup`), with automatic `Playwright` fallback for JavaScript-rendered tables.
- **Normalization Engine**:
  - Standardizes dates across formats (`YYYY-MM-DD`, `DD/MM/YYYY`, `Jul 25, 2026`, `Yesterday`, etc.) into ISO format (`YYYY-MM-DD`).
  - Cleans scores (`2-1`, `0 : 2`, `FT 1-1`, `2-1 AET`, `Postponed`) and calculates match outcomes (`Home Win`, `Away Win`, `Draw`, `Unknown`).
  - Automatic deduplication based on match signatures.
- **Spreadsheet Exports**:
  - Excel (`.xlsx`): Styled header, frozen panes, auto-fit column widths, and autofilter using `openpyxl`.
  - CSV (`.csv`): Excel-compatible UTF-8 with BOM (`utf-8-sig`) encoding.
- **Interfaces**:
  - CLI built with Typer and Rich.
  - Desktop GUI built with PySide6.

## Installation

```bash
# Clone the repository
git clone https://github.com/dzmih/fpp.git
cd fpp

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1

# Install package and dependencies
pip install -e .[dev]

# Install Playwright browser binaries (required for JS page rendering)
playwright install chromium
```

## Quick Start

### CLI Usage

**API Mode (Mock provider):**
```bash
football-h2h api --provider mock --home "Arsenal" --away "Chelsea" --limit 10 --output exports/h2h_results.xlsx
```

**API Mode (Football-Data.org API):**
```bash
football-h2h api --provider football-data --api-key "YOUR_API_KEY" --home "Arsenal" --away "Chelsea" --output exports/h2h_api.xlsx
```

**URL Mode:**
```bash
football-h2h url --url "https://example.com/h2h/arsenal-vs-chelsea" --output exports/h2h_web.xlsx
```

Force headless browser rendering for JS-rendered pages:
```bash
football-h2h url --url "https://example.com/h2h/arsenal-vs-chelsea" --browser --format csv
```

### Desktop GUI

Launch the PySide6 desktop interface:
```bash
football-h2h gui
```

## Output Format

Both Excel and CSV exports generate columns in this order:

| Date | Match | Score | Result | Competition |
| :--- | :--- | :---: | :---: | :--- |
| 2026-04-23 | Arsenal vs Chelsea | 5-0 | Home Win | Premier League |
| 2025-10-21 | Chelsea vs Arsenal | 2-2 | Draw | Premier League |
| 2025-05-02 | Arsenal vs Chelsea | 3-1 | Home Win | Premier League |

## Configuration

Set environment variables in `.env` (optional):

```env
FOOTBALL_DATA_API_KEY=your_api_key_here
DEFAULT_TIMEOUT=15.0
MAX_RETRIES=3
HEADLESS_BROWSER=true
```

## Running Tests

Run the unit test suite:

```bash
pytest tests/ -v
```

## License

MIT
