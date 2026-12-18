# AI learning: ShopAssist capstone

Plan, architecture and progress tracker: https://claude.ai/artifact/K89EnrjgLbBdrEKWyWiJ9T

**Start here:** [ROADMAP.md](ROADMAP.md) (what you're building, all phases) · [PROGRESS.md](PROGRESS.md) (where you stand)

**New here?**
1. [GETTING-STARTED.md](GETTING-STARTED.md): one-time setup, running the tests, git tags.
2. [docs/phase-1/PHASE-1-GUIDE.md](docs/phase-1/PHASE-1-GUIDE.md): what Phase 1 teaches, week by week, and how to work through it.
3. `submissions/phase-1/v0.1/PROBLEM.md`: your first task.

## Folders

| Folder | What goes here |
| --- | --- |
| `docs/phase-N/` | The material for each phase (slides, test pack zip). Phase 1 is ready; later phases arrive when you pass each gate. |
| `shopassist/` | Your code. The whole `ai_learning` folder is one git repo on `main`; see GETTING-STARTED.md for tags. |
| `shopassist/apps/api/` | The Node/TS service (from v0.1). |
| `shopassist/lab/` | Python labs: bpe.py, vectors.py, attention.py, sampler.py. |
| `shopassist/agents/`, `shopassist/mcp-servers/`, `shopassist/infra/` | Empty until Phases 3 to 5. |
| `shopassist/shopassist-phase1-tests/` | Acceptance tests. Don't edit them. Run `npm install` once, then `npm run verify -- v0.1`. |
| `submissions/phase-1/v0.x/PROBLEM.md` | The problem statement for each step: goal, requirements, constraints, tests. Read this first. |
| `submissions/phase-1/v0.x/reflection.md` | Fill this in when a step passes, then tell Claude it is ready for review. |

## Each step

1. Read the step's slide in `docs/phase-1/`.
2. Run its tests first: they should fail.
3. Build until `npm run verify -- v0.x` passes.
4. Tag the commit `v0.x`, fill in the reflection, and ask for a review.
