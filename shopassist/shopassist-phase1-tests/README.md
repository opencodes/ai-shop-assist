# ShopAssist Phase 1 acceptance tests (v0.1 to v0.5)

These tests define "done" for each Phase 1 step. Build your own code; do not edit the tests.

## Layout expected

```
your-repo/
  apps/api/                 your Node/TS service (listens on SHOPASSIST_URL, default http://localhost:3000)
  lab/                      your Python lab code: bpe.py, vectors.py, attention.py, sampler.py
  shopassist-phase1-tests/  this pack
```

## Run

```
cd shopassist-phase1-tests
npm install
npm run verify -- v0.1        # runs v0.1 only
npm run verify -- v0.3        # runs v0.1, v0.2 and v0.3
```

Environment variables: `SHOPASSIST_URL` (your service), `LAB_DIR` (your lab folder), and your service should read
`CATALOGUE_PATH` (point it at `fixtures/catalogue.json`). Python needs `numpy` and `pytest`.

## Contracts per step

| Step | Service contract                                                                                                                   | Lab file             |
| ---- | ---------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| v0.1 | `GET /health` -> `{status:"ok"}`; `POST /chat {message}` -> `{reply, model}`; bad input -> 400 `{error}`                 | none                 |
| v0.2 | `/chat` also returns `usage {promptTokens, completionTokens, totalTokens}` and `latencyMs`                                   | `lab/bpe.py`       |
| v0.3 | `POST /embed {text}` -> `{embedding, dimensions}`; `GET /similar?productId&k` -> `{results:[{id, score}]}`, 404 if unknown | `lab/vectors.py`   |
| v0.4 | no service change                                                                                                                  | `lab/attention.py` |
| v0.5 | `/chat` accepts `options {temperature 0-2, topP (0,1], topK >=1, seed}`, echoes them as `options`; bad values -> 400         | `lab/sampler.py`   |

Each test file's header explains the exact API it expects. Model replies vary, so a flaky
LLM-dependent test is worth a second run before you debug; if it still fails, that is a finding.
