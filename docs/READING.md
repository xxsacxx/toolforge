# Reading list — eval-driven Path B

Read **evals first**, then context/tools. Bias away from prompt-hack listicles.

---

## Tier 0 — How we work (read this week)

1. **[Demystifying evals for AI agents — Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)**  
   Task / trial / grader / transcript / outcome / harness. Capability vs regression. Code + model + human graders. Start with 20–50 tasks. Read transcripts. pass@k vs pass^k.

2. **[How evals drive the next chapter of AI — OpenAI](https://openai.com/index/evals-drive-next-chapter-of-ai/)**  
   Evals = measuring what matters (AI-era OKRs). Contextual evals for *your* workflow. Management clarity → AI quality.

3. **[How to evaluate gen AI at every stage — Google Cloud](https://cloud.google.com/blog/products/ai-machine-learning/how-to-evaluate-your-gen-ai-at-every-stage)**  
   Eval across the lifecycle; batch eval; trust/calibrate autoraters; rubrics; **agent trajectory** metrics (right tools, right order of decisions).

4. **[Evaluate agent workflows — OpenAI docs](https://developers.openai.com/api/docs/guides/agent-evals)**  
   Traces → graders → datasets → repeatable runs.

5. **[Evaluation best practices — OpenAI](https://developers.openai.com/api/docs/guides/evaluation-best-practices)**  
   Objective → dataset → metrics → continuous eval.

Internal digest of the above: [`EVALS.md`](EVALS.md).

---

## Tier 1 — Product shape (Path B)

6. **[Inside OpenAI’s in-house data agent](https://openai.com/index/inside-our-in-house-data-agent/)**  
   Six-layer context + self-correcting tool loop.

7. **[How OpenAI Built Its Data Agent (ByteByteGo)](https://blog.bytebytego.com/p/how-openai-built-its-data-agent)**  
   LLM + context assembly + tools + runtime diagrams.

8. **[Get out of the token path — Benn Stancil](https://benn.substack.com/p/get-out-of-the-token-path)**  
   Build roads (tools/sandboxes/gates), not another harness war.

9. **[Test Set: Benn + Wes McKinney](https://wesmckinney.com/transcripts/2026-04-20-test-set-benn-stancil)**  
   Bypass chatbot-SQL; utilities for humans *and* agents.

10. **[Building Agentic AI — Daniel Beach](https://dataengineeringcentral.substack.com/p/building-agentic-ai-fancy)**  
    Deterministic tools + full-stack reality.

11. **[DE → AI Engineer — Daniel Beach](https://dataengineeringcentral.substack.com/p/5-steps-to-go-from-data-engineer)**  
    Skills map for your journey.

---

## Tier 2 — Protocols & runtime

12. **[MCP spec](https://modelcontextprotocol.io/specification/2026-07-28)** + [architecture](https://modelcontextprotocol.io/specification/2026-07-28/architecture)  
13. **[MCP 2026-07-28 notes](https://blog.modelcontextprotocol.io/posts/2026-07-28/)** — stateless, routable  
14. **[Writing effective tools for agents — Anthropic](https://www.anthropic.com/engineering/writing-tools-for-agents)**  
15. **[Temporal docs](https://docs.temporal.io/temporal)** — W10+ durable investigate  
16. **[OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/)** — transcript cousin in prod  

---

## Week-aligned

| When | Read |
|------|------|
| W1 | Tier 0 (all three blogs) + run `toolforge eval` |
| W2–3 | OpenAI agent-evals docs; Anthropic “design graders” section |
| W4–9 | OpenAI data agent (context layers) while adding graded tools |
| W10–12 | Benn token path + Google trajectory metrics |
| W13–16 | Autorater calibration (Google); write your own eval post |

---

## Skip / minimize

- “50 agents with CrewAI” listicles  
- Prompt packs without graders  
- Multi-agent frameworks before ~15 solid tasks are green
