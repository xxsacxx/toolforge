from __future__ import annotations

import json
from typing import Optional

import typer
from rich.console import Console

from toolforge.agent import render_run, run_agent
from toolforge.db import fetch_one
from toolforge.tools.failures import get_last_failure, list_recent_failures, logs_fetch

app = typer.Typer(
    name="toolforge",
    help="Toolforge Path B — roads for agents (job-failed investigate loop).",
    no_args_is_help=True,
)
console = Console()


@app.command("health")
def health() -> None:
    """Check Postgres connectivity and seed data."""
    try:
        row = fetch_one("SELECT COUNT(*)::int AS n FROM job_failures")
        console.print(f"[green]OK[/green] database reachable — job_failures={row['n'] if row else 0}")
    except Exception as exc:  # noqa: BLE001
        console.print(f"[red]FAIL[/red] {exc}")
        raise typer.Exit(1) from exc


@app.command("ask")
def ask(
    question: str = typer.Argument(..., help="Natural language question for the thin agent"),
) -> None:
    """Run the Week 1 agent loop (deterministic without OPENAI_API_KEY)."""
    run = run_agent(question)
    render_run(run)


@app.command("mcp")
def mcp_serve() -> None:
    """Start the MCP stdio server (for Claude Code / Cursor / MCP clients)."""
    from toolforge.mcp_server import main

    main()


@app.command("tool")
def tool(
    name: str = typer.Argument(..., help="get_last_failure | list_recent_failures | logs_fetch"),
    job_name: Optional[str] = typer.Option(None, help="Filter for get_last_failure"),
    limit: int = typer.Option(5, help="Limit for list_recent_failures"),
    failure_id: Optional[int] = typer.Option(None, help="Failure id for logs_fetch"),
    tail_lines: int = typer.Option(50, help="Tail lines for logs_fetch"),
) -> None:
    """Call a single tool directly (debug / demos without the agent loop)."""
    if name == "get_last_failure":
        result = get_last_failure(job_name=job_name)
    elif name == "list_recent_failures":
        result = list_recent_failures(limit=limit)
    elif name == "logs_fetch":
        result = logs_fetch(failure_id=failure_id, tail_lines=tail_lines)
    else:
        console.print(f"[red]Unknown tool:[/red] {name}")
        raise typer.Exit(2)
    console.print_json(json.dumps(result))


@app.command("demo")
def demo() -> None:
    """Friday Week 1 demo: live agent trail, then graded eval board."""
    console.rule("[bold]Toolforge Week 1 — live agent[/bold]")
    for q in (
        "What failed last?",
        "Pull the logs for the last failure",
        "Investigate why etl_payments_daily failed",
    ):
        console.print()
        run = run_agent(q)
        render_run(run)

    console.rule("[bold]Toolforge Week 1 — eval board[/bold]")
    from toolforge.evals.harness import run_suite

    run_suite("week1_capability")
    run_suite("week1_regression")


@app.command("eval")
def eval_cmd(
    suite: str = typer.Option("week1_capability", "--suite", "-s", help="Suite id under evals/suites/"),
    show_transcripts: bool = typer.Option(False, "--show-transcripts", help="Print full transcripts"),
) -> None:
    """Run an eval suite (tasks → trials → graders → pass@1)."""
    from toolforge.evals.harness import run_suite

    result = run_suite(suite, show_transcripts=show_transcripts)
    if result["pass_at_1"] < 1.0 and suite.endswith("regression"):
        raise typer.Exit(1)
    if result["pass_at_1"] < 1.0 and "capability" in suite:
        # Capability may be <100% early; still exit 0 but warn.
        console.print("[yellow]Capability suite not fully green — expected early; read transcripts.[/yellow]")


if __name__ == "__main__":
    app()
