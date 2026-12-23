# ShopAssist: system design document

**Version 0.1 · 2026-12-18 · Owner: Rajesh · Status: target design. Sections marked "Decide in vX" are yours to settle with evidence during that step.**

Related: [ROADMAP.md](../ROADMAP.md) (phases and steps) · [PROGRESS.md](../PROGRESS.md) · [Programme slides](ShopAssist-Programme-Overview.pptx)

## 1. Purpose and scope

ShopAssist is the customer-support assistant of an online shop. It answers policy and product questions from company documents, looks up a customer's orders, and processes returns and refunds, safely and at production scale. It is also the capstone that teaches every skill an enterprise AI architect needs. Each component exists to teach one skill (see section 11).

**In scope:** chat for signed-in customers; knowledge Q&A; order lookup; returns and refunds; operations, security and governance.
**Out of scope:** payments processing, voice, model training or fine-tuning (only noted as a future option in section 12).

## 2. Requirements

### Functional
| ID | Requirement | Phase |
| --- | --- | --- |
| F1 | Answer questions from policy, FAQ and product documents, with citations | 2 |
| F2 | Say "I don't know" when the documents don't cover a question | 2 |
| F3 | Look up order status for the signed-in customer only | 3, 4 |
| F4 | Create a return and refund, at most once, with human approval above a set amount | 3 |
| F5 | Route each conversation to the right specialist agent | 3 |
| F6 | Recommend similar products | 1 |

### Non-functional
| ID | Requirement | Target (to confirm in the phase) | Phase |
| --- | --- | --- | --- |
| N1 | Answer quality | recall@5 and faithfulness above thresholds set in v0.8 | 2 |
| N2 | Latency | Time to first token under 1.5 s at p95 (confirm in v0.18) | 5 |
| N3 | Scale | 2,000 concurrent users | 5 |
| N4 | Security | No cross-customer data access; injection attacks blocked by the agreed threshold | 4 |
| N5 | Observability | 100% of requests traced end to end, with cost per conversation | 5 |
| N6 | Release safety | No release if the eval suite drops below baseline | 5 |
| N7 | Portability | Model provider swappable (local, vLLM, Bedrock, Azure) without app changes | 5, 6 |

## 3. Architecture

```
Customer web chat
      |
[Policy gateway]  identity, injection filters, output validation, rate limits     (Phase 4)
      |
[Agent orchestrator]  router -> triage | knowledge | refunds agents               (Phase 3)
      |                      |                        |
[RAG retriever]        [Order MCP server]      [Returns MCP server]               (Phases 2, 3)
 pgvector + BM25        read, user-scoped       write, approval, idempotency
 + reranker                  |                        |
      |                 Orders DB  <------------------+
      v
[Model serving]  Ollama (Qwen, BGE) -> vLLM on NVIDIA GPU, model router, cache   (Phases 1, 5)

Across all layers: [LLMOps] OpenTelemetry traces, Langfuse, eval gate in CI, canary (Phase 5)
Offline: [Model Lab] notebooks on tokens, embeddings, attention, decoding          (Phase 1)
```

## 4. Components and interfaces

| Component | Responsibility | Interface (final) | Tech |
| --- | --- | --- | --- |
| API service (`apps/api`) | Entry point; validation; session | `POST /chat`, `POST /ask`, `POST /embed`, `GET /similar`, `GET /health` | Node/TS |
| Policy gateway | AuthN, input tagging, injection filters, output validation, rate limits, audit | Sits in front of `/chat` | Node/TS middleware or gateway |
| Orchestrator | Runs the agent loop, routing, handoffs, budgets, state | Internal | Node/TS (own loop; framework compared in v0.12) |
| Knowledge agent | Answers from documents through the retriever | Tool: `search_docs(query)` | Node/TS |
| Triage agent | Classifies intent, asks clarifying questions | Internal | Node/TS |
| Refunds agent | Returns and refunds via MCP | MCP tools below | Node/TS |
| Order MCP server | Read-only order data, scoped to the caller | `get_order(orderId)`, `list_orders(customer)` | MCP, Streamable HTTP |
| Returns MCP server | Create returns and refunds | `create_return(orderId, items, idempotencyKey)`, `request_refund(returnId)` | MCP, Streamable HTTP |
| Ingestion worker | Parse, chunk, embed, upsert | CLI / job | Node/TS or Python |
| Retriever | Hybrid search, fusion, rerank | `search(query, k) -> chunks` | pgvector, BM25, BGE reranker |
| Model gateway | One interface to chat and embedding models; routing; cache | `generate()`, `embed()` | Ollama, then vLLM |
| Eval harness | Golden set, metrics, LLM judge, CI gate | CLI | Python |

## 5. Main request flow (Phase 4 onwards)

1. The customer sends a message with a session token.
2. The gateway verifies identity, tags the input as untrusted, and checks it against the injection filters.
3. The router agent classifies the intent and hands off to a specialist.
4. The specialist calls tools: the retriever for knowledge, or MCP servers **with the customer's own delegated token**, never a shared service account.
5. The MCP servers enforce row-level authorization (the customer's own orders only).
6. The model gateway generates the reply; the gateway validates the output (no other customer's data, no unsafe actions).
7. Every step emits an OpenTelemetry span; usage and cost are recorded.

## 6. Data model (initial)

| Table | Key fields | Phase |
| --- | --- | --- |
| `products` | id, name, description, embedding | 1 (in memory), 2 (pgvector) |
| `documents` | id, source, title, version, updated_at | 2 |
| `chunks` | id, document_id, text, metadata, embedding, tsvector | 2 |
| `customers` | id, tenant_id | 4 |
| `orders` | id, customer_id, status, items, total | 3 |
| `returns` | id, order_id, status, idempotency_key (unique), approved_by | 3 |
| `conversations` | id, customer_id, agent_trace_id | 3 |
| `audit_log` | ts, actor, action, target, decision | 4 |

## 7. Key design decisions (decide with evidence)

| Decision | Options | Decide in |
| --- | --- | --- |
| Chunking strategy and size | fixed, recursive, heading-aware; 200 to 800 tokens | v0.6, using v0.8 numbers |
| Retrieval | vector only, BM25 only, hybrid + reranker | v0.7 |
| Judge model and its bias check | same model, larger model, human labels | v0.8 |
| Agent framework | own loop, LangGraph.js, OpenAI Agents SDK | v0.12 |
| Delegated identity | OAuth token exchange, on-behalf-of, signed internal tokens | v0.16 |
| Serving engine and quantization | Ollama, vLLM; Q4, Q8, FP16 | v0.18 |
| Hosting | self-hosted GPU, Bedrock, Azure, hybrid | v0.22 |

Each decision is recorded as an ADR in `docs/adr/` (from Phase 2).

## 8. Security model (Phase 4)

- **Threats:** OWASP Top 10 for LLM Applications, especially prompt injection (direct, and indirect through reviews and tickets), sensitive data disclosure, excessive agency, and insecure output handling. Plus the **confused deputy**: an agent using its own wide permissions on behalf of a user who shouldn't have them.
- **Controls:** treat all retrieved and user content as untrusted data, never instructions; least-privilege tools; per-user delegated identity down to the MCP servers; row-level authz; human approval for money movement; output validation; audit log; red-team tests in CI.

## 9. Evaluation strategy

| Level | What | Where |
| --- | --- | --- |
| Unit and contract | Acceptance tests per step | every step |
| Retrieval | recall@k, MRR on the golden set | Phase 2 onwards |
| Generation | faithfulness, answer relevance (LLM judge checked against human labels) | Phase 2 onwards |
| Agent | task success, tool-call accuracy, steps per task | Phase 3 onwards |
| Security | attack success rate | Phase 4 onwards |
| Release | all of the above as a CI gate; canary comparison | Phase 5 onwards |

## 10. Deployment and operations (Phase 5)

Docker images; Kubernetes with the NVIDIA GPU Operator; vLLM for chat models; autoscaling on queue depth; model router (small model first, escalate on low confidence); semantic cache; OpenTelemetry GenAI semantic conventions into Langfuse or Phoenix; dashboards for latency, tokens, cost and quality; canary with automatic rollback.

## 11. Component-to-skill map

| Component | Skill it teaches |
| --- | --- |
| Model Lab | LLM internals: tokens, embeddings, attention, decoding |
| Ingestion and retriever | Chunking, vector search, hybrid retrieval, reranking |
| Eval harness | RAG and LLM evaluation |
| MCP servers | MCP protocol, tool design, side effects |
| Orchestrator and agents | Tool calling, multi-agent design, reliability |
| Policy gateway | AI security: injection, confused deputy, authz |
| Model serving | GPU serving, quantization, batching, scaling |
| LLMOps | Observability, CI evals, release safety |
| Architecture pack | Enterprise architecture, governance, cost |

## 12. Open questions and future options

- Fine-tuning a small model for intent routing: compare cost and quality against prompting (optional, after v1.0).
- Multilingual support (Hindi): a tokenizer cost check in v0.2, a retrieval quality check in Phase 2.
- Real company documents versus synthetic ones: synthetic documents are used until you choose otherwise.

## Change log
- 2026-12-18: First version (target design).
