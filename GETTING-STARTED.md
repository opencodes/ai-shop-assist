# Getting started: how to work through each step

This guide takes you from an empty folder to a reviewed step. Follow it for v0.1, then repeat the loop for every later step.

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
ollama pull qwen2.5:3b      # chat model (any small Qwen works; note its name)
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
4. **Start your service** in one terminal (for example `npm run dev` inside `apps/api`), keep Ollama running, and **run the tests** in another terminal:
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
