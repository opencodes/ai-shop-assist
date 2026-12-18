# Phase 1 guide: How LLMs really work

**Weeks 1 to 5 · Steps v0.1 to v0.5 · About 10 hours a week**

This guide is everything you need for Phase 1, without the slides. Read it once now, then come back to the section for each week.

## What Phase 1 is about

Your assessment showed one key misconception: that the model "searches" for answers. It doesn't. An LLM:

1. splits text into **tokens** (pieces of words) and turns each one into a number,
2. turns each token into a vector, an **embedding**, that captures meaning,
3. mixes those vectors with **attention**, so each token takes meaning from the others,
4. outputs a probability for every possible next token, and **decoding** picks one. Then it repeats.

Nothing is looked up. Facts come from patterns stored in the model's weights during training, which is why it can sound sure and still be wrong. Retrieval (RAG, Phase 2) is something *you* build around the model.

In Phase 1 you learn each of those four ideas by building one small piece of ShopAssist per week, plus a short Python lab.

## By the end you can

- Count tokens and reason about context windows and cost
- Explain embeddings and compute cosine similarity by hand
- Write attention from scratch
- Predict how temperature, top-k and top-p change output
- Explain hallucination as confident next-token prediction

## The map: what goes where

```
ai_learning/
  docs/phase-1/PHASE-1-GUIDE.md        <- this guide
  docs/phase-1/Phase1-...pptx          <- the same content as slides
  submissions/phase-1/v0.x/PROBLEM.md  <- exact requirements for each step
  submissions/phase-1/v0.x/reflection.md  <- you fill this in after each step
  shopassist/apps/api/                 <- your Node/TypeScript service
  shopassist/lab/                      <- your Python lab files
  shopassist/shopassist-phase1-tests/  <- the tests that decide "done"
```

## How every step works

1. Read this guide's section for the week.
2. Read the step's `PROBLEM.md`. It is the contract: requirements, constraints and tests.
3. Run the tests **before** coding. They should fail: `npm run verify -- v0.x` (inside `shopassist/shopassist-phase1-tests`).
4. Build. Write the code yourself; ask Claude to explain, not to write.
5. Run the tests until they pass. Each run also re-checks the earlier steps.
6. Commit, then tag: `git tag -a v0.x -m "v0.x passes"`.
7. Fill in `reflection.md` and tell Claude "v0.x is ready for review".
8. Fix what the review finds and answer its questions. Then the step is closed.

First-time setup (Node, Python, Ollama, models) is in `GETTING-STARTED.md` at the top of the folder.

## Your week

| Day | Time | What |
| --- | --- | --- |
| Mon | 1 h | Read the concept below; write 5 lines in your own words |
| Tue | 1.5 h | Start building the step |
| Wed | 1 h | Maths drill (see the table at the end) |
| Thu | 1.5 h | Finish the step; run the tests |
| Fri | 1 h | Quiz with Claude: 10 questions, one at a time |
| Sat | 3 h | Python lab, then fixes |
| Sun | 1 h | Reflection, then submit for review |

---

## Week 1 · v0.1 Hello service

**Concept: a model is just an API.** You send text over HTTP to Ollama; Ollama runs Qwen on your machine and sends back generated text. There is no database or search behind it. Look closely at the raw JSON that goes out and comes back, because every later phase builds on this exchange.

**Build:** a Node/TS service in `shopassist/apps/api` with `GET /health` and `POST /chat`, which forwards the message to Ollama's `/api/chat` and returns `{ reply, model }`. Bad input returns 400; Ollama down returns 502. Use `fetch` and no LLM SDKs.

**Also this week (Phase 0):** write 30 realistic customer questions in `shopassist/golden-set.md` (orders, delivery, returns, refunds). They become your test set in Phase 2.

**Details:** `submissions/phase-1/v0.1/PROBLEM.md` · **Tests:** `npm run verify -- v0.1`

## Week 2 · v0.2 Token meter

**Concept: tokens.** Models read tokens, not words. A tokenizer (usually byte-pair encoding) starts from characters and repeatedly merges the most frequent neighbouring pair, so common words become one token and rare words split into pieces. Three things follow from this:
- **Context window:** prompt plus reply must fit in a fixed number of tokens.
- **Cost and speed:** you pay and wait per token. The prompt is processed in parallel; the reply is generated one token at a time.
- **Language:** Hindi, code and JSON often take more tokens per word than English.

**Build:** add `usage { promptTokens, completionTokens, totalTokens }` and `latencyMs` to every `/chat` reply, using Ollama's real counts.
**Lab:** `shopassist/lab/bpe.py`, a tiny BPE tokenizer with `train`, `encode` and `decode`.

**Details:** `submissions/phase-1/v0.2/PROBLEM.md` · **Tests:** `npm run verify -- v0.2`

## Week 3 · v0.3 Embeddings

**Concept: meaning as a point in space.** An embedding model (BGE) turns text into a long list of numbers, often 1,024. Texts used in similar ways end up pointing in similar directions. You compare two vectors with cosine similarity:

```
cos(a, b) = (a · b) / (|a| × |b|)
```

A result of 1 means the same direction, 0 means unrelated, and -1 means opposite. Only direction counts, not length. That's why "return my shoes" sits near "send back an item" even though they share no words. Chat models (Qwen) generate text; embedding models (BGE) are trained for this comparison.

**Build:** `POST /embed` returns a vector; `GET /similar?productId=&k=` ranks the 20 catalogue products with **your own** cosine function.
**Lab:** `shopassist/lab/vectors.py`, with `dot`, `norm` and `cosine` in plain Python.

**Details:** `submissions/phase-1/v0.3/PROBLEM.md` · **Tests:** `npm run verify -- v0.3`

## Week 4 · v0.4 Attention (lab only)

**Concept: attention.** In "The parcel was late because **it** got lost", the model must work out that "it" means "parcel". Attention does this. Each token makes three vectors:
- **Query:** what this token is looking for
- **Key:** what each token offers
- **Value:** the information it passes on

```
Attention(Q, K, V) = softmax(Q Kᵀ / √d) · V
```

Query-key scores say how much each token should listen to the others, softmax turns those scores into weights that sum to 1, and the output is a weighted mix of the values. A **causal mask** stops a token from seeing later tokens, which is what makes next-token prediction possible. A transformer is this step repeated across many heads and layers.

**Lab:** `shopassist/lab/attention.py`, with `softmax`, `causal_mask` and `attention` in NumPy. Then watch Karpathy's "Let's build GPT" up to self-attention and compare it with your code.

**Details:** `submissions/phase-1/v0.4/PROBLEM.md` · **Tests:** `npm run verify -- v0.4`

## Week 5 · v0.5 Decoding

**Concept: probabilities, then a choice.** At each step the model gives every possible next token a probability. For "Your order will arrive ___", that might be "tomorrow" 46%, "soon" 22%, "on" 14%, and so on. Decoding picks one:
- **Greedy (temperature 0):** always the top token. Repeatable, but can be dull or loop.
- **Temperature:** below 1 sharpens the odds; above 1 flattens them, giving more variety and more risk.
- **Top-k / top-p:** cut the unlikely tail first, keeping either the k best tokens or the smallest set adding up to p.
- **Seed:** fixes the random draw, so the same settings give the same output.

**Hallucination** is a fluent, likely-sounding sequence with nothing true behind it. Grounding the model in retrieved documents (Phase 2) reduces it.

**Build:** `/chat` accepts `options { temperature, topP, topK, seed }`, validates them and echoes them back.
**Lab:** `shopassist/lab/sampler.py`, with greedy, temperature, top-k, top-p and seeded sampling.

**Details:** `submissions/phase-1/v0.5/PROBLEM.md` · **Tests:** `npm run verify -- v0.5`

---

## Maths track (Wednesdays): from 2/5 to 3/5

| Week | Topic | Drill |
| --- | --- | --- |
| 1 | Vectors | Add, scale and measure the length of 2-D and 3-D vectors by hand |
| 2 | Logs and probability | Why models use log-probabilities; turn probabilities into logs and back |
| 3 | Dot product | Cosine by hand for three pairs of 3-number vectors |
| 4 | Matrices and softmax | Multiply a 2×3 by a 3×2 matrix; softmax three numbers by hand |
| 5 | Sampling | Expected value; why a seed repeats a random draw |

Suggested: 3Blue1Brown, "Essence of linear algebra", chapters 1 to 4 and 9.

## Phase 1 gate

You move to Phase 2 only when:
- all tests up to v0.5 pass, and every review gap is closed,
- you pass a 20-minute oral exam with no notes: walk "Where is my parcel?" from text to tokens, embeddings, attention and a sampled reply, predict what temperature 0 and 1.5 do, and explain in two sentences why the model doesn't search,
- your ratings reach **LLM internals 3/5** (from 1) and **maths 3/5** (from 2).

Tag the commit you defend as `phase-1-gate`.

## Resources

- Andrej Karpathy: "Let's build GPT: from scratch" and "Let's build the GPT tokenizer" (YouTube)
- 3Blue1Brown: neural networks series, chapters on transformers and attention
- Ollama API docs: `/api/chat` and `/api/embed`
- Full capstone plan and progress tracker: https://claude.ai/artifact/K89EnrjgLbBdrEKWyWiJ9T
