# v0.1 Problem statement: Hello service

**Week 1 · Phase 1 · Tag when done: `v0.1`**

## Goal

Build the smallest possible ShopAssist: one Node/TypeScript service with one chat endpoint that forwards a customer's message to a local Qwen model through Ollama and returns the answer. You will learn that an LLM is just an API: text goes in, generated text comes out, and nothing is "searched".

## Where the code goes

`shopassist/apps/api/` (your own `package.json`, `tsconfig.json`, `src/`).

## Requirements

1. The service listens on port 3000 (configurable through an environment variable, e.g. `PORT`).
2. `GET /health` returns `200` and `{ "status": "ok" }`.
3. `POST /chat` accepts `{ "message": "<text>" }`, calls Ollama's `POST /api/chat` (default `http://localhost:11434`) with that message, and returns `200` with:
   ```json
   { "reply": "<model's answer>", "model": "<model name used>" }
   ```
4. If `message` is missing, empty or only spaces, or not a string, return `400` with `{ "error": "<reason>" }`.
5. The Ollama URL and model name come from environment variables (e.g. `OLLAMA_URL`, `CHAT_MODEL`), not hard-coded.
6. If Ollama is down or returns an error, return `502` with an `error` field. Don't crash.

## Constraints

- TypeScript, Node 20+. Any small HTTP framework is fine (Express, Fastify, Hono) or plain `node:http`.
- Call Ollama's HTTP API with `fetch`. **No LLM SDKs or frameworks** (no LangChain, no Ollama client library) in Phase 1, so you see the raw request and response.
- Use non-streaming responses (`"stream": false`) for now.
- No database, no memory of earlier messages, no system prompt tuning. Keep it minimal.

## Input and output examples

```
POST /chat   { "message": "What is 7 + 5? Reply with the number only." }
200          { "reply": "12", "model": "qwen2.5-coder:0.5b" }

POST /chat   { }
400          { "error": "message is required" }
```

## Acceptance tests

`shopassist/shopassist-phase1-tests/acceptance/v0.1/chat.test.mjs`. Run `npm run verify -- v0.1`.

## Be ready to explain (asked at review)

- What exactly does your service send to Ollama, and what comes back? Show the raw JSON.
- Why does the same question sometimes get a different answer?
- What would break if the model took 60 seconds to answer?

## Hints

- Open Ollama's response in a log first and look at every field before deciding what to return.
- Validate input before calling the model, so bad requests never cost a model call.
- Also do Phase 0 this week: create the repo structure and write 30 realistic support questions in `shopassist/golden-set.md` (orders, returns, refunds, delivery). You will use them from Phase 2.

## Done when

Tests pass, the commit is tagged `v0.1`, and `reflection.md` in this folder is filled in.
