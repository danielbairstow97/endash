"""CLI entrypoint: `uv run edp --help` (or `just pipeline --help`).

Stages map to directories under data/: raw → clean → facts → published.
Every stage should be re-runnable on its own from the stage before it.
"""

from typing import Annotated

from energy_pipeline.cli import geography
import typer

app = typer.Typer(no_args_is_help=True, help="Energy dashboard data pipeline")
app.add_typer(geography.app, name="geography")

DatasetOpt = Annotated[str | None, typer.Option("--dataset", "-d", help="Limit to one dataset id.")]


@app.command()
def fetch(dataset: DatasetOpt = None, force: bool = False) -> None:
    """Download raw snapshots for datasets that are due (or all, with --force)."""
    raise NotImplementedError


@app.command()
def build(dataset: DatasetOpt = None) -> None:
    """raw → clean → facts → rollups → normalised metrics."""
    raise NotImplementedError


@app.command()
def publish(dry_run: bool = False) -> None:
    """Write the versioned folder, validate it, then flip manifest.json."""
    raise NotImplementedError


@app.command()
def validate(path: str = "data/published") -> None:
    """Validate a published tree against contracts/ and the quality gates."""
    raise NotImplementedError


@app.command("run-all")
def run_all(force: bool = False) -> None:
    """fetch → build → publish for everything that is due."""
    raise NotImplementedError
