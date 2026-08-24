"""
app.py — CLI entry point for the Tech Stack Recommender.

Usage:
    python app.py --skills Python "Machine Learning" SQL
    python app.py --skills Docker Kubernetes Terraform --top 5
    python app.py                          # interactive mode
"""

import argparse
import sys
from pathlib import Path

from recommender.display import console, print_banner
from recommender.engine import load_dataset, recommend
from recommender.display import show_results

DATA_PATH = Path(__file__).parent / "data" / "raw_skills.csv"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="tech-stack-recommender",
        description="Suggest the best-matching tech career paths based on your skills.",
    )
    parser.add_argument(
        "--skills",
        nargs="+",
        metavar="SKILL",
        help="Space-separated list of your skills (at least 3 required).",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=3,
        metavar="N",
        help="Number of top results to display (default: 3).",
    )
    return parser.parse_args()


def _prompt_skills() -> list[str]:
    """Interactively ask the user for skills with validation and retry loop."""
    console.print("[bold cyan]Enter your skills[/bold cyan] (comma-separated, at least 3):")
    while True:
        raw = input("  > ").strip()
        skills = [s.strip() for s in raw.split(",") if s.strip()]
        if len(skills) >= 3:
            return skills
        console.print(
            f"[red]✗  Got {len(skills)} skill(s). Please enter at least 3, separated by commas.[/red]"
        )


def main() -> None:
    args = _parse_args()
    print_banner()

    # Resolve skills — CLI flag or interactive prompt
    if args.skills:
        user_skills = args.skills
    else:
        user_skills = _prompt_skills()

    console.print(
        f"\n[dim]Analysing [bold]{len(user_skills)}[/bold] skill(s): "
        + ", ".join(f"[cyan]{s}[/cyan]" for s in user_skills)
        + "[/dim]\n"
    )

    try:
        df = load_dataset(str(DATA_PATH))
        results, cold_start = recommend(user_skills, df, top_n=args.top)
    except ValueError as exc:
        console.print(f"[bold red]Error:[/bold red] {exc}")
        sys.exit(1)
    except FileNotFoundError:
        console.print(f"[bold red]Error:[/bold red] Dataset not found at '{DATA_PATH}'.")
        sys.exit(1)

    show_results(results, cold_start)


if __name__ == "__main__":
    main()
