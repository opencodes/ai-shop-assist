# Phase 6 guide: enterprise architecture and defence

**Weeks 22 to 24 · Steps v0.22, v0.23, v1.0 · About 10 hours a week · Ends with the capstone defence**

This is where your strongest skills (enterprise architecture, distributed systems, leadership) meet everything you built. The output isn't more code; it's ShopAssist v1.0 plus an architecture pack you could hand to a CTO, and the ability to defend it.

## Starts from → produces

| Starts from (Phase 5 output) | Produces (final) |
| --- | --- |
| The production deployment, all metrics, test suites, ADRs 001 to 006, threat model, benchmark and capacity plan | **ShopAssist v1.0** (multi-tenant, provider-portable) and an **architecture pack**: reference architecture, ADRs, threat model, cost model, model cards, governance mapping (NIST AI RMF, EU AI Act), defended in a design review |

## Learning outcomes

By the defence you can:
- Design multi-tenant AI systems: isolation of data, indexes, prompts, keys and cost.
- Make build vs buy and provider decisions (self-hosted vs Bedrock vs Azure OpenAI vs others) with numbers.
- Map an AI system to governance frameworks and say what each requires in practice.
- Present and defend an architecture to a review board, and solve an unseen design problem live.

---

## Week 22 · v0.22 Multi-tenancy and provider portability

**Goal:** two retail tenants share ShopAssist without ever seeing each other's data, and a config change moves a tenant to a different model provider or region.

**Concept: tenancy touches every layer.** Tenant ID flows from the token into every query, retrieval filter, cache key, trace, and cost record. Isolation choices: shared tables with RLS, schema per tenant, or database per tenant (trade cost against blast radius and residency). The vector index needs tenant filters or separate indexes; the semantic cache must be keyed by tenant. **Data residency**: an EU tenant's data and inference stay in EU regions. **Provider switch**: your v0.18 model interface now gets a managed provider (Amazon Bedrock or Azure OpenAI) so each tenant can choose self-hosted or managed.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read the AWS SaaS Lens tenancy chapter (or Azure multi-tenant guidance); 5 lines on what applies to AI. |
| Tue | Tenant ID in tokens, DB (RLS), retrieval filters, cache keys, traces. |
| Wed | Drill: compare three isolation models on cost, blast radius, residency, ops effort. |
| Thu | Second provider in the model interface; per-tenant provider/region config. |
| Fri | Quiz: noisy neighbours, per-tenant cost attribution, residency. |
| Sat | Lab: tenant isolation tests (data, retrieval, cache, traces); run evals on both providers and compare quality, latency, cost. |
| Sun | ADR-007 "Tenancy model" and ADR-008 "Build vs buy for model serving". Reflection, submit. |

**Tests check:** tenant A can never retrieve, cache-hit or see traces of tenant B; provider switch by config passes the full suite.

## Week 23 · v0.23 Architecture pack and governance

**Goal:** a complete, reviewable architecture pack.

**Concept: governance is architecture work.** **NIST AI RMF** organises risk work into Govern, Map, Measure, Manage; you already have evidence for most of it (evals = Measure, threat model = Map, canary + audit = Manage). The **EU AI Act** classifies systems by risk; a customer-support assistant is mostly a transparency obligation (users must know they're talking to AI), but you should show how you'd decide. **Model cards** document each model's purpose, data, evals and limits.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read NIST AI RMF core (Govern/Map/Measure/Manage) and an EU AI Act summary of risk tiers and transparency duties. |
| Tue | Reference architecture document (C4 context, container and deployment views). |
| Wed | Cost model: per conversation, per tenant, at 3 scales; self-hosted vs managed break-even. |
| Thu | Model cards for each model; governance mapping table (requirement → your evidence → gap). |
| Fri | Quiz: RMF functions, AI Act tiers, what a model card must state. |
| Sat | Lab: assemble the pack (`docs/architecture-pack/`); self-review against the checklist; fix gaps. |
| Sun | Rehearse a 20-minute presentation. Reflection, submit. |

**Pack checklist:** reference architecture · ADRs 001 to 008 · threat model · benchmark + capacity plan · cost model · eval results · model cards · governance mapping · runbook (incidents, rollback, key rotation).

## Week 24 · v1.0 Capstone defence

**Goal:** pass the review board.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Freeze features; full test, eval and red-team run; tag a release candidate. |
| Tue | Demo script: 5 scenarios (answer, order lookup, refund with approval, blocked injection, tenant switch). |
| Wed | Practise answers to likely board questions (Claude provides a list). |
| Thu | Fix anything the rehearsal exposed. |
| Fri | Mock design problem (45 min, timed). |
| Sat | **Defence** (below). |
| Sun | Final reflection; update PROGRESS.md ratings; tag `v1.0` and `phase-6-gate`. |

## Capstone defence (exam)

1. **Design review (60 min):** 20-minute presentation of ShopAssist v1.0 and the pack, then 40 minutes of board questions across all six areas.
2. **Surprise design problem (45 min):** an unseen enterprise AI design (for example an internal knowledge assistant for 50,000 employees with strict access controls). Whiteboard architecture, risks, evals and cost.
3. **Pass:** every area rated 4/5 or above in PROGRESS.md. Any area below 4 gets a targeted 1-week remedial and a re-test on that area only.

## Milestones
- [ ] Week 22: multi-tenant, provider-portable
- [ ] Week 23: architecture pack complete
- [ ] Week 24: defence passed; `v1.0` tagged

## Resources
- NIST AI Risk Management Framework (AI RMF 1.0) and its Generative AI Profile
- EU AI Act official text summaries (risk tiers, Article 50 transparency)
- AWS Well-Architected SaaS Lens / Generative AI Lens; Azure multi-tenant architecture guidance
- Model Cards for Model Reporting (Mitchell et al.)
