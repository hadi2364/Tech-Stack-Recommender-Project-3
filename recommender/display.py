"""
display.py — Rich-powered terminal output for the Tech Stack Recommender.
"""

import pandas as pd
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

console = Console()

# Gradient colours for match bars (high → low)
_BAR_COLOURS = ["bright_green", "green", "yellow", "orange3", "red"]


def _match_bar(percent: float, width: int = 20) -> Text:
    """Return a coloured progress-bar Text object for a given match percentage."""
    filled = int((percent / 100) * width)
    colour = _BAR_COLOURS[min(int((1 - percent / 100) * len(_BAR_COLOURS)), len(_BAR_COLOURS) - 1)]
    bar = "#" * filled + "-" * (width - filled)
    text = Text()
    text.append(bar, style=colour)
    text.append(f"  {percent:.1f}%", style=f"bold {colour}")
    return text


def print_banner() -> None:
    """Print the startup banner panel."""
    console.print(
        Panel(
            "[bold cyan]Tech Stack Recommender[/bold cyan]\n"
            "[dim]Content-based career path matching · powered by TF-IDF & Cosine Similarity[/dim]",
            box=box.DOUBLE_EDGE,
            border_style="cyan",
            padding=(1, 4),
        )
    )


def show_results(results_df: pd.DataFrame, cold_start: bool) -> None:
    """
    Render the recommendation results as a rich terminal table.

    Args:
        results_df:  DataFrame with columns ['role', 'skills', 'match_percent'].
        cold_start:  If True, display a warning that fallback ranking was used.
    """
    if cold_start:
        console.print(
            Panel(
                "[bold yellow]!! Cold-start detected![/bold yellow]\n"
                "[yellow]None of your skills matched our dataset vocabulary.\n"
                "Showing the most skill-rich roles as a starting point instead.[/yellow]",
                border_style="yellow",
                padding=(1, 2),
            )
        )

    table = Table(
        title="[bold]Your Top Career Path Matches[/bold]",
        box=box.ROUNDED,
        border_style="cyan",
        header_style="bold magenta",
        show_lines=True,
        padding=(0, 1),
    )

    table.add_column("#", style="dim", width=3, justify="right")
    table.add_column("Role", style="bold white", min_width=22)
    table.add_column("Key Skills", style="dim white", min_width=40)
    table.add_column("Match", min_width=30)

    for rank, row in enumerate(results_df.itertuples(), start=1):
        skills_preview = ", ".join(str(row.skills).split()[:5]) + (
            "…" if len(str(row.skills).split()) > 5 else ""
        )
        table.add_row(
            str(rank),
            row.role,
            skills_preview,
            _match_bar(row.match_percent) if not cold_start else Text("N/A (fallback)", style="yellow"),
        )

    console.print()
    console.print(table)
    console.print()
