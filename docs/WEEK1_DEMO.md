# Week 1 Friday demo (evals-first, ~12 min)

## Setup

```bash
docker compose up -d
source .venv/bin/activate
toolforge health
```

## Script

### 1. Frame (1 min)

> “OpenAI: evals are measuring what matters.  
> Anthropic: agents need tasks, trials, graders, transcripts, outcomes.  
> Today’s capability: investigate a seeded job failure via tools — and **prove it on a board**.”

### 2. Live agent trail (4 min)

```bash
toolforge ask "What failed last?"
toolforge ask "Pull the logs for the last failure"
toolforge ask "Investigate why etl_payments_daily failed"
```

Point at: tool names, allowlisted `seed://logs/*`, hypothesis grounded in log lines.

### 3. Eval board (4 min)

```bash
toolforge eval --suite week1_regression
toolforge eval --suite week1_capability
# or both via:
toolforge demo
```

Explain:
- **Regression** must stay green (environment + basics)  
- **Capability** is the hill — show any red → `--show-transcripts`  
- Graders = required tools + regex + `tool_audit` outcome (not vibes)

```bash
toolforge eval -s week1_capability --show-transcripts
```

### 4. Close (1 min)

> “Next week we don’t ‘add Kafka for fun’ — we add tasks that fail until event→investigate is graded green.”

## Success criteria

- [ ] `week1_regression` pass@1 = 100%  
- [ ] `week1_capability` majority green (ideally 100% on deterministic router)  
- [ ] You can explain task / trial / grader / transcript / outcome  
- [ ] At least one transcript read aloud for a pass and a fail (if any)
