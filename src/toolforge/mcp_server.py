"""MCP server — expose Toolforge hands to any agent host (Claude Code, agentctl, etc.)."""

from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

from toolforge.tools.failures import get_last_failure, list_recent_failures, logs_fetch

mcp = FastMCP(
    "toolforge",
    instructions=(
        "Toolforge Path B: deterministic tools for investigating job failures. "
        "Prefer get_last_failure then logs_fetch. Never invent log lines."
    ),
)


@mcp.tool()
def get_last_failure_tool(job_name: str | None = None) -> str:
    """Return the most recent job failure. Optionally filter by job_name."""
    return json.dumps(get_last_failure(job_name=job_name), indent=2)


@mcp.tool()
def list_recent_failures_tool(limit: int = 5) -> str:
    """List recent job failures (max 20)."""
    return json.dumps(list_recent_failures(limit=limit), indent=2)


@mcp.tool()
def logs_fetch_tool(
    log_uri: str | None = None,
    failure_id: int | None = None,
    tail_lines: int = 50,
) -> str:
    """Fetch allowlisted log tails for a failure (seed://logs/* in Week 1)."""
    return json.dumps(
        logs_fetch(log_uri=log_uri, failure_id=failure_id, tail_lines=tail_lines),
        indent=2,
    )


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
