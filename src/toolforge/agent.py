"""
Thin agent loop for demos.

Week 1 works WITHOUT an API key via keyword routing (deterministic hands).
If OPENAI_API_KEY is set, uses a small LLM to choose tools (optional).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Callable

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from toolforge.settings import get_settings
from toolforge.tools.failures import get_last_failure, list_recent_failures, logs_fetch

console = Console()

ToolFn = Callable[..., dict[str, Any]]

TOOLS: dict[str, ToolFn] = {
    "get_last_failure": get_last_failure,
    "list_recent_failures": list_recent_failures,
    "logs_fetch": logs_fetch,
}


@dataclass
class Step:
    tool: str
    arguments: dict[str, Any]
    result: dict[str, Any]


@dataclass
class AgentRun:
    question: str
    steps: list[Step] = field(default_factory=list)
    answer: str = ""


def _route_deterministic(question: str) -> list[tuple[str, dict[str, Any]]]:
    """Map natural language to tool calls without an LLM — always demable."""
    q = question.lower()
    plan: list[tuple[str, dict[str, Any]]] = []

    if any(w in q for w in ("list", "recent failures", "all failures", "history")):
        plan.append(("list_recent_failures", {"limit": 5}))
        return plan

    # Default investigate path for Path B demos
    job = None
    m = re.search(r"(etl_[a-z0-9_]+)", q)
    if m:
        job = m.group(1)

    plan.append(("get_last_failure", {"job_name": job} if job else {}))

    if any(w in q for w in ("log", "tail", "error detail", "what happened", "investigate", "root")):
        plan.append(("logs_fetch", {"tail_lines": 50}))

    if not any(w in q for w in ("log", "tail", "only failure", "what failed", "last fail")):
        # "investigate" style questions get logs too
        if any(w in q for w in ("why", "investigate", "root", "happen")):
            if ("logs_fetch", {"tail_lines": 50}) not in plan:
                plan.append(("logs_fetch", {"tail_lines": 50}))

    return plan


def _synthesize_answer(question: str, steps: list[Step]) -> str:
    failure = None
    logs = None
    for step in steps:
        if step.tool == "get_last_failure" and step.result.get("found"):
            failure = step.result["failure"]
        if step.tool == "list_recent_failures":
            return (
                f"Found {step.result.get('count', 0)} recent failure(s). "
                f"Latest: {json.dumps(step.result.get('failures', [])[:1], indent=2)}"
            )
        if step.tool == "logs_fetch" and step.result.get("ok"):
            logs = step.result

    if not failure:
        return "No failures found in Toolforge. Seed data may be missing — run docker compose up."

    lines = [
        f"**Job:** `{failure['job_name']}` failed at step `{failure['step']}`",
        f"**When:** {failure['failed_at']}",
        f"**Code:** `{failure.get('error_code')}`",
        f"**Message:** {failure['error_message']}",
        f"**Tables:** {', '.join(failure.get('touched_tables') or [])}",
    ]
    if logs:
        # Highlight FATAL/ERROR lines for the demo
        interesting = [
            ln for ln in logs.get("content", "").splitlines() if "ERROR" in ln or "FATAL" in ln or "WARN" in ln
        ]
        if interesting:
            lines.append("**Log signals:**")
            lines.extend(f"- `{ln}`" for ln in interesting[-5:])
        lines.append(
            "_Hypothesis (Week 1 heuristic):_ vendor schema drift raised nulls on `amount`; "
            "load aborted by NULL_SPIKE threshold."
        )
    elif "log" in question.lower():
        lines.append("Logs were not fetched. Ask: “pull the logs for the last failure”.")
    return "\n".join(lines)


def run_agent(question: str) -> AgentRun:
    settings = get_settings()
    run = AgentRun(question=question)

    if settings.openai_api_key:
        try:
            return _run_llm_agent(question)
        except Exception as exc:  # noqa: BLE001
            console.print(f"[yellow]LLM path failed ({exc}); falling back to deterministic routing.[/yellow]")

    plan = _route_deterministic(question)
    for tool_name, args in plan[: settings.agent_max_tool_calls]:
        fn = TOOLS[tool_name]
        # Filter None-less kwargs for cleaner calls
        clean = {k: v for k, v in args.items() if v is not None}
        result = fn(**clean) if clean else fn()
        run.steps.append(Step(tool=tool_name, arguments=clean, result=result))

    run.answer = _synthesize_answer(question, run.steps)
    return run


def _run_llm_agent(question: str) -> AgentRun:
    """Optional OpenAI tool-calling path."""
    from openai import OpenAI

    settings = get_settings()
    client = OpenAI(api_key=settings.openai_api_key)
    run = AgentRun(question=question)

    tool_defs = [
        {
            "type": "function",
            "function": {
                "name": "get_last_failure",
                "description": "Get the most recent job failure",
                "parameters": {
                    "type": "object",
                    "properties": {"job_name": {"type": "string"}},
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "list_recent_failures",
                "description": "List recent failures",
                "parameters": {
                    "type": "object",
                    "properties": {"limit": {"type": "integer"}},
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "logs_fetch",
                "description": "Fetch allowlisted logs for a failure",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "log_uri": {"type": "string"},
                        "failure_id": {"type": "integer"},
                        "tail_lines": {"type": "integer"},
                    },
                },
            },
        },
    ]

    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "You investigate data job failures using tools only. "
                "Call get_last_failure then logs_fetch. Be concise."
            ),
        },
        {"role": "user", "content": question},
    ]

    for _ in range(settings.agent_max_tool_calls):
        resp = client.chat.completions.create(
            model=settings.openai_model,
            messages=messages,
            tools=tool_defs,
        )
        msg = resp.choices[0].message
        if not msg.tool_calls:
            run.answer = msg.content or _synthesize_answer(question, run.steps)
            return run

        messages.append(
            {
                "role": "assistant",
                "content": msg.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                    }
                    for tc in msg.tool_calls
                ],
            }
        )
        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments or "{}")
            result = TOOLS[name](**args)
            run.steps.append(Step(tool=name, arguments=args, result=result))
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(result),
                }
            )

    run.answer = _synthesize_answer(question, run.steps)
    return run


def render_run(run: AgentRun) -> None:
    console.print(Panel(run.question, title="Question", border_style="cyan"))

    table = Table(title="Tool trail", show_lines=True)
    table.add_column("#", style="dim", width=3)
    table.add_column("Tool", style="magenta")
    table.add_column("Args")
    table.add_column("Result preview")

    for i, step in enumerate(run.steps, 1):
        preview = json.dumps(step.result)
        if len(preview) > 180:
            preview = preview[:177] + "..."
        table.add_row(str(i), step.tool, json.dumps(step.arguments), preview)

    console.print(table)
    console.print(Panel(run.answer, title="Answer", border_style="green"))
