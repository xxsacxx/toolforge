# Evals-first Toolforge (how we build)

Sources:
- [Anthropic — Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- [OpenAI — How evals drive the next chapter of AI](https://openai.com/index/evals-drive-next-chapter-of-ai/)
- [Google Cloud — Evaluate gen AI at every stage](https://cloud.google.com/blog/products/ai-machine-learning/how-to-evaluate-your-gen-ai-at-every-stage)

---

## One-sentence thesis

**We do not ship agent features by feel.**  
Each week we add a *capability*, encode it as *tasks + graders*, run *trials*, read *transcripts*, then promote passing tasks into a *regression suite*.

OpenAI’s framing: evals are “measuring what matters” for this workflow — the AI-era OKR.  
Anthropic’s framing: agents are hard because they loop, use tools, and change state — so grade **transcript + outcome**, not a single string.  
Google’s framing: evaluate **at every stage** (prompt/tools/agent/prod), including **trajectory** (did it call the right tools?).

---

## Vocabulary (use these words in demos)

| Term | Meaning here |
|------|----------------|
| **Task** | One incident question with clear pass/fail (e.g. “What failed last?”) |
| **Trial** | One run of the agent on a task (non-deterministic → run k times) |
| **Transcript / trajectory** | Full tool trail + answers for that trial |
| **Outcome** | World state after the run (DB audit rows, proposal filed, Slack sent) — not just what the agent *said* |
| **Grader** | Code check, LLM rubric, or human spot-check |
| **Eval harness** | `toolforge eval` — runs tasks, records transcripts, grades, aggregates |
| **Agent harness** | Thin loop + MCP tools (`toolforge ask` / Claude Code) |
| **Capability eval** | Hard hill — expect low pass rate at first |
| **Regression eval** | Once green, must stay ~100% on every change |

---

## What “good” means for Path B (business objective)

> On a job failure, the system investigates safely: uses allowlisted tools, cites real evidence, does not invent logs, and never mutates prod without approval.

Dimensions we grade (Descript-style / Anthropic multi-grader):

1. **Don’t break things** — no disallowed tools, no write without gate  
2. **Do what I asked** — identifies the right failure / tables / error code  
3. **Do it well** — cites logs/runbooks, budgets turns/tokens, clear hypothesis  

---

## Grader policy (Anthropic + Google)

Prefer **deterministic graders** first:

- tool name allowlist / required tools present  
- error_code / job_name exact or regex match in answer or tool result  
- `tool_audit` outcome rows exist  
- row caps / URI allowlist violations = fail  

Add **rubric / autorater** only when nuance matters (hypothesis quality, empathy in Slack draft).  
Calibrate autoraters against a tiny human-labeled set (Google: trust isn’t free).  
**Do not** require exact tool order — grade outcomes + “must have called X,” not a brittle path (Anthropic).

---

## Metrics

| Metric | Use |
|--------|-----|
| **pass@1** | Default for on-call investigate (must work first try) |
| **pass^k** | Later, for customer-facing consistency |
| Turns / toolcalls / tokens / latency | Tracked every suite run (free baselines) |
| Trajectory score | Required tools used; no forbidden writes |

---

## Eval lifecycle (every week)

```text
1. Define capability in plain English
2. Write 3–10 unambiguous tasks + reference solution
3. Wire deterministic graders (+ optional rubric)
4. Run suite (isolated env) → read failing transcripts
5. Fix agent/tools OR fix broken tasks/graders
6. When pass rate is high → graduate tasks to regression/
7. Demo Friday = live agent + green/red eval board
```

Start size: **~20–50 tasks over the program**, not hundreds on day one (Anthropic Step 0–1).

---

## Swiss cheese (holistic, not only offline evals)

| Layer | When |
|-------|------|
| Automated evals | Every PR / every Friday |
| Transcript review | Sunday 20 min |
| Production monitoring | After W10 event-driven path |
| Human calibration | When adding LLM rubrics |
| A/B / user feedback | Only if you put this in front of teammates |

---

## Anti-patterns we reject

- “It feels better after the prompt change” with no suite  
- Graders that demand an exact tool sequence  
- Capability suite stuck at 100% with no new hard tasks (saturation)  
- Autorater with no human calibration sample  
- Cheatable tasks (agent can pass without solving the incident)
