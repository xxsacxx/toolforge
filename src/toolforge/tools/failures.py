from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from toolforge.db import execute, fetch_all, fetch_one
from toolforge.settings import get_settings


def _audit(tool_name: str, arguments: dict[str, Any], result_preview: str, ok: bool, latency_ms: int) -> None:
    execute(
        """
        INSERT INTO tool_audit (tool_name, arguments, result_preview, ok, latency_ms)
        VALUES (%s, %s::jsonb, %s, %s, %s)
        """,
        (tool_name, json.dumps(arguments), result_preview[:2000], ok, latency_ms),
    )


def _serialize_failure(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "job_name": row["job_name"],
        "step": row["step"],
        "environment": row["environment"],
        "status": row["status"],
        "error_code": row["error_code"],
        "error_message": row["error_message"],
        "log_uri": row["log_uri"],
        "touched_tables": list(row["touched_tables"] or []),
        "failed_at": row["failed_at"].isoformat() if row["failed_at"] else None,
    }


def get_last_failure(job_name: str | None = None) -> dict[str, Any]:
    """Return the most recent job failure the agent is allowed to see."""
    started = time.perf_counter()
    args = {"job_name": job_name}
    try:
        if job_name:
            row = fetch_one(
                """
                SELECT * FROM job_failures
                WHERE job_name = %s
                ORDER BY failed_at DESC
                LIMIT 1
                """,
                (job_name,),
            )
        else:
            row = fetch_one(
                """
                SELECT * FROM job_failures
                ORDER BY failed_at DESC
                LIMIT 1
                """
            )
        if not row:
            result = {"found": False, "message": "No job failures recorded."}
        else:
            result = {"found": True, "failure": _serialize_failure(row)}
        preview = json.dumps(result)[:500]
        _audit("get_last_failure", args, preview, True, int((time.perf_counter() - started) * 1000))
        return result
    except Exception as exc:  # noqa: BLE001 — surface to agent as tool error
        _audit("get_last_failure", args, str(exc), False, int((time.perf_counter() - started) * 1000))
        return {"found": False, "error": str(exc)}


def list_recent_failures(limit: int = 5) -> dict[str, Any]:
    """List recent failures (capped)."""
    started = time.perf_counter()
    limit = max(1, min(limit, 20))
    args = {"limit": limit}
    try:
        rows = fetch_all(
            """
            SELECT * FROM job_failures
            ORDER BY failed_at DESC
            LIMIT %s
            """,
            (limit,),
        )
        result = {"count": len(rows), "failures": [_serialize_failure(r) for r in rows]}
        _audit("list_recent_failures", args, json.dumps(result)[:500], True, int((time.perf_counter() - started) * 1000))
        return result
    except Exception as exc:  # noqa: BLE001
        _audit("list_recent_failures", args, str(exc), False, int((time.perf_counter() - started) * 1000))
        return {"count": 0, "error": str(exc)}


def logs_fetch(log_uri: str | None = None, failure_id: int | None = None, tail_lines: int = 50) -> dict[str, Any]:
    """
    Week 1: read seeded local logs referenced by seed:// URIs.
    Week 2+: MinIO / object store.
    """
    started = time.perf_counter()
    tail_lines = max(1, min(tail_lines, 200))
    args = {"log_uri": log_uri, "failure_id": failure_id, "tail_lines": tail_lines}
    try:
        uri = log_uri
        if failure_id is not None and not uri:
            row = fetch_one("SELECT log_uri FROM job_failures WHERE id = %s", (failure_id,))
            if not row:
                result = {"ok": False, "error": f"failure_id={failure_id} not found"}
                _audit("logs_fetch", args, result["error"], False, int((time.perf_counter() - started) * 1000))
                return result
            uri = row["log_uri"]
        if not uri:
            # default to last failure log
            last = get_last_failure()
            if not last.get("found"):
                return {"ok": False, "error": "No failure/log to fetch"}
            uri = last["failure"]["log_uri"]

        if not uri.startswith("seed://logs/"):
            result = {
                "ok": False,
                "error": "Week 1 only allows seed://logs/* URIs (allowlist).",
                "log_uri": uri,
            }
            _audit("logs_fetch", args, result["error"], False, int((time.perf_counter() - started) * 1000))
            return result

        filename = uri.removeprefix("seed://logs/")
        # Resolve relative to repo root (parent of src/), not process cwd.
        repo_root = Path(__file__).resolve().parents[3]
        configured = Path(get_settings().seed_log_dir)
        path = configured if configured.is_absolute() else repo_root / configured
        path = path / filename
        if not path.is_file():
            result = {"ok": False, "error": f"Log file missing: {path}", "log_uri": uri}
            _audit("logs_fetch", args, result["error"], False, int((time.perf_counter() - started) * 1000))
            return result

        lines = path.read_text(encoding="utf-8").splitlines()
        tail = lines[-tail_lines:]
        result = {
            "ok": True,
            "log_uri": uri,
            "total_lines": len(lines),
            "tail_lines": len(tail),
            "content": "\n".join(tail),
        }
        _audit("logs_fetch", args, result["content"][:500], True, int((time.perf_counter() - started) * 1000))
        return result
    except Exception as exc:  # noqa: BLE001
        _audit("logs_fetch", args, str(exc), False, int((time.perf_counter() - started) * 1000))
        return {"ok": False, "error": str(exc)}
