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

## How to run your app

### Models to install (once)

| Model          | Used from | Install                    | What it does                                 |
| -------------- | --------- | -------------------------- | -------------------------------------------- |
| `qwen2.5:3b` | v0.1      | `ollama pull qwen2.5:3b` | Chat model that writes the replies           |
| `bge-m3`     | v0.3      | `ollama pull bge-m3`     | Embedding model that turns text into vectors |

Check with `ollama list`. If you already use another small Qwen, that's fine: put its exact name in `CHAT_MODEL`.

### The two Ollama APIs your service calls

Try these by hand first, so you know exactly what your code must send and read.

**Chat** (used from v0.1): `POST http://localhost:11434/api/chat`

```
curl -s http://localhost:11434/api/chat -d '{
  "model": "qwen2.5:3b",
  "messages": [{ "role": "user", "content": "Where is my parcel?" }],
  "stream": false
}'
```

Response (the fields you need):

```
{ "model": "qwen2.5:3b",
  "message": { "role": "assistant", "content": "..." },   <- your reply (v0.1)
  "prompt_eval_count": 31,                                <- prompt tokens (v0.2)
  "eval_count": 54,                                       <- reply tokens (v0.2)
  "total_duration": 1234567890, "done": true }            <- nanoseconds
```

From v0.5 you also send `"options": { "temperature": 0.7, "top_p": 0.9, "top_k": 40, "seed": 1 }`.

**Embeddings** (used from v0.3): `POST http://localhost:11434/api/embed`

```
curl -s http://localhost:11434/api/embed -d '{ "model": "bge-m3", "input": "refund policy" }'
```

Response: `{ "model": "bge-m3", "embeddings": [[0.012, -0.034, ...]] }`. Note that it's a list of vectors, one for each input.

### Start everything (three terminals)

**Terminal 1: Ollama.** Leave it running.

```
ollama serve                 # skip if the Ollama app is already running in the menu bar
```

**Terminal 2: your service.**

```
cd ~/codebase/ai_learning/shopassist/apps/api
npm install
export OLLAMA_URL=http://localhost:11434
export CHAT_MODEL=qwen2.5:3b
export EMBED_MODEL=bge-m3                                                        # from v0.3
export CATALOGUE_PATH=../../shopassist-phase1-tests/fixtures/catalogue.json     # from v0.3
npm run dev                  # the script you define in v0.1, e.g. "tsx watch src/server.ts"
```

You choose the variable names and the `dev` script in v0.1. Write them in `apps/api/README.md` so the review can run your app the same way.

**Terminal 3: try your API, then run the tests.** Each week below lists the exact calls and the response you should see.

```
cd ~/codebase/ai_learning/shopassist/shopassist-phase1-tests
npm run verify -- v0.1
```

**Python labs** don't need the service:

```
cd ~/codebase/ai_learning/shopassist/lab
python3 -c "from bpe import train; print(train('aaabdaaabac', 3))"
```

## Your week

| Day | Time  | What                                                    |
| --- | ----- | ------------------------------------------------------- |
| Mon | 1 h   | Read the concept below; write 5 lines in your own words |
| Tue | 1.5 h | Start building the step                                 |
| Wed | 1 h   | Maths drill (see the table at the end)                  |
| Thu | 1.5 h | Finish the step; run the tests                          |
| Fri | 1 h   | Quiz with Claude: 10 questions, one at a time           |
| Sat | 3 h   | Python lab, then fixes                                  |
| Sun | 1 h   | Reflection, then submit for review                      |

Each week below has its own day-by-day table that fills in this rhythm.

---

## Week 1 · v0.1 Hello service

**Concept: a model is just an API.** You send text over HTTP to Ollama; Ollama runs Qwen on your machine and sends back generated text. There is no database or search behind it. Look closely at the raw JSON that goes out and comes back, because every later phase builds on this exchange.

**Build:** a Node/TS service in `shopassist/apps/api` with `GET /health` and `POST /chat`, which forwards the message to Ollama's `/api/chat` and returns `{ reply, model }`. Bad input returns 400; Ollama down returns 502. Use `fetch` and no LLM SDKs.

**Also this week (Phase 0):** write 30 realistic customer questions in `shopassist/golden-set.md` (orders, delivery, returns, refunds). They become your test set in Phase 2.

**Run it:** start Ollama and your service, then:

```
curl -s localhost:3000/health
# expect: {"status":"ok"}

curl -s -X POST localhost:3000/chat -H 'content-type: application/json' -d '{"message":"What is 7 + 5? Reply with the number only."}'
# expect: {"reply":"12","model":"qwen2.5:3b"}

curl -s -i -X POST localhost:3000/chat -H 'content-type: application/json' -d '{}'
# expect: HTTP 400 and {"error":"..."}
```

**Day by day**

| Day | Activity                                                                                       |
| --- | ---------------------------------------------------------------------------------------------- |
| Mon | Phase 0 setup (PHASE-0-GUIDE Task 1); read the concept above; write 5 lines                    |
| Tue | Scaffold `apps/api` (TypeScript, one HTTP framework or plain `node:http`); `GET /health` |
| Wed | Maths: vectors by hand; call Ollama with curl and read the raw JSON                            |
| Thu | `POST /chat` with validation and 502 on Ollama down; `npm run verify -- v0.1`              |
| Fri | Quiz: what a model API returns, stateless calls, why there's no search                         |
| Sat | Golden set (30 questions) and baseline run (PHASE-0-GUIDE Tasks 2 and 3)                       |
| Sun | Reflection; tag `v0.1`; submit                                                               |

**Done when:** tests pass, golden set and baseline recorded, you can explain the request/response JSON without looking.

**Details:** `submissions/phase-1/v0.1/PROBLEM.md` · **Tests:** `npm run verify -- v0.1`

## Week 2 · v0.2 Token meter

**Concept: tokens.** Models read tokens, not words. A tokenizer (usually byte-pair encoding) starts from characters and repeatedly merges the most frequent neighbouring pair, so common words become one token and rare words split into pieces. Three things follow from this:

- **Context window:** prompt plus reply must fit in a fixed number of tokens.
- **Cost and speed:** you pay and wait per token. The prompt is processed in parallel; the reply is generated one token at a time.
- **Language:** Hindi, code and JSON often take more tokens per word than English.

**Build:** add `usage { promptTokens, completionTokens, totalTokens }` and `latencyMs` to every `/chat` reply, using Ollama's real counts.
**Lab:** `shopassist/lab/bpe.py`, a tiny BPE tokenizer with `train`, `encode` and `decode`.

**Run it:**

```
curl -s -X POST localhost:3000/chat -H 'content-type: application/json' -d '{"message":"Where is my parcel?"}'
# expect: {"reply":"...","model":"...","usage":{"promptTokens":31,"completionTokens":40,"totalTokens":71},"latencyMs":900}

curl -s -X POST localhost:3000/chat -H 'content-type: application/json' -d '{"message":"मेरा पार्सल कहाँ है?"}'
# compare promptTokens with the English version
```

**Day by day**

| Day | Activity                                                                                        |
| --- | ----------------------------------------------------------------------------------------------- |
| Mon | Read the concept; watch the first 30 minutes of Karpathy's tokenizer video                      |
| Tue | Add `usage` and `latencyMs` from Ollama's `prompt_eval_count`, `eval_count` and timings |
| Wed | Maths: logs and probability                                                                     |
| Thu | Log usage per request; `npm run verify -- v0.2`                                               |
| Fri | Quiz: tokens vs words, context window, why output tokens cost more time                         |
| Sat | Lab `bpe.py` (train, encode, decode); compare token counts for English, Hindi, JSON           |
| Sun | Reflection with your token table; tag `v0.2`; submit                                          |

**Done when:** tests pass and you can predict roughly how many tokens a sentence takes, and why Hindi costs more.

**Details:** `submissions/phase-1/v0.2/PROBLEM.md` · **Tests:** `npm run verify -- v0.2`

## Week 3 · v0.3 Embeddings

**Concept: meaning as a point in space.** An embedding model (BGE) turns text into a long list of numbers, often 1,024. Texts used in similar ways end up pointing in similar directions. You compare two vectors with cosine similarity:

```
cos(a, b) = (a · b) / (|a| × |b|)
```

A result of 1 means the same direction, 0 means unrelated, and -1 means opposite. Only direction counts, not length. That's why "return my shoes" sits near "send back an item" even though they share no words. Chat models (Qwen) generate text; embedding models (BGE) are trained for this comparison.

**Build:** `POST /embed` returns a vector; `GET /similar?productId=&k=` ranks the 20 catalogue products with **your own** cosine function.
**Lab:** `shopassist/lab/vectors.py`, with `dot`, `norm` and `cosine` in plain Python.

**Run it:** pull `bge-m3` first, and set `EMBED_MODEL` and `CATALOGUE_PATH`.

```
curl -s -X POST localhost:3000/embed -H 'content-type: application/json' -d '{"text":"refund policy"}' | head -c 200
# expect: {"embedding":[0.01,-0.03,...],"dimensions":1024}

curl -s 'localhost:3000/similar?productId=P001&k=3'
# expect: {"results":[{"id":"P002","score":0.8},...]}   running shoes near running shoes

curl -s -i 'localhost:3000/similar?productId=NOPE&k=3'
# expect: HTTP 404
```

**Day by day**

| Day | Activity                                                                                  |
| --- | ----------------------------------------------------------------------------------------- |
| Mon | Read the concept; pull `bge-m3`                                                         |
| Tue | `POST /embed`                                                                           |
| Wed | Maths: cosine by hand for three pairs                                                     |
| Thu | `GET /similar` with your own cosine over the catalogue; `npm run verify -- v0.3`      |
| Fri | Quiz: embeddings vs chat models, cosine vs distance, why direction matters                |
| Sat | Lab `vectors.py`; find 3 pairs where meaning beats spelling and 1 where embeddings fail |
| Sun | Reflection; tag `v0.3`; submit                                                          |

**Done when:** tests pass and you can compute cosine on paper and explain why "return my shoes" is near "send back an item".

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

**Run it** (no service needed):

```
cd ~/codebase/ai_learning/shopassist/lab
python3 -c "import numpy as np; from attention import attention, causal_mask; Q=K=V=np.eye(3); print(attention(Q,K,V,causal_mask(3))[1].round(2))"
# expect: a 3x3 grid with zeros above the diagonal and rows summing to 1
```

**Day by day**

| Day | Activity                                                                                                               |
| --- | ---------------------------------------------------------------------------------------------------------------------- |
| Mon | Read the concept; 3Blue1Brown attention video                                                                          |
| Tue | Lab: `softmax` and `causal_mask`                                                                                   |
| Wed | Maths: a 2×3 by 3×2 matrix product and softmax by hand                                                               |
| Thu | Lab: `attention`; `npm run verify -- v0.4`                                                                         |
| Fri | Quiz: Q/K/V roles, why divide by √d, what the mask prevents                                                           |
| Sat | Karpathy "Let's build GPT" up to self-attention; compare with your code; catch up on any review gaps from v0.1 to v0.3 |
| Sun | Reflection; tag `v0.4`; submit                                                                                       |

**Done when:** tests pass and you can draw attention for a 3-token sentence on paper.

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

**Run it:** send each call three times and compare.

```
curl -s -X POST localhost:3000/chat -H 'content-type: application/json' -d '{"message":"Describe a delivery van in one sentence.","options":{"temperature":0,"seed":42}}'
# expect: the same reply every time, plus "options":{"temperature":0,"seed":42}

curl -s -X POST localhost:3000/chat -H 'content-type: application/json' -d '{"message":"Describe a delivery van in one sentence.","options":{"temperature":1.5}}'
# expect: a different reply each time

curl -s -i -X POST localhost:3000/chat -H 'content-type: application/json' -d '{"message":"hi","options":{"temperature":3}}'
# expect: HTTP 400
```

**Day by day**

| Day | Activity                                                                                       |
| --- | ---------------------------------------------------------------------------------------------- |
| Mon | Read the concept                                                                               |
| Tue | `options` on `/chat`, validated and passed to Ollama                                       |
| Wed | Maths: expected value and seeded randomness                                                    |
| Thu | Echo options; `npm run verify -- v0.5` (runs v0.1 to v0.5)                                   |
| Fri | Quiz: greedy vs sampling, top-k vs top-p, what hallucination is                                |
| Sat | Lab `sampler.py`; run 5 golden questions at temperature 0 and 1.5 and record made-up answers |
| Sun | Reflection; tag `v0.5`; book the gate oral                                                   |

**Done when:** tests pass and you can predict what temperature 0 and 1.5 will do to a reply.

**Details:** `submissions/phase-1/v0.5/PROBLEM.md` · **Tests:** `npm run verify -- v0.5`

---

## Maths track (Wednesdays): from 2/5 to 3/5

| Week | Topic                | Drill                                                                   |
| ---- | -------------------- | ----------------------------------------------------------------------- |
| 1    | Vectors              | Add, scale and measure the length of 2-D and 3-D vectors by hand        |
| 2    | Logs and probability | Why models use log-probabilities; turn probabilities into logs and back |
| 3    | Dot product          | Cosine by hand for three pairs of 3-number vectors                      |
| 4    | Matrices and softmax | Multiply a 2×3 by a 3×2 matrix; softmax three numbers by hand         |
| 5    | Sampling             | Expected value; why a seed repeats a random draw                        |

Suggested: 3Blue1Brown, "Essence of linear algebra", chapters 1 to 4 and 9.

## Phase 1 gate

You move to Phase 2 only when:

- all tests up to v0.5 pass, and every review gap is closed,
- you pass a 20-minute oral exam with no notes: walk "Where is my parcel?" from text to tokens, embeddings, attention and a sampled reply, predict what temperature 0 and 1.5 do, and explain in two sentences why the model doesn't search,
- your ratings reach **LLM internals 3/5** (from 1) and **maths 3/5** (from 2).

**How the oral is scored:** each of the five parts (tokens, embeddings, attention, decoding, "why it doesn't search") gets 0 to 2 points. Pass is 8 of 10, with no part at 0. A part below 2 gets one remedial drill and a short re-test.

Tag the commit you defend as `phase-1-gate`.

## Milestones

- [ ] Week 1: `/chat` working; golden set and baseline recorded (`v0.1`)
- [ ] Week 2: token meter; BPE lab (`v0.2`)
- [ ] Week 3: embeddings and similar products; vectors lab (`v0.3`)
- [ ] Week 4: attention lab (`v0.4`)
- [ ] Week 5: decoding options; sampler lab (`v0.5`)
- [ ] Gate oral passed; `phase-1-gate` tagged

## Resources

- Andrej Karpathy: "Let's build GPT: from scratch" and "Let's build the GPT tokenizer" (YouTube)
- 3Blue1Brown: neural networks series, chapters on transformers and attention
- Ollama API docs: `/api/chat` and `/api/embed`
- Full capstone plan and progress tracker: https://claude.ai/artifact/K89EnrjgLbBdrEKWyWiJ9T
