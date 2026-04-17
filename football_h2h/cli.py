"""Command Line Interface for Football H2H Data Extractor."""

from pathlib import Path
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from football_h2h.services.h2h_service import H2HService
from football_h2h.providers.api_provider import MockApiProvider, FootballDataOrgProvider
from football_h2h.providers.url_provider import URLProvider
from football_h2h.exceptions import FootballH2HError
from football_h2h import __version__

app = typer.Typer(
    name="football-h2h",
    help="Football Head-to-Head (H2H) Data Extractor and Normalizer",
    add_completion=False,
)
console = Console()


def version_callback(value: bool):
    if value:
        console.print(f"[bold green]Football H2H Extractor[/bold green] v{__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None, "--version", "-v", callback=version_callback, is_eager=True, help="Show version and exit."
    )
):
    pass


@app.command("api")
def api_command(
    provider: str = typer.Option(
        "mock", "--provider", "-p", help="API Provider: 'mock' or 'football-data'"
    ),
    api_key: Optional[str] = typer.Option(
        None, "--api-key", "-k", envvar="FOOTBALL_DATA_API_KEY", help="API Key for live provider"
    ),
    home: str = typer.Option("Arsenal", "--home", "-h", help="Home Team Name"),
    away: str = typer.Option("Chelsea", "--a", "--away", help="Away Team Name"),
    match_id: Optional[int] = typer.Option(None, "--match-id", help="Football-Data match ID for direct H2H lookup"),
    home_team_id: Optional[int] = typer.Option(None, "--home-team-id", help="Football-Data home team ID"),
    away_team_id: Optional[int] = typer.Option(None, "--away-team-id", help="Football-Data away team ID"),
    limit: int = typer.Option(20, "--limit", "-l", help="Maximum number of matches to fetch"),
    output: str = typer.Option("exports/h2h_api_results.xlsx", "--output", "-o", help="Output file path (.xlsx or .csv)"),
):
    """Fetch H2H match history using a sports API provider."""
    console.print(Panel(f"[bold blue]Starting API Mode[/bold blue] | Provider: {provider}", title="Football H2H Extractor"))

    try:
        if provider.lower() == "mock":
            prov = MockApiProvider(home_team=home, away_team=away, limit=limit)
        elif provider.lower() in ["football-data", "football_data", "footballdata"]:
            prov = FootballDataOrgProvider(
                api_key=api_key,
                match_id=match_id,
                home_team_id=home_team_id,
                away_team_id=away_team_id,
                limit=limit,
            )
        else:
            console.print(f"[bold red]Error:[/bold red] Unknown provider '{provider}'. Supported: 'mock', 'football-data'")
            raise typer.Exit(code=1)

        service = H2HService()
        records, summary = service.process_and_export(prov, output_path=output)

        _render_preview_table(records)
        console.print("\n[bold green][OK] Processing Complete![/bold green]")
        console.print(summary.display_report())

    except FootballH2HError as exc:
        console.print(f"[bold red]Extraction Failed:[/bold red] {exc}")
        raise typer.Exit(code=1)


@app.command("url")
def url_command(
    url: str = typer.Option(..., "--url", "-u", help="URL of webpage containing H2H match table"),
    output: str = typer.Option("exports/h2h_url_results.xlsx", "--output", "-o", help="Output file path (.xlsx or .csv)"),
    format: Optional[str] = typer.Option(None, "--format", "-f", help="Output format override: 'xlsx' or 'csv'"),
    force_browser: bool = typer.Option(False, "--browser", help="Force Playwright browser rendering"),
    interactive: bool = typer.Option(False, "--interactive", help="Open visible browser for manual login"),
):
    """Fetch H2H match history from a webpage URL."""
    console.print(Panel(f"[bold blue]Starting URL Mode[/bold blue] | URL: {url}", title="Football H2H Extractor"))

    target_output = output
    if format:
        target_output = str(Path(output).with_suffix(f".{format.lstrip('.')}"))

    try:
        prov = URLProvider(url=url, force_browser=force_browser, interactive_login=interactive)
        service = H2HService()
        records, summary = service.process_and_export(prov, output_path=target_output)

        _render_preview_table(records)
        console.print("\n[bold green][OK] Processing Complete![/bold green]")
        console.print(summary.display_report())

    except FootballH2HError as exc:
        console.print(f"[bold red]Extraction Failed:[/bold red] {exc}")
        raise typer.Exit(code=1)


@app.command("gui")
def gui_command():
    """Launch the Desktop Graphical User Interface (GUI)."""
    try:
        from football_h2h.gui import launch_gui
        launch_gui()
    except Exception as exc:
        console.print(f"[bold red]Failed to launch GUI:[/bold red] {exc}")
        raise typer.Exit(code=1)


def _render_preview_table(records):
    if not records:
        console.print("[yellow]No records to display in preview table.[/yellow]")
        return

    table = Table(title="Extracted H2H Matches Preview (First 10 Rows)", show_header=True, header_style="bold cyan")
    table.add_column("Date", style="dim", width=12)
    table.add_column("Match", style="bold white", width=30)
    table.add_column("Score", justify="center", width=10)
    table.add_column("Result", justify="center", width=12)
    table.add_column("Competition", width=20)

    for rec in records[:10]:
        res_style = "green" if "Win" in rec.result.value else ("yellow" if rec.result.value == "Draw" else "white")
        table.add_row(
            rec.date,
            rec.match,
            rec.score,
            f"[{res_style}]{rec.result.value}[/{res_style}]",
            rec.competition,
        )

    console.print(table)


if __name__ == "__main__":
    app()
