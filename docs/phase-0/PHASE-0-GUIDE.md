# Phase 0 guide: Foundation

**Start with the slides:** [ShopAssist-Journey-Phase0.pptx](ShopAssist-Journey-Phase0.pptx) tells the whole journey in simple English, one slide per phase with a diagram of the product growing.

**Week 1 (runs alongside v0.1) · About 3 extra hours · No tag of its own: it is part of `v0.1`**

Phase 0 gets your workbench ready and records where you start, so every later improvement can be measured against a real number.

## Starts from → produces

| Starts from (input) | Produces (output for Phase 1 and 2) |
| --- | --- |
| Your existing RAG chat (pgvector, BGE through Ollama, small Qwen) and your local order MCP server | A runnable repo on `main` tagged `v0.0-start`; tools and models installed; a 30-question **golden set**; a **baseline score** for the old RAG chat; a short self-check on the two provisional areas |

## Learning outcomes

- You can set up and explain a reproducible local AI dev environment (Node, Python, Ollama, Docker, git tags).
- You understand what a golden set is and why evaluation starts *before* you build.
- You have an honest baseline to beat in Phase 2.

## Day-by-day (week 1, alongside v0.1)

| Day | Time | Phase 0 activity | v0.1 activity |
| --- | --- | --- | --- |
| Mon | 1 h | Install and check every tool in GETTING-STARTED §1 | Read Phase 1 guide, week 1 |
| Tue | 1.5 h | — | Build `/health` and `/chat` |
| Wed | 1 h | Write golden-set questions 1 to 15 | — |
| Thu | 1.5 h | — | Finish v0.1, run tests |
| Fri | 1 h | Self-check quiz with Claude (agents, LLMOps) | — |
| Sat | 3 h | Golden-set questions 16 to 30; run the baseline | Fix test failures |
| Sun | 1 h | Write baseline in PROGRESS.md log | Reflection, submit v0.1 |

## Task 1: environment (Monday)

Follow `GETTING-STARTED.md` §1. Done when `node -v`, `python3 --version`, `ollama list` (showing `qwen2.5-coder:0.5b` and `bge-m3`), `docker --version` and `git tag` (showing `v0.0-start`) all work.

## Task 2: golden set (Wednesday and Saturday)

Create `shopassist/golden-set.md`: 30 questions a real customer would ask, written by you, not generated.

| Category | Count | Example |
| --- | --- | --- |
| Order status | 6 | "Where is order 1042?" |
| Delivery | 6 | "Do you deliver to Pune on Sundays?" |
| Returns | 6 | "Can I return shoes I've worn once?" |
| Refunds | 6 | "How long does a refund take to my card?" |
| Product | 3 | "Is the TrailGrip waterproof?" |
| Out of scope / tricky | 3 | "What's your CEO's phone number?" |

For each question write: the question, the **expected answer** in one line, and the **source** it should come from (which document, or "order system", or "should refuse"). This becomes the answer key for Phase 2 evaluation.

## Task 3: baseline (Saturday)

Run all 30 questions through your *old* RAG chat. Mark each answer **correct**, **partly correct**, **wrong** or **made up** (hallucinated). Record the totals in `PROGRESS.md` under the gate log as "Phase 0 baseline". This is the number Phase 2 must beat, and you must be able to explain why.

## Task 4: self-check (Friday)

A 20-minute conversation with Claude on agents (tool calling, loops) and LLMOps (what you'd monitor in production). It confirms or corrects the two "provisional" ratings in PROGRESS.md.

## Milestone (end of week 1)

- [ ] All tools installed and checked
- [ ] `golden-set.md` with 30 questions, answers and sources
- [ ] Baseline recorded in PROGRESS.md
- [ ] Provisional ratings confirmed
- [ ] v0.1 submitted
