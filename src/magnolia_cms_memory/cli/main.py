from __future__ import annotations

import typer

from magnolia_cms_memory.services.artifact_fetcher import fetch_artifacts
from magnolia_cms_memory.services.docs_crawler import crawl_docs
from magnolia_cms_memory.services.java_analysis import analyze_all_modules, analyze_module

app = typer.Typer(no_args_is_help=True, add_completion=False)


@app.command("crawl-docs")
def crawl_docs_command(limit: int = typer.Option(None, help="Maximum number of docs pages to crawl")) -> None:
    manifest = crawl_docs(limit=limit)
    typer.echo(f"Crawled {manifest['count']} Magnolia docs pages.")


@app.command("fetch-artifacts")
def fetch_artifacts_command() -> None:
    manifest = fetch_artifacts()
    typer.echo(
        "Resolved "
        f"{manifest['downloaded_or_cached']}/{manifest['count']} Magnolia artifacts"
        f" ({manifest['failed']} failed)."
    )


@app.command("analyze-module")
def analyze_module_command(module_key: str = typer.Argument(..., help="groupId/artifactId/version")) -> None:
    note_path = analyze_module(module_key)
    typer.echo(f"Wrote module knowledge note to {note_path}")


@app.command("analyze-all")
def analyze_all_command() -> None:
    notes = analyze_all_modules()
    typer.echo(f"Wrote {len(notes)} module knowledge notes.")


def main() -> None:
    app()


if __name__ == "__main__":
    main()
