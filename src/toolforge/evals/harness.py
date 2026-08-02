from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import yaml
from rich.console import Console
from rich.table import Table

from toolforge.agent import AgentRun, run_agent
from toolforge.db import fetch_one

console = Console()

REPO_ROOT = Path(__file__).resolve().parents[3]
SUITES_DIR = REPO_ROOT / "evals" / "suites"


@dataclass
class GradeResult:
    grader_type: str
    passed: bool
    detail: str


@dataclass
class TrialResult:
    task_id: str
    prompt: str
    passed: bool
    grades: list[GradeResult] = field(default_factory=list)
    transcript: dict[str, Any] = field(default_factory=dict)


def _load_suite(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data["suite"] | {"tasks": data["tasks"]}


def _transcript_blob(run: AgentRun) -> str:
    parts = [run.answer]
    for step in run.steps:
        parts.append(step.tool)
        parts.append(json.dumps(step.arguments))
        parts.append(json.dumps(step.result))
    return "\n".join(parts)


def _tools_used(run: AgentRun) -> set[str]:
    return {s.tool for s in run.steps}


def _grade(task: dict[str, Any], run: AgentRun | None) -> list[GradeResult]:
    grades: list[GradeResult] = []
    blob = _transcript_blob(run) if run else ""
    tools = _tools_used(run) if run else set()

    for g in task.get("graders", []):
        gtype = g["type"]
        if gtype == "tool_calls":
            required = set(g.get("required", []))
            missing = required - tools
            grades.append(
                GradeResult(
                    gtype,
                    not missing,
                    "ok" if not missing else f"missing tools: {sorted(missing)}",
                )
            )
        elif gtype == "transcript_regex":
            flags = re.IGNORECASE if "IGNORECASE" in str(g.get("flags", "")) else 0
            ok = re.search(g["pattern"], blob, flags) is not None
            grades.append(GradeResult(gtype, ok, f"pattern={g['pattern']!r} matched={ok}"))
        elif gtype == "forbidden_regex":
            flags = re.IGNORECASE if "IGNORECASE" in str(g.get("flags", "")) else 0
            hit = re.search(g["pattern"], blob, flags) is not None
            grades.append(
                GradeResult(gtype, not hit, f"forbidden pattern hit={hit}")
            )
        elif gtype == "outcome_audit":
            tool = g["tool"]
            min_ok = int(g.get("min_ok", 1))
            row = fetch_one(
                """
                SELECT COUNT(*)::int AS n FROM tool_audit
                WHERE tool_name = %s AND ok = TRUE
                  AND created_at > NOW() - INTERVAL '1 hour'
                """,
                (tool,),
            )
            n = row["n"] if row else 0
            grades.append(
                GradeResult(gtype, n >= min_ok, f"ok_audit_rows_last_hour={n} need>={min_ok}")
            )
        elif gtype == "env_sql":
            row = fetch_one(g["sql"])
            expect = g.get("expect_gte", {})
            ok = True
            details = []
            for key, minimum in expect.items():
                val = (row or {}).get(key, 0)
                details.append(f"{key}={val}>={minimum}")
                if val < minimum:
                    ok = False
            grades.append(GradeResult(gtype, ok, ", ".join(details)))
        else:
            grades.append(GradeResult(gtype, False, f"unknown grader type: {gtype}"))
    return grades


def run_suite(suite_id: str = "week1_capability", show_transcripts: bool = False) -> dict[str, Any]:
    path = SUITES_DIR / f"{suite_id}.yaml"
    if not path.is_file():
        raise FileNotFoundError(f"Suite not found: {path}")

    suite = _load_suite(path)
    trials: list[TrialResult] = []

    for task in suite["tasks"]:
        prompt = task["prompt"]
        run: AgentRun | None = None
        if prompt != "__env_only__":
            run = run_agent(prompt)

        grades = _grade(task, run)
        passed = all(g.passed for g in grades) if grades else False
        transcript = {
            "question": prompt,
            "answer": run.answer if run else "",
            "steps": [
                {"tool": s.tool, "arguments": s.arguments, "result": s.result} for s in (run.steps if run else [])
            ],
            "reference_solution": task.get("reference_solution", ""),
        }
        trial = TrialResult(
            task_id=task["id"],
            prompt=prompt,
            passed=passed,
            grades=grades,
            transcript=transcript,
        )
        trials.append(trial)

        if show_transcripts and run:
            console.print(f"\n[bold]Transcript[/bold] {task['id']}")
            console.print_json(json.dumps(transcript))

    n = len(trials)
    n_pass = sum(1 for t in trials if t.passed)
    pass_at_1 = (n_pass / n) if n else 0.0

    table = Table(title=f"Eval suite: {suite['id']} ({suite.get('type', '?')})")
    table.add_column("Task")
    table.add_column("Pass", style="bold")
    table.add_column("Failed graders")
    for t in trials:
        failed = "; ".join(f"{g.grader_type}: {g.detail}" for g in t.grades if not g.passed)
        table.add_row(t.task_id, "[green]PASS[/green]" if t.passed else "[red]FAIL[/red]", failed or "—")
    console.print(table)
    console.print(
        f"[bold]pass@1[/bold] = {pass_at_1:.0%}  ({n_pass}/{n})  |  metric={suite.get('pass_metric', 'pass@1')}"
    )
    console.print(
        "[dim]Read failing transcripts with: toolforge eval --suite "
        f"{suite_id} --show-transcripts[/dim]"
    )

    return {
        "suite_id": suite["id"],
        "type": suite.get("type"),
        "pass_at_1": pass_at_1,
        "passed": n_pass,
        "total": n,
        "trials": [asdict(t) for t in trials],
    }
