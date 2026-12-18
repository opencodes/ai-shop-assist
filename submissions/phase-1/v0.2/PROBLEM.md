# v0.2 Problem statement: Token and latency meter

**Week 2 · Phase 1 · Tag when done: `v0.2`**

## Goal
Make every chat reply report how many tokens it used and how long it took, and build a tiny tokenizer yourself. You will learn what a token is, why context windows and cost are counted in tokens, and why the same meaning can cost different amounts.

## Part A: service (`shopassist/apps/api/`)
1. Extend `POST /chat` so the response also contains:
   ```json
   {
     "reply": "...", "model": "...",
     "usage": { "promptTokens": 31, "completionTokens": 12, "totalTokens": 43 },
     "latencyMs": 812
   }
   ```
2. Take the token counts from Ollama's response fields (`prompt_eval_count`, `eval_count`). Don't estimate them.
3. `totalTokens` must equal `promptTokens + completionTokens`.
4. `latencyMs` is the wall-clock time of the whole request as your service measured it.
5. Log one line per request with model, tokens and latency (you will reuse this in Phase 5).

## Part B: Python lab (`shopassist/lab/bpe.py`)
Write a byte-pair-encoding tokenizer from scratch with these functions:
- `train(text, num_merges)`: start from single characters, then repeatedly merge the most frequent adjacent pair. If two pairs tie, pick the one that appears first in the text. Return the list of merges, in order.
- `encode(text, merges)`: split into characters, apply the merges in learned order, and return the list of tokens.
- `decode(tokens)`: join the tokens back into the original text.

## Constraints
- Lab: plain Python only, no tokenizer libraries (no `tiktoken`, no `transformers`).
- Service: still no LLM SDKs.

## Acceptance tests
`acceptance/v0.2/usage.test.mjs` and `acceptance/v0.2/test_bpe.py`. Run `npm run verify -- v0.2` (this also re-runs v0.1).

## Be ready to explain
- Why is a long chat history expensive even when the reply is short?
- Send the same sentence in English, in Hindi and as JSON. Which uses the most tokens, and why?
- Why are prompt tokens processed faster than reply tokens?

## Hints
- Try your BPE on `"aaabdaaabac"` by hand on paper first.
- Record your English, Hindi and JSON token counts in `reflection.md`.
