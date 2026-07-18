from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from repopilot.analysis import analyze
from repopilot.generator import GENERATED_PATHS
from repopilot.generator import doctor as run_doctor
from repopilot.generator import generate as run_generate

app = typer.Typer(no_args_is_help=True, help="Turn repositories into AI-ready guidance.")
RepoPath = Annotated[Path, typer.Argument(exists=True, file_okay=False, resolve_path=True)]


@app.command()
def scan(path: RepoPath) -> None:
    """Analyze a repository and print structured JSON without writing files."""
    result = analyze(path)
    typer.echo(json.dumps(result.model_dump(mode="json"), indent=2))


@app.command()
def generate(path: RepoPath) -> None:
    """Analyze a repository and generate agent-ready files in it."""
    result = run_generate(path)
    typer.secho(
        f"Generated {len(GENERATED_PATHS)} files ({result.confidence:.0%} confidence).", fg="green"
    )
    for relative in GENERATED_PATHS:
        typer.echo(f"  {relative}")


@app.command()
def doctor(path: RepoPath) -> None:
    """Check that generated files exist, parse, and match current inputs."""
    healthy, issues = run_doctor(path)
    if healthy:
        typer.secho("Healthy: generated files are present and current.", fg="green")
        return
    for issue in issues:
        typer.secho(f"- {issue}", fg="red", err=True)
    raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
