# Phase 2 guide: RAG you can defend

**Weeks 6 to 9 · Steps v0.6 to v0.9 · About 10 hours a week · Ends with the Phase 2 gate**

In your assessment you said you'd built a RAG chat but couldn't explain its chunking or how good it was. Phase 2 fixes that: you rebuild retrieval-augmented generation by hand, and every design choice is backed by a number from your own evaluation.

## Starts from → produces

| Starts from (Phase 1 output) | Produces (Phase 3 input) |
| --- | --- |
| The Node/TS API with `/chat` (usage, decoding options) and `/embed`; your own cosine function; the 30-question golden set and the Phase 0 baseline | **`POST /ask`**: grounded answers with citations and "I don't know"; a pgvector + BM25 index with a reranker; an **eval CLI** with a 100-question golden set that catches regressions; ADRs for chunking and retrieval |

## Learning outcomes

By the gate you can:
- Explain and compare fixed, recursive and structure-aware chunking, and pick a size with evidence.
- Explain vector search (HNSW), keyword search (BM25), hybrid fusion (RRF) and reranking, and when each wins.
- Measure retrieval (recall@k, MRR) and generation (faithfulness, answer relevance), and know the limits of an LLM judge.
- Design a RAG system that says "I don't know" instead of making things up.

## Phase project

ShopAssist's knowledge service: about 20 synthetic company documents (delivery, returns, refunds, warranty, product care, FAQ). You write them in week 6 (or adapt real public policies with your own wording), ingest them, and answer the golden-set questions with citations.

## Weekly rhythm

Same as Phase 1: Mon concept, Tue build, Wed theory drill or paper, Thu build and verify, Fri quiz, Sat lab block (3 h), Sun reflect and submit.

---

## Week 6 · v0.6 Ingestion and chunking

**Goal:** turn documents into searchable chunks in PostgreSQL + pgvector, with metadata, using three chunking strategies you can switch between.

**Concept: why chunking decides RAG quality.** The model can only use what retrieval hands it, and retrieval can only find what chunking created. Too large a chunk mixes several topics and dilutes its embedding; too small loses the context needed to answer. Three strategies:
- **Fixed size** (for example 300 tokens with 50 overlap): simple, but cuts mid-sentence.
- **Recursive**: split by paragraphs, then sentences, until under a size limit. Keeps sentences whole.
- **Structure-aware**: split on headings, so each chunk is one section. Best for policies and FAQs.
Every chunk keeps **metadata**: source document, section title, version, updated date. Metadata enables citations, filtering and re-indexing.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read: concept above + pgvector README (indexes, distance operators). Write 5 lines. |
| Tue | Write the 20 documents in `shopassist/data/docs/` (Markdown, with headings). Add Postgres + pgvector to Docker Compose. |
| Wed | Drill: count tokens in your documents with your v0.2 tokenizer knowledge; estimate chunks per strategy by hand. |
| Thu | Build the ingestion worker: parse → chunk (3 strategies, chosen by flag) → embed with BGE → upsert into `chunks`. |
| Fri | Quiz: chunking trade-offs, overlap, metadata, idempotent re-ingestion. |
| Sat | Lab: ingest with all three strategies into three tables; inspect 10 chunks of each by eye; note which questions each would struggle with. |
| Sun | ADR-001 draft "Chunking strategy" (decision deferred until v0.8 numbers). Reflection, submit. |

**Build (v0.6):** `npm run ingest -- --strategy=heading --max-tokens=400` loads every document, writes `documents` and `chunks` (text, metadata, embedding, tsvector), and is idempotent: running it twice leaves the same rows.
**Run it:** `docker compose up -d db` · `npm run ingest -- --strategy=recursive` · `psql ... -c "select count(*), avg(length(text)) from chunks"`
**Tests check:** every document indexed; no chunk over the size limit; metadata present; re-running doesn't duplicate.
**Resources:** pgvector README; Chip Huyen, *AI Engineering*, RAG chapter.

## Week 7 · v0.7 Retrieval: hybrid search and reranking

**Goal:** `POST /ask` retrieves the best chunks with vector search, keyword search, fusion and a reranker, then answers from them.

**Concept: two kinds of search, and a second opinion.**
- **Vector search** finds meaning ("send back" ≈ "return"). pgvector's **HNSW** index makes it fast by searching a graph of neighbours instead of every row, trading a little accuracy for speed.
- **BM25 keyword search** (Postgres full-text) finds exact terms: order numbers, product names, "COD". Vectors are weak at these.
- **Reciprocal rank fusion (RRF)** merges both lists: each chunk scores Σ 1/(k + rank). No score calibration needed.
- A **reranker** (a cross-encoder such as BGE-reranker) reads the question and each candidate together and re-orders the top 20 to 30. Slower but much more precise.
- **Query rewriting**: turn "and for shoes?" into a full question using the conversation.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read concept; skim the HNSW idea (layers of neighbour graphs). |
| Tue | Vector search with HNSW index; `/ask` returns top-k chunks only (no generation yet). |
| Wed | Drill: compute RRF by hand for two ranked lists of 5. |
| Thu | Add BM25 (tsvector + `ts_rank`), RRF fusion, then the reranker. Add generation: prompt = question + top chunks. |
| Fri | Quiz: when BM25 beats vectors, HNSW parameters, why rerank only the top N. |
| Sat | Lab: for 15 golden questions, compare vector-only, BM25-only, hybrid, hybrid+rerank. Note recall@5 by hand. |
| Sun | ADR-002 draft "Retrieval design". Reflection, submit. |

**Build (v0.7):** `POST /ask {question}` → `{answer, chunks:[{id, source, score}]}`; retrieval mode selectable for experiments.
**Run it:** `curl -s -X POST localhost:3000/ask -H 'content-type: application/json' -d '{"question":"How long do refunds take?"}'`
**Tests check:** recall@5 on the golden set above a floor; exact-term questions (order IDs, product names) found; response includes sources.

## Week 8 · v0.8 Evaluation harness

**Goal:** a CLI that scores your RAG system automatically, so every later change is measured, not guessed.

**Concept: measure retrieval and generation separately.**
- **Retrieval:** recall@k (did the right chunk appear in the top k?), MRR (how high was the first right chunk?).
- **Generation:** **faithfulness** (is every claim supported by the retrieved chunks?) and **answer relevance** (does it answer the question?).
- An **LLM judge** scores faithfulness and relevance at scale, but judges have biases (favouring long answers, their own style, the first option). So you **calibrate**: label 30 answers yourself and measure how often the judge agrees.
- Grow the golden set to **100** questions, including hard ones: multi-part, ambiguous, out of scope.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read concept + Hamel Husain's writing on LLM evals; write 5 lines. |
| Tue | Golden set to 100 questions with expected sources (`golden-set.jsonl`). |
| Wed | Drill: compute recall@3 and MRR by hand for 5 questions. |
| Thu | Build `eval` CLI (Python): retrieval metrics + judge-based faithfulness/relevance; output a table and a JSON report. |
| Fri | Quiz: metric definitions, judge bias, why a fixed golden set can be gamed. |
| Sat | Lab: label 30 answers yourself; compute judge agreement. Run all three chunking strategies and both retrieval modes; finish ADR-001 and ADR-002 with numbers. |
| Sun | Reflection with your results table; submit. |

**Build (v0.8):** `python -m eval run --config eval.yaml` → report with recall@5, MRR, faithfulness, relevance, per category.
**Tests check:** metrics computed correctly on a fixture; a **planted regression** (a deliberately broken retriever) is caught and the CLI exits non-zero.

## Week 9 · v0.9 Grounding and hardening

**Goal:** answers that cite sources, refuse when unsupported, and stay fresh when documents change.

**Concept: making the model stay inside the evidence.** Instruct the model to answer only from the provided chunks and cite them by ID; validate the citations in code (each must be a retrieved chunk); return "I don't know" when retrieval confidence is low or no chunk supports the answer. Re-index changed documents by version so old answers don't linger.

**Day by day**
| Day | Activity |
| --- | --- |
| Mon | Read concept; study 5 of your wrong answers from v0.8 and classify the failure (retrieval vs generation). |
| Tue | Citations in the answer format; validate in code. |
| Wed | Drill: design a confidence threshold from your v0.8 score distribution. |
| Thu | "I don't know" path; query rewriting for follow-ups; versioned re-indexing. |
| Fri | Quiz: grounding techniques, refusal trade-offs (too many refusals is also a failure). |
| Sat | Lab: full eval run; compare with the Phase 0 baseline; write a one-page results summary. |
| Sun | Prepare for the gate; reflection, submit. |

**Build (v0.9):** `/ask` returns `{answer, citations:[...]}` or `{answer:"I don't know...", reason}`.
**Tests check:** every answer cites a retrieved source; out-of-scope golden questions are refused; an updated document's new content is served after re-index.

---

## Phase 2 gate (exam)

1. **All tests** v0.1 to v0.9 pass; review gaps closed.
2. **Diagnosis exam (45 min):** Claude gives you the metrics and sample outputs of a broken RAG system. You say what is wrong (chunking, retrieval, reranking, prompt, or data) and how you'd prove it.
3. **Results defence (15 min):** walk through your before/after numbers versus the Phase 0 baseline and your two ADRs.
4. **Targets:** RAG pipeline 4/5, RAG evaluation 4/5. Tag `phase-2-gate`.

## Milestones

- [ ] Week 6: 20 documents ingested three ways
- [ ] Week 7: hybrid + rerank `/ask` working
- [ ] Week 8: eval CLI, 100 questions, judge calibrated, ADR-001/002 decided
- [ ] Week 9: citations and refusal; baseline beaten
- [ ] Optional: NVIDIA NCA-GENL exam

## Resources
- pgvector README; PostgreSQL full-text search docs
- Chip Huyen, *AI Engineering* (O'Reilly), RAG and evaluation chapters
- Hamel Husain, posts on LLM evals; the Ragas docs for metric definitions (read, don't import)
