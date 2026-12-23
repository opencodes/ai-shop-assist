# Phase 5 guide: infrastructure and LLMOps

**Weeks 18 to 21 · Steps v0.18 to v0.21 · About 10 hours a week · Ends with the Phase 5 gate**

You know containers, Kubernetes and distributed systems well (4/5). What's new is that the expensive, scarce resource is the GPU, latency is measured in tokens, and "quality" can regress without any code change. This phase takes the secured system from one laptop to a production-grade deployment.

## Starts from → produces

| Starts from (Phase 4 output) | Produces (Phase 6 input) |
| --- | --- |
| The secured system on one machine with Ollama; usage/latency logs (v0.2); eval CLI; attack suite | **A production-grade deployment**: vLLM on an NVIDIA GPU behind a model interface; Kubernetes with the GPU Operator and autoscaling; a model router and semantic cache; OpenTelemetry traces in Langfuse/Phoenix; cost per conversation; versioned prompts; an eval gate in CI; canary releases with rollback; capacity numbers |

## GPU access

You need an NVIDIA GPU for weeks 18 and 19. Options: a cloud GPU VM by the hour (an L4 or A10G-class GPU is enough for a 3B to 8B model), or a managed Kubernetes cluster with one GPU node pool that you scale to zero when not studying. Budget about 15 to 25 GPU-hours for the phase. Everything else runs locally (kind or k3d for Kubernetes without GPUs).

## Learning outcomes

By the gate you can:
- Explain LLM serving: prefill vs decode, KV cache, continuous batching, PagedAttention, quantization, and how each affects throughput and latency.
- Benchmark a model server (time to first token, tokens/s, p95 latency) and size GPUs for a load.
- Run GPU workloads on Kubernetes and autoscale on the right signal.
- Cut cost with model routing and caching, and know their quality risks.
- Trace an LLM request end to end with OpenTelemetry GenAI conventions and compute cost per conversation.
- Release prompt/model changes safely: versioning, eval gates, canaries, rollback.

---

## Week 18 · v0.18 Serving with vLLM on a GPU

**Goal:** swap Ollama for vLLM behind a model interface with no app changes, and benchmark it.

**Concept: why serving is its own discipline.** Generation has two phases: **prefill** (process the whole prompt at once, compute-bound, sets time to first token) and **decode** (one token at a time, memory-bound, sets tokens/s). The **KV cache** stores attention keys/values so earlier tokens aren't recomputed (you met K and V in v0.4); it eats GPU memory. vLLM's **PagedAttention** manages that memory in pages and **continuous batching** adds new requests mid-flight, giving several times the throughput of naive serving. **Quantization** (AWQ, GPTQ, FP8) shrinks weights to fit more model or more batch per GPU, at some quality cost you must measure with your evals.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read concept + the vLLM docs (OpenAI-compatible server) and the PagedAttention paper's introduction. |
| Tue | Model interface in `apps/api` (`ModelProvider`: chat, embed) with Ollama and OpenAI-compatible implementations. |
| Wed | Drill: estimate KV-cache memory for your model at 4k context × 16 concurrent requests. |
| Thu | Start a GPU VM; run vLLM with Qwen2.5 (7B or 3B); point ShopAssist at it via config only. |
| Fri | Quiz: prefill/decode, KV cache, batching, quantization trade-offs. |
| Sat | Lab: benchmark FP16 vs a quantized variant at 1, 8, 32 concurrent users (TTFT, tokens/s, p95); run the eval CLI on both. |
| Sun | `docs/phase-5/BENCHMARK.md` + ADR-006 "Serving and quantization". Reflection, submit. |

**Build (v0.18):** `MODEL_PROVIDER=vllm MODEL_URL=...` switches providers.
**Tests check:** the full suite passes on both providers; benchmark file present with required columns.

## Week 19 · v0.19 Kubernetes, autoscaling, router, cache

**Goal:** run ShopAssist on Kubernetes with GPU scheduling, autoscaling, a model router and a semantic cache, and survive losing the GPU node.

**Concept: scale on the signal that matters.** CPU usage says little about an LLM server; scale on **queue depth / pending requests** or KV-cache use (vLLM exposes Prometheus metrics; KEDA scales on them). The **NVIDIA GPU Operator** installs drivers, the device plugin and monitoring so pods can request `nvidia.com/gpu`. A **model router** sends easy requests to a small, cheap model and hard ones to a larger model. A **semantic cache** returns a stored answer for a near-identical question (embedding similarity above a threshold); dangerous for user-specific answers, so cache only public knowledge answers.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read GPU Operator docs and KEDA's Prometheus scaler. |
| Tue | Helm chart or manifests for api, agents, MCP servers, Postgres, vLLM. |
| Wed | Drill: decide the router rule (by agent, by question type, or by a classifier) and the cache threshold, with reasons. |
| Thu | Deploy; KEDA autoscaling on vLLM queue depth; router and semantic cache (Redis or pgvector). |
| Fri | Quiz: GPU scheduling, scaling signals, cache safety, router quality risk. |
| Sat | Lab: load test (k6) to your target; chaos test: delete the GPU node, measure recovery and what users saw. |
| Sun | Reflection with load and chaos numbers; submit. |

**Tests check:** load test passes its latency/error thresholds; recovery after GPU node loss; cache never serves user-specific answers.

## Week 20 · v0.20 Observability and cost

**Goal:** every request has an end-to-end trace, and you know the cost of each conversation.

**Concept: trace the reasoning, not just the HTTP.** OpenTelemetry's **GenAI semantic conventions** define span attributes for model calls (model, tokens in/out, temperature) and agent/tool steps. A trace for one question shows gateway → router → agent → retrieval → MCP tool → model, with tokens and latency per span. Langfuse or Phoenix adds prompt views, scoring and cost. Cost per conversation = Σ tokens × price (or GPU-seconds × GPU price for self-hosting).

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read the OpenTelemetry GenAI semantic conventions and Langfuse's OpenTelemetry integration. |
| Tue | OTel SDK in api and agents; propagate context to MCP servers. |
| Wed | Drill: compute cost per conversation by hand for one trace (hosted price vs your GPU cost). |
| Thu | Export to Langfuse/Phoenix; dashboards: latency, tokens, cost, error rate, guardrail blocks. |
| Fri | Quiz: spans and attributes, sampling, PII in traces. |
| Sat | Lab: find your slowest and most expensive conversation types from traces; fix one. |
| Sun | Reflection; submit. |

**Tests check:** every request in a test run produces a complete trace (all expected spans); cost attributes present.

## Week 21 · v0.21 LLMOps release discipline

**Goal:** a quality drop fails CI, and a bad release rolls back by itself.

**Concept: prompts and models are deployable artefacts.** Version prompts and model config in git (or a prompt registry) with IDs logged in traces. CI runs unit + acceptance tests, the eval CLI against the golden set, and the attack suite, and blocks the merge if quality drops beyond a threshold. Releases go out as a **canary** (5% of traffic), compared on live metrics and online eval scores, then promoted or rolled back automatically (Argo Rollouts or Flagger).

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read concept + Argo Rollouts analysis docs. |
| Tue | Prompt/config versioning; version IDs in traces. |
| Wed | Drill: set thresholds (faithfulness, task success, attack pass rate, p95) and justify them. |
| Thu | CI eval gate (GitHub Actions); canary with automated analysis and rollback. |
| Fri | Quiz: offline vs online eval, canary metrics, rollback triggers. |
| Sat | Lab: ship a deliberately worse prompt: CI must fail it. Ship a subtly bad one past CI: the canary must roll it back. |
| Sun | Prepare for the gate; reflection, submit. |

**Tests check:** a planted quality drop fails CI; a bad canary rolls back automatically.

---

## Phase 5 gate (exam)

1. **All tests** v0.1 to v0.21 pass in CI.
2. **Capacity and cost plan (written, then defended in 30 min):** serve **2,000 concurrent users** with p95 under a target. Show GPU count and type, batching assumptions from your benchmark, autoscaling, router/cache savings, monthly cost, and failure modes.
3. **Targets:** AI infra 4/5, LLMOps 4/5. Tag `phase-5-gate`.

## Milestones
- [ ] Week 18: vLLM swap + benchmark
- [ ] Week 19: on Kubernetes with autoscaling; chaos test passed
- [ ] Week 20: end-to-end traces + cost per conversation
- [ ] Week 21: eval gate + canary rollback
- [ ] Optional: NVIDIA certification (see ROADMAP §5)

## Resources
- vLLM docs; "Efficient Memory Management for LLM Serving with PagedAttention" (Kwon et al.)
- NVIDIA GPU Operator docs; KEDA docs
- OpenTelemetry GenAI semantic conventions; Langfuse / Arize Phoenix docs
- Chip Huyen, *AI Engineering*, inference optimisation chapter
