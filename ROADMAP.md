# ShopAssist roadmap: the source of truth

This file fixes the whole plan: the final product, every phase, and every step. Later guides, problem statements and reviews must follow it. If the plan ever changes, it changes here first, with a dated note in the change log at the bottom.

Online version with diagrams: https://claude.ai/artifact/K89EnrjgLbBdrEKWyWiJ9T · Progress: [PROGRESS.md](PROGRESS.md) · Index: [GETTING-STARTED.md](GETTING-STARTED.md)

## 1. The final product: ShopAssist v1.0

ShopAssist is a secure, multi-agent customer-support system for an online shop. By week 24 it can:

- **Answer policy and product questions** from company documents (delivery, returns, warranty), with citations, and say "I don't know" when the documents don't cover it.
- **Look up orders** for the signed-in customer only, never another customer's.
- **Process returns and refunds** with idempotency, so a refund never runs twice, and with human approval above a limit.
- **Route each conversation** to the right specialist agent: triage, knowledge or refunds.
- **Resist attacks**: prompt injection hidden in reviews or tickets, data-leak attempts, and confused-deputy tool misuse.
- **Run in production**: local GPU serving, autoscaling on Kubernetes, model routing and caching, traced end to end, with an evaluation gate in CI and canary releases.
- **Pass an enterprise review**: architecture decision records, threat model, cost model, model cards, and mapping to NIST AI RMF and the EU AI Act.

### Architecture (top to bottom)

| Layer | Component | Built in |
| --- | --- | --- |
| Client | Customer web chat | Phase 3 (simple UI) |
| Edge | **Policy gateway**: user identity, injection filters, output validation, rate limits | Phase 4 (v0.14 to v0.17) |
| Orchestration | **Agent orchestrator** (Node/TS): router, triage, knowledge and refunds agents | Phase 3 (v0.10 to v0.13) |
| Knowledge | **RAG retriever**: ingestion, chunking, hybrid search (pgvector + BM25), reranker | Phase 2 (v0.6 to v0.9) |
| Tools | **Order MCP server** (read, user-scoped) and **Returns MCP server** (write, with approval) | Phase 3 (v0.11 to v0.13) |
| Models | **Model serving**: Ollama now; vLLM on an NVIDIA GPU, model router, semantic cache later | Phase 1, then Phase 5 (v0.18 to v0.19) |
| Operations | **LLMOps**: OpenTelemetry traces, Langfuse, golden-set eval gate in CI, canary | Phase 2 evals, Phase 5 (v0.20 to v0.21) |
| Learning | **Model Lab** (offline notebooks): tokens, embeddings, attention, decoding | Phase 1 (v0.2 to v0.5) |

### Stack

TypeScript/Node for the service, agents and MCP servers. Python for the labs, evaluation and serving. PostgreSQL + pgvector, Ollama (Qwen for chat, BGE for embeddings), later vLLM, Kubernetes with the NVIDIA GPU Operator, OpenTelemetry and Langfuse.

## 2. Rules that never change

1. One increment per week. Each runs end to end, passes its acceptance tests, and is tagged `v0.x` on the single branch `main`.
2. Claude writes the tests and the problem statement **before** the step starts. Rajesh writes the code.
3. Each step gets a review, scoped to the current phase only, plus a gap checklist. A step closes when the gaps are fixed and the review questions are answered.
4. Earlier tests keep running, so nothing silently breaks.
5. A phase ends with a mastery gate. There is no next phase until the gate is passed. A failed gate repeats the weakest week, not the whole phase.
6. Every phase has a learning plan (`docs/phase-N/PHASE-N-GUIDE.md`) and teaching slides (`docs/phase-N/PhaseN-*.pptx`), written up front. `submissions/phase-N/v0.x/` (PROBLEM.md plus reflection.md) and tests are produced when the phase starts.
7. Budget: about 10 hours a week (1 to 1.5 h on weekdays, 3 to 4 h at weekends).

## 3. How the phases hand over: input, build, output

Each phase starts from what the previous one produced. Nothing is thrown away: the same service grows from one endpoint into the full system.

| Phase | Starts from (input) | Builds | Produces (output, the next phase's input) |
| --- | --- | --- | --- |
| 0 Foundation | Your existing RAG chat and order MCP server; tools installed | Repo, git tags, 30-question golden set, baseline score | An empty, runnable repo + golden set + baseline number |
| 1 LLM internals | Phase 0 repo and golden set | `/chat` with usage and decoding options, `/embed`, `/similar`; labs: BPE, vectors, attention, sampler | **A working Node/TS API that talks to Qwen and BGE, with token metering and controlled decoding.** You understand what the model does and doesn't do |
| 2 RAG | Phase 1 API (`/chat`, `/embed`, usage logging), golden set, cosine knowledge | Ingestion to pgvector, hybrid retrieval + reranker, `/ask` with citations, eval harness | **A grounded Q&A service (`/ask`) with measured quality** (recall@k, faithfulness) and an eval CLI that catches regressions |
| 3 Agents and MCP | Phase 2 `/ask` (becomes the knowledge agent's tool), eval harness, your existing order MCP server | Agent loop, hardened Order MCP, new Returns MCP, router + 3 agents, approvals, idempotency, web chat | **A multi-agent assistant** that answers, looks up orders and processes refunds through MCP, with agent evals |
| 4 Security | Phase 3 agents and MCP servers (currently trusting every input and using one service identity) | Threat model, attack suite, guardrails, per-user identity to MCP, row-level authz, red team in CI | **The same assistant, now safe for real customers**: injection-resistant, user-scoped, audited |
| 5 Infra and LLMOps | Phase 4 secured system running on one machine with Ollama | vLLM on GPU, Kubernetes, autoscaling, model router, cache, OpenTelemetry + Langfuse, eval gate in CI, canary | **A production-grade deployment** with capacity numbers, traces, cost per conversation and safe releases |
| 6 Enterprise | Phase 5 production system plus all metrics, test suites and decisions so far | Multi-tenancy, provider switch, ADRs, threat and cost models, governance mapping | **ShopAssist v1.0 + architecture pack**, defended in a design review |

### What carries forward, component by component

| Component | Born in | Grows in | Final form |
| --- | --- | --- | --- |
| `apps/api` service | v0.1 | `/ask` (P2), agent entry point (P3), behind the gateway (P4), containerised (P5), multi-tenant (P6) | API of ShopAssist v1.0 |
| Usage and latency logging | v0.2 | Becomes OpenTelemetry traces (P5) | Cost per conversation dashboard |
| Embeddings and cosine | v0.3 | pgvector + hybrid search (P2) | RAG retriever |
| Decoding options | v0.5 | Per-agent settings (P3), model router (P5) | Policy-driven model config |
| Golden set | P0 | 100 questions + eval harness (P2), agent scenarios (P3), attack cases (P4), CI gate (P5) | Release quality gate |
| Order MCP server | before P0 | Hardened (P3), user-scoped (P4) | Read tool with row-level authz |
| Acceptance tests | v0.1 | Every step adds tests; none are deleted | Full regression suite in CI |

## 4. Phases and steps

### Phase 0 · Foundation (folded into week 1)
Repo, tools, models, and a golden set of 30 real support questions written by you. Baseline: run the old RAG chat against the golden set and record its score.

### Phase 1 · How LLMs really work (weeks 1 to 5) · status: ready
| Step | Wk | You build | It teaches | Tests check |
| --- | --- | --- | --- | --- |
| v0.1 | 1 | Node/TS service: `GET /health`, `POST /chat` to Qwen via Ollama | A model is an API | Health, replies depend on the question, 400 on bad input |
| v0.2 | 2 | `usage` and `latencyMs` on every reply; `lab/bpe.py` | Tokens, context, cost | Counts add up; longer prompts cost more; BPE round-trips |
| v0.3 | 3 | `POST /embed`, `GET /similar` with your own cosine; `lab/vectors.py` | Embeddings, cosine | Deterministic vectors; meaning beats spelling; correct neighbours |
| v0.4 | 4 | `lab/attention.py` (NumPy) | Attention, causal mask | Matches the reference; no look-ahead |
| v0.5 | 5 | `options` (temperature, topP, topK, seed) on `/chat`; `lab/sampler.py` | Decoding, hallucination | Seeded repeatability, variety, validation |
**Gate:** 20-minute no-notes oral (a prompt's journey), all tests pass. Targets: LLM internals 3, maths 3.

### Phase 2 · RAG you can defend (weeks 6 to 9)
| Step | Wk | You build | It teaches | Tests check |
| --- | --- | --- | --- | --- |
| v0.6 | 6 | Ingestion worker: documents to chunks (fixed, recursive, heading-aware) to pgvector, with metadata | Parsing, chunking | Every document is indexed; chunk size limits are respected; metadata is present |
| v0.7 | 7 | `POST /ask`: pgvector HNSW + BM25, reciprocal rank fusion, BGE reranker | Retrieval, hybrid search, reranking | recall@5 above a set floor on the golden set |
| v0.8 | 8 | Eval harness CLI: 100-question golden set; recall@k, MRR, faithfulness, relevance; LLM judge checked against your labels | RAG evaluation | A planted regression is caught |
| v0.9 | 9 | Citations, "I don't know" answers, query rewriting, re-indexing | Grounding, faithfulness | Every answer cites a source; out-of-scope questions are refused |
**Gate:** diagnose a broken RAG system from its metrics alone; beat the Phase 0 baseline by a margin you can explain. Targets: RAG pipeline 4, RAG evaluation 4.

### Phase 3 · Agents, multi-agent and MCP (weeks 10 to 13)
| Step | Wk | You build | It teaches | Tests check |
| --- | --- | --- | --- | --- |
| v0.10 | 10 | One agent, one tool (order lookup as a local function), loop written by hand; structured output, retries, budgets | Tool calling, the agent loop | Correct tool calls; loop limits hold |
| v0.11 | 11 | Order MCP server (hardened: schemas, errors, pagination, Streamable HTTP); new Returns MCP server with write tools | MCP protocol, tool design | MCP conformance; tool errors handled |
| v0.12 | 12 | Router plus triage, knowledge and refunds agents; handoffs; shared state; compare with a framework (LangGraph.js or OpenAI Agents SDK); simple web chat | Multi-agent design | Right agent per scenario; state is carried across handoffs |
| v0.13 | 13 | Idempotency keys; human approval for refunds; agent evals (task success, tool accuracy, steps) | Agent reliability | A refund can't run twice or without approval |
**Gate:** design and build a warranty-claims agent in one weekend. Targets: agents 3 (4 by Phase 6), MCP 4.

### Phase 4 · AI security (weeks 14 to 17)
| Step | Wk | You build | It teaches | Tests check |
| --- | --- | --- | --- | --- |
| v0.14 | 14 | Threat model (STRIDE + OWASP Top 10 for LLM Applications); attack test suite, expected to fail | AI threat modelling | The suite runs and the failures are documented |
| v0.15 | 15 | Guardrail layer: untrusted-content tagging, privilege separation, output validation | Prompt-injection defence | Planted injections in reviews and tickets are blocked |
| v0.16 | 16 | User login; agents call MCP with the user's identity (OAuth token exchange / on-behalf-of); row-level authz in tools | Confused deputy, least privilege | Customer A can never see or refund customer B's order |
| v0.17 | 17 | Automated red-team run (garak or promptfoo) in CI; audit logging | Continuous security testing | The red-team score meets its threshold; the audit trail is complete |
**Gate:** respond as the architect to a written attack scenario. Target: security for AI 4.

### Phase 5 · Infrastructure and LLMOps (weeks 18 to 21)
| Step | Wk | You build | It teaches | Tests check |
| --- | --- | --- | --- | --- |
| v0.18 | 18 | vLLM on an NVIDIA GPU behind a model interface; quantization comparison; tokens/s and time to first token | Serving, KV cache, batching | Swapping the provider changes no app code; the benchmark is recorded |
| v0.19 | 19 | Kubernetes + NVIDIA GPU Operator; autoscaling on queue depth; model router; semantic cache | Scaling, cost control | Load test passes; chaos test (GPU node lost) recovers |
| v0.20 | 20 | OpenTelemetry GenAI traces into Langfuse or Phoenix; cost per conversation; dashboards | LLM observability | Every request has an end-to-end trace |
| v0.21 | 21 | Prompts and config versioned; eval gate in CI; canary release with rollback | LLMOps release discipline | A quality drop fails CI; a bad canary rolls back |
**Gate:** capacity and cost plan for 2,000 concurrent users. Targets: AI infra 4, LLMOps 4.

### Phase 6 · Enterprise architecture and defence (weeks 22 to 24)
| Step | Wk | You build | It teaches | Check |
| --- | --- | --- | --- | --- |
| v0.22 | 22 | Multi-tenancy, data residency, provider switch (Bedrock / Azure / self-hosted) | Enterprise design, build vs buy | Tenant isolation tests |
| v0.23 | 23 | Architecture pack: ADRs, threat model, cost model, model cards, NIST AI RMF and EU AI Act mapping | Governance | Review checklist complete |
| v1.0 | 24 | Capstone defence: 60-minute design review plus a surprise design problem | Defending as an architect | Pass the review board |
**Gate:** every area at 4/5 or above.

## 5. Certifications (optional, along the way)
- After week 9: NVIDIA-Certified Associate, Generative AI LLMs (NCA-GENL)
- After week 21: NVIDIA-Certified Professional, Agentic AI (NCP-AAI); optionally Generative AI LLMs (NCP-GENL)
- If your work runs on a cloud: AWS Certified Generative AI Developer, Professional (AIP-C01), or Microsoft Azure AI Apps and Agents Developer (AI-103)

## Change log
- 2026-12-18: Roadmap created. Phase 1 material released.
- 2026-12-23: Full learning and development plans written for all phases (0 to 6), consistent with the step tables above. Phase 1 guide gained day-by-day tables, gate scoring and milestones. Rule 6 updated: guides up front; problem statements, slides and tests still per phase.
- 2026-12-23: Teaching slides for every phase (1 to 6) written up front in one style modelled on the reference deck in inspiration/; Phase 0 journey and programme overview slides restyled to match. Rule 6 updated.
