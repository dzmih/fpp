"""Sample Python script demonstrating programmatic usage of Football H2H Data Extractor."""

from pathlib import Path
from football_h2h.providers.api_provider import MockApiProvider
from football_h2h.services.h2h_service import H2HService


def run_demo():
    print("=" * 60)
    print("Football H2H Data Extractor - Programmatic Demo")
    print("=" * 60)

    # 1. Instantiate Provider (Mock API for standalone demonstration)
    provider = MockApiProvider(home_team="Arsenal", away_team="Chelsea", limit=10)

    # 2. Setup Orchestration Service
    service = H2HService()

    # 3. Process and Export to Excel
    excel_path = Path("exports/demo_arsenal_chelsea.xlsx")
    records, summary = service.process_and_export(provider, output_path=excel_path)

    print(f"\n[OK] Successfully exported {len(records)} normalized records!")
    print(summary.display_report())

    # 4. Export to CSV as well
    csv_path = Path("exports/demo_arsenal_chelsea.csv")
    csv_records, csv_summary = service.process_and_export(provider, output_path=csv_path)

    print(f"\n[OK] CSV Export Path: {csv_summary.output_path}")


if __name__ == "__main__":
    run_demo()
