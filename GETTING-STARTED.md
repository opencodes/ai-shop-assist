# Getting started: index and how to work

This file is the master index for the whole capstone. Every file you need is listed here, in reading order.

## Read in this order

0. [`ROADMAP.md`](ROADMAP.md): the final product, and what each phase takes in, builds and hands over. This is the source of truth. The same content is in the [programme slides](docs/ShopAssist-Programme-Overview.pptx) and the [design document](docs/ShopAssist-Design-Document.md).
1. This file: setup, then the loop for each step.
2. [`docs/phase-1/PHASE-1-GUIDE.md`](docs/phase-1/PHASE-1-GUIDE.md): what Phase 1 teaches, how to run your app, the exact API calls.
3. [`submissions/phase-1/v0.1/PROBLEM.md`](submissions/phase-1/v0.1/PROBLEM.md): your first task.

## File index

### Plan and progress

| File                                                                                  | What it is                                                                                                                             |
| ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| [Capstone plan (online)](https://claude.ai/artifact/K89EnrjgLbBdrEKWyWiJ9T)            | Architecture, which part teaches what, the 24-week build path, phases, progress tracker, certifications                                |
| [`ROADMAP.md`](ROADMAP.md)                                                           | Source of truth: the final product, architecture, all phases 0 to 6 and steps v0.1 to v1.0                                             |
| [`docs/ShopAssist-Design-Document.md`](docs/ShopAssist-Design-Document.md)           | System design: requirements, architecture, components and interfaces, data model, security, evaluation, deployment, decisions to make  |
| [`docs/ShopAssist-Programme-Overview.pptx`](docs/ShopAssist-Programme-Overview.pptx) | Slides for the whole programme: final product, layers, phase handovers (input, build, output), one slide per phase, competency targets |
| [`PROGRESS.md`](PROGRESS.md)                                                         | Your ratings per area, step status, and the review and gate log                                                                        |
| [`README.md`](README.md)                                                             | A short map of the folders                                                                                                             |
| [`GETTING-STARTED.md`](GETTING-STARTED.md)                                           | This file: index, setup, the step loop, git tags, troubleshooting                                                                      |

### Phase 1: How LLMs really work (weeks 1 to 5)

Phase material: [Phase 1 guide](docs/phase-1/PHASE-1-GUIDE.md) (read first) · [slides](docs/phase-1/Phase1-How-LLMs-really-work.pptx)

| Step | Week    | What you need to do                                                                                                                                             | Problem statement                                                | Guide section                                | Tests                                                      | Your reflection                                     |
| ---- | ------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- | -------------------------------------------- | ---------------------------------------------------------- | --------------------------------------------------- |
| v0.1 | 1       | Build a Node/TS service with `GET /health` and `POST /chat` that calls Qwen through Ollama. Also write 30 support questions in `shopassist/golden-set.md` | [PROBLEM](submissions/phase-1/v0.1/PROBLEM.md)                    | [Week 1](docs/phase-1/PHASE-1-GUIDE.md)       | [v0.1](shopassist/shopassist-phase1-tests/acceptance/v0.1/) | [reflection](submissions/phase-1/v0.1/reflection.md) |
| v0.2 | 2       | Return token usage and latency on every reply; write a BPE tokenizer in `lab/bpe.py`                                                                          | [PROBLEM](submissions/phase-1/v0.2/PROBLEM.md)                    | [Week 2](docs/phase-1/PHASE-1-GUIDE.md)       | [v0.2](shopassist/shopassist-phase1-tests/acceptance/v0.2/) | [reflection](submissions/phase-1/v0.2/reflection.md) |
| v0.3 | 3       | Add `POST /embed` (BGE) and `GET /similar` using your own cosine; write `lab/vectors.py`                                                                  | [PROBLEM](submissions/phase-1/v0.3/PROBLEM.md)                    | [Week 3](docs/phase-1/PHASE-1-GUIDE.md)       | [v0.3](shopassist/shopassist-phase1-tests/acceptance/v0.3/) | [reflection](submissions/phase-1/v0.3/reflection.md) |
| v0.4 | 4       | Write scaled dot-product attention with a causal mask in `lab/attention.py` (no service change)                                                               | [PROBLEM](submissions/phase-1/v0.4/PROBLEM.md)                    | [Week 4](docs/phase-1/PHASE-1-GUIDE.md)       | [v0.4](shopassist/shopassist-phase1-tests/acceptance/v0.4/) | [reflection](submissions/phase-1/v0.4/reflection.md) |
| v0.5 | 5       | Accept temperature, topP, topK and seed on `/chat`; write samplers in `lab/sampler.py`                                                                      | [PROBLEM](submissions/phase-1/v0.5/PROBLEM.md)                    | [Week 5](docs/phase-1/PHASE-1-GUIDE.md)       | [v0.5](shopassist/shopassist-phase1-tests/acceptance/v0.5/) | [reflection](submissions/phase-1/v0.5/reflection.md) |
| Gate | after 5 | Pass all tests, a 20-minute oral exam with no notes, and reach LLM internals 3/5 and maths 3/5. Tag `phase-1-gate`                                            | [v0.5 PROBLEM, gate section](submissions/phase-1/v0.5/PROBLEM.md) | [Phase 1 gate](docs/phase-1/PHASE-1-GUIDE.md) | all of v0.1 to v0.5                                        | -                                                   |

### Tests

| File                                                                                                                        | What it is                                                                           |
| --------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| [`shopassist/shopassist-phase1-tests/README.md`](shopassist/shopassist-phase1-tests/README.md)                             | The test pack: layout, settings, and the API contract per step                       |
| `shopassist/shopassist-phase1-tests/acceptance/v0.x/`                                                                     | The tests for each step (`*.test.mjs` for the service, `test_*.py` for the labs) |
| [`shopassist/shopassist-phase1-tests/fixtures/catalogue.json`](shopassist/shopassist-phase1-tests/fixtures/catalogue.json) | The 20 products used from v0.3                                                       |
| `shopassist/shopassist-phase1-tests/scripts/verify.mjs`                                                                   | The runner behind `npm run verify -- v0.x`                                         |

### Your code (you create these)

| Folder                                               | What goes there                                                       |
| ---------------------------------------------------- | --------------------------------------------------------------------- |
| `shopassist/apps/api/`                             | Your Node/TS service, plus its own `README.md` saying how to run it |
| `shopassist/lab/`                                  | `bpe.py`, `vectors.py`, `attention.py`, `sampler.py`          |
| `shopassist/golden-set.md`                         | Your 30 support questions (Phase 0, week 1)                           |
| `shopassist/agents/`, `mcp-servers/`, `infra/` | Empty until Phases 3 to 5                                             |

### All phases: learning plans

| Folder                                                                                                                                                                                                                                                                                                                                    | Status |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------ |
| Every phase now has a full learning and development plan and its own teaching slides (all in one style, modelled on your reference deck): weekly goals, concepts, a day-by-day table, the build step, lab, quiz topics, exam (gate) and milestones. Problem statements and tests for each step are still released when that phase starts. |        |

| Phase              | Weeks · steps                 | Learning plan                                                                                                                                                                           | Problem statements and tests |
| ------------------ | ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------- |
| 0 Foundation       | Week 1                         | [docs/phase-0/PHASE-0-GUIDE.md](docs/phase-0/PHASE-0-GUIDE.md) · journey slides (start here): [docs/phase-0/ShopAssist-Journey-Phase0.pptx](docs/phase-0/ShopAssist-Journey-Phase0.pptx) | Done alongside v0.1          |
| 1 How LLMs work    | 1 to 5 · v0.1 to v0.5         | [docs/phase-1/PHASE-1-GUIDE.md](docs/phase-1/PHASE-1-GUIDE.md) · [slides](docs/phase-1/Phase1-How-LLMs-really-work.pptx)                                                                 | Released (above)             |
| 2 RAG              | 6 to 9 · v0.6 to v0.9         | [docs/phase-2/PHASE-2-GUIDE.md](docs/phase-2/PHASE-2-GUIDE.md) · [slides](docs/phase-2/Phase2-RAG-you-can-defend.pptx)                                                                   | After the Phase 1 gate       |
| 3 Agents and MCP   | 10 to 13 · v0.10 to v0.13     | [docs/phase-3/PHASE-3-GUIDE.md](docs/phase-3/PHASE-3-GUIDE.md) · [slides](docs/phase-3/Phase3-Agents-and-MCP.pptx)                                                                       | After the Phase 2 gate       |
| 4 AI security      | 14 to 17 · v0.14 to v0.17     | [docs/phase-4/PHASE-4-GUIDE.md](docs/phase-4/PHASE-4-GUIDE.md) · [slides](docs/phase-4/Phase4-AI-security.pptx)                                                                          | After the Phase 3 gate       |
| 5 Infra and LLMOps | 18 to 21 · v0.18 to v0.21     | [docs/phase-5/PHASE-5-GUIDE.md](docs/phase-5/PHASE-5-GUIDE.md) · [slides](docs/phase-5/Phase5-Infra-and-LLMOps.pptx)                                                                     | After the Phase 4 gate       |
| 6 Enterprise       | 22 to 24 · v0.22, v0.23, v1.0 | [docs/phase-6/PHASE-6-GUIDE.md](docs/phase-6/PHASE-6-GUIDE.md) · [slides](docs/phase-6/Phase6-Enterprise-ready.pptx)                                                                     | After the Phase 5 gate       |

## How to work through each step

Follow this for v0.1, then repeat the loop for every later step.

## 1. One-time setup (about 30 minutes)

Install these on the Mac mini:

| Tool           | Version                                             | Check with            |
| -------------- | --------------------------------------------------- | --------------------- |
| Node.js        | 20 or newer                                         | `node -v`           |
| Python         | 3.11 or newer                                       | `python3 --version` |
| Ollama         | latest                                              | `ollama --version`  |
| Git            | any                                                 | `git --version`     |
| Docker Desktop | optional in Phase 1; needed from Phase 2 (pgvector) | `docker --version`  |

Pull the two models used in Phase 1:

```
ollama pull qwen2.5-coder:0.5b  # chat model
ollama pull bge-m3          # embedding model, used from v0.3
ollama list                 # both should be listed
```

Install the Python test tools:

```
python3 -m pip install numpy pytest
```

Install the test pack once:

```
cd ~/codebase/ai_learning/shopassist/shopassist-phase1-tests
npm install
```

Git: the whole `ai_learning` folder is one repository on a single branch, `main`. There are no feature branches; every finished step is marked with a tag instead.

To generate node express api

```
npx express-generator api .  --no-view
```

## Git tags: how to jump to any step

| Tag                   | Marks                                                              |
| --------------------- | ------------------------------------------------------------------ |
| `v0.0-start`        | The starter structure, before any of your code                     |
| `v0.1` ... `v0.5` | Each Phase 1 step, once its tests pass and the review fixes are in |
| `phase-1-gate`      | The commit you defend at the Phase 1 gate                          |

```
git tag                          # list all tags
git checkout v0.3                # look at the code exactly as it was at v0.3 (read-only view)
git switch main                  # come back to the latest work
git diff v0.2 v0.3               # see what one step changed
git push origin main --tags      # send commits and tags to GitHub
```

Only tag a step when its tests pass. If you need to fix a step after tagging, fix it on `main`, and move the tag only if the review asks: `git tag -f v0.1 && git push origin -f v0.1`.

## 2. The loop for every step (v0.1, v0.2, ...)

1. **Read** the problem statement `submissions/phase-1/v0.x/PROBLEM.md`, then the matching slides in `docs/phase-1/Phase1-How-LLMs-really-work.pptx`.
2. **Run the tests first.** They must fail before you write code:

   ```
   cd ~/codebase/ai_learning/shopassist/shopassist-phase1-tests
   npm run verify -- v0.1
   ```
3. **Build** in the right place:

   - Service code goes in `shopassist/apps/api/`. It must listen on `http://localhost:3000`.
   - Python lab code goes in `shopassist/lab/` (`bpe.py`, `vectors.py`, `attention.py`, `sampler.py`).
   - Write it yourself. Ask Claude to explain a concept or a bug, not to write the step.
4. **Start your service** (exact commands, models and API calls are in `docs/phase-1/PHASE-1-GUIDE.md`, section "How to run your app") in one terminal (for example `npm run dev` inside `apps/api`), keep Ollama running, and **run the tests** in another terminal:

   ```
   npm run verify -- v0.1
   ```

   Repeat until it ends with `All steps up to v0.1 pass`. Each run also re-checks all earlier steps.
5. **Commit and tag:**

   ```
   cd ~/codebase/ai_learning
   git add . && git commit -m "v0.1: hello service"
   git tag -a v0.1 -m "v0.1 passes acceptance tests"
   ```
6. **Reflect:** fill in `submissions/phase-1/v0.1/reflection.md` with the test output, the tag, five lines in your own words, and where you got stuck.
7. **Ask for review:** tell Claude in the project chat, for example: *"v0.1 is ready for review."* Claude reads this folder directly (or your GitHub link if you push there).
8. **Fix the gaps:** the review lists what passed, what you missed, and two or three questions to answer in your own words. Fix, re-run the tests, answer the questions, and the step closes. Then start the next step.

Reviews stay within Phase 1. Anything that belongs to a later phase is noted in one line and never blocks you.

## 3. Settings the tests use

| Setting                                              | Default                   | When to change it                                               |
| ---------------------------------------------------- | ------------------------- | --------------------------------------------------------------- |
| `SHOPASSIST_URL`                                   | `http://localhost:3000` | Your service runs on another port                               |
| `LAB_DIR`                                          | `shopassist/lab`        | Your lab files live elsewhere                                   |
| `CATALOGUE_PATH` (read by your service, from v0.3) | none                      | Point it at `shopassist-phase1-tests/fixtures/catalogue.json` |

Example: `SHOPASSIST_URL=http://localhost:4000 npm run verify -- v0.2`

## 4. When something goes wrong

| Symptom                                                    | Likely cause                                                                             |
| ---------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `fetch failed` or `ECONNREFUSED` in every service test | Your service isn't running, or it's on another port                                      |
| Chat tests time out                                        | Ollama isn't running (`ollama serve`) or the model isn't pulled                        |
| Python tests: `ModuleNotFoundError: bpe`                 | The file isn't in `shopassist/lab/`, or its name is wrong                              |
| A test that uses the model fails once, then passes         | Model output varies; run it again. If it keeps failing, that's a finding for your review |

## 5. Weekly rhythm

Mon concept · Tue build · Wed maths drill · Thu build and verify · Fri quiz with Claude · Sat Python lab · Sun reflect and submit. The full plan and your progress tracker are here: https://claude.ai/artifact/K89EnrjgLbBdrEKWyWiJ9T
