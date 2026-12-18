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

| Model | Used from | Install | What it does |
| --- | --- | --- | --- |
| `qwen2.5:3b` | v0.1 | `ollama pull qwen2.5:3b` | Chat model that writes the replies |
| `bge-m3` | v0.3 | `ollama pull bge-m3` | Embedding model that turns text into vectors |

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

**Run it:** start Ollama and your service, then:
```
curl -s localhost:3000/health
# expect: {"status":"ok"}

curl -s -X POST localhost:3000/chat -H 'content-type: application/json' -d '{"message":"What is 7 + 5? Reply with the number only."}'
# expect: {"reply":"12","model":"qwen2.5:3b"}

curl -s -i -X POST localhost:3000/chat -H 'content-type: application/json' -d '{}'
# expect: HTTP 400 and {"error":"..."}
```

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
