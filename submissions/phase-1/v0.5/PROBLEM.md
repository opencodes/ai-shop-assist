# v0.5 Problem statement: Decoding controls

**Week 5 · Phase 1 · Tag when done: `v0.5` · Ends with the Phase 1 gate**

## Goal
Give callers control over how the model picks each next token, and write the samplers yourself. You will learn greedy decoding, temperature, top-k and top-p, why a seed makes output repeatable, and why hallucination is confident next-token prediction rather than a "lookup error".

## Part A: service (`shopassist/apps/api/`)
1. `POST /chat` accepts an optional `options` object:
   ```json
   { "message": "...", "options": { "temperature": 0.7, "topP": 0.9, "topK": 40, "seed": 1 } }
   ```
2. Map these to Ollama's `options` (`temperature`, `top_p`, `top_k`, `seed`).
3. Validate them and return `400` for: `temperature` outside 0 to 2, `topP` outside (0, 1], or `topK` below 1.
4. Echo the options you actually used in the response as `"options": {...}`, so every reply is reproducible.
5. Temperature 0 with a fixed seed must give the same reply twice.

## Part B: Python lab (`shopassist/lab/sampler.py`)
Write `greedy(logits)`, `apply_temperature(logits, t)`, `top_k_filter(probs, k)`, `top_p_filter(probs, p)` and `sample(logits, rng, temperature=1.0, top_k=None, top_p=None)`, where `temperature=0` means greedy. Each file's test header gives the exact behaviour.

## Acceptance tests
`acceptance/v0.5/decoding.test.mjs` and `acceptance/v0.5/test_sampler.py`. Run `npm run verify -- v0.5`. This runs all of Phase 1.

## Be ready to explain
- Ask your service the same question at temperature 0, 0.7 and 1.5, five times each. Paste what changed into `reflection.md`.
- What do top-k and top-p cut, and when would you prefer each?
- For a customer-support bot, what settings would you choose, and why?

## Phase 1 gate (after this step)
- All Phase 1 tests pass, and every review gap from v0.1 to v0.4 is closed.
- A 20-minute oral exam with no notes: walk "Where is my parcel?" from text, to tokens, to embeddings, through attention, to a sampled reply. Then explain why the model doesn't search.
- Targets: LLM internals 3/5 and maths 3/5.
