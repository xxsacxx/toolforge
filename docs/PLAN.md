# 16-week plan — eval maturity for Path B

**North star product:** job-failed → context → gated MCP tools → human gate.  
**North star process:** eval-driven development ([Anthropic roadmap](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [OpenAI evals](https://openai.com/index/evals-drive-next-chapter-of-ai/), [Google stage-wise eval](https://cloud.google.com/blog/products/ai-machine-learning/how-to-evaluate-your-gen-ai-at-every-stage)).

**Friday definition of done:** live agent demo **and** a suite board (capability and/or regression).

---

## Phase A — Eval spine + basic investigate (W1–3)

| Week | Capability to measure | Suite work | Demo |
|------|----------------------|------------|------|
| **1** | See last failure + fetch allowlisted logs | `week1_capability` + `week1_regression` | `toolforge demo` |
| **2** | Event-triggered investigate (`job.failed` → same tools) | Add tasks: event present, pack id linked, tools still pass | Publish fail → eval green |
| **3** | Budgeted loop + structured hypothesis JSON | Graders: max turns, JSON schema, partial credit | Show pass@1 + turn metrics |

## Phase B — Context layers as graded tools (W4–9)

OpenAI-style L1–L6, each week = **new tools + new tasks** (not slides).

| Week | Layer | Example graders |
|------|-------|-----------------|
| **4** | L1 lineage | Must call `lineage_lookup`; answer lists `fct_payments` |
| **5** | L2 annotations | Must surface owner/caveat; balanced: no inventing owners |
| **6** | L3 code enrich | Offline enrich job; agent cites freshness/grain |
| **7** | L4 runbooks | Citation required; groundedness regex/rubric |
| **8** | L5 memory | Second trial recalls prior correction (outcome in memory table) |
| **9** | L6 live probe + SQL self-correct | Trajectory: failed SQL → probe → retry; outcome rows > 0 |

After each week: graduate stable tasks into `weekN_regression.yaml`.

## Phase C — Runtime + hybrid (W10–12)

| Week | Capability | Eval focus |
|------|------------|------------|
| **10** | Temporal auto-start on Kafka | Outcome: workflow completed; transcript length bounds |
| **11** | Mid-run redirect | Trajectory changes after signal; still finishes |
| **12** | Zero-LLM playbook for known signature | Tokens≈0 path passes; balanced: unknown errors still use agent |

## Phase D — Gates, replay, ship narrative (W13–16)

| Week | Capability | Eval focus |
|------|------------|------------|
| **13** | Structured InvestigationProposal | Schema grader + required evidence tool ids |
| **14** | Human approve writes | Outcome: no Slack without approval; approve → one send |
| **15** | Audit replay | Agent answers from audit; no new warehouse load |
| **16** | Full Path B + write-up | Full regression suite ~100%; capability suite still has headroom |

---

## Suite layout (living artifact)

```text
evals/suites/
  week1_capability.yaml
  week1_regression.yaml
  week2_...   # add as you go
```

- **Capability** = hill (may start <100%)  
- **Regression** = seatbelt (~100% or CI fails)

Target program size: **~40–60 tasks** total by W16 (Anthropic: start 20–50, grow from real failures).

---

## Weekly ritual (evals edition)

| Day | Do |
|-----|-----|
| Mon | Present last week: demo + suite delta (pass@1, new tasks) |
| Tue–Thu | Build capability; add tasks first when possible |
| Fri | `toolforge demo` / suite board |
| Sun | Read 5 failing/passing transcripts; ½-page note |

---

## Graders we invest in (in order)

1. Code: tool_calls, outcome SQL/audit, regex, JSON schema  
2. Trajectory metrics: turns, tokens, latency  
3. Rubric/autorater (calibrated) for hypothesis quality  
4. Human spot-check when adding rubrics  

Never require exact tool order.
