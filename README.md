# FeatureForge

**Turn a real repository into verified, Harbor-ready coding tasks that challenge AI.**
Innodata AI Hackathon · Track 1: Coding Task Factory · by Aditya Pandey

FeatureForge takes a pinned commit of [`pallets/click`](https://github.com/pallets/click), removes one real, documented
feature at a time, and packages everything an evaluator needs as a [Harbor](https://github.com/laude-institute/harbor)
v0.25 task: requirements, reference implementation, hidden feature tests, and regression checks.
Every task proves its own quality before it ships.

> **TL;DR** — 6 tasks generated, 5–49 feature tests and ~2,600 regression tests each. Per task: no-op agent scores **0.0**,
> reference solution scores **1.0**, reruns identical, and the feature tests kill 4/4 to 11/12 mutants of the reference.
> No LLM is needed to generate or verify tasks.
>
> **Verified with real Harbor v0.25.0 + Docker:** oracle 6/6 tasks = reward 1.0 (0 exceptions); no-op 6/6 tasks = reward 0.0
> (feature tests 0%, regression tests 100%). Raw job output: `out/evidence/harbor_runs/`.

---

## Why this design

| Problem with typical benchmark tasks | FeatureForge answer |
|---|---|
| Hand-written, does not scale | Generated automatically from any test-covered repo |
| Reference solution may be wrong | Reference = the real upstream code, correct by construction |
| Tests written by an LLM may be wrong | Tests come from **execution**: fail after removal, pass after restore |
| Tests only check "something exists" | **Mutation gate** rejects tests that don't catch wrong behaviour |
| No proof a task is solvable or non-trivial | Each task is run as **no-op (must score 0)** and **oracle (must score 1)** |

## Pipeline

```
 pin baseline ──► profile ──► discover ──► ablate + screen ──► mutation gate ──► emit ──► validate
 (verified SHA)  (test→line   (documented,  (F2P / P2P from      (kill ≥50% of     (Harbor   (no-op = 0,
                  coverage)    covered fns)  real pytest runs)    reference mutants) package)  oracle = 1)
```

1. **Pin** — clone `pallets/click` and hard-checkout `08b803cf32ceb2ae6a772c62d5da42757a897d44`.
2. **Profile** — two clean baseline runs (keep only stable passing tests) plus coverage dynamic contexts: which test runs which line.
3. **Discover** — AST scan for functions with a real docstring, ≥5 lines of body, and 3–150 covering tests.
4. **Ablate + screen** — keep signature and docstring, replace the body with `NotImplementedError`, run the full suite.
   Tests that flip pass→fail are the **feature tests (F2P)**; tests that still pass are the **regression suite (P2P)**.
   Tasks need 3–60 feature tests.
5. **Mutation gate** — mutate the reference (flip comparisons, swap and/or, negate `if`, drop `not`, flip bools, ±1, return `None`);
   the feature tests must kill at least 50% of mutants.
6. **Emit** — write a Harbor schema 1.4 package (below). The agent's copy has no `.git`, no tests, no docs.
7. **Validate** — execute each task's own `solve.sh` and `test.sh` as Harbor does.

Rejected candidates stay in `out/evidence/screening.json` with the reason, so the strategy is auditable.

## Results

Baseline: `pallets/click @ 08b803cf32` · 2,604 stable passing tests.
57 ablatable features found, 24 screened, 19 accepted, 6 emitted.

| Task | Tier | Feature tests | Regression tests | Mutants killed | No-op | Oracle |
|---|---|---|---|---|---|---|
| `decorators.make_pass_decorator` | medium | 5 | 2,599 | 6/6 | 0.0 | 1.0 |
| `_termui_impl.ProgressBar.update` | easy | 17 | 2,587 | 5/5 | 0.0 | 1.0 |
| `utils._LazyFile.open` | medium | 5 | 2,599 | 4/4 | 0.0 | 1.0 |
| `core.Command.get_short_help_str` | easy | 30 | 2,574 | 4/4 | 0.0 | 1.0 |
| `_termui_impl._pipepager` | hard | 49 | 2,555 | 11/12 | 0.0 | 1.0 |
| `shell_completion._is_incomplete_option` | medium | 43 | 2,561 | 11/12 | 0.0 | 1.0 |

### Harbor v0.25.0 + Docker run (real containers)

| Agent | Trials | Exceptions | Feature pass rate | Regression pass rate | Reward |
|---|---|---|---|---|---|
| oracle | 6 | 0 | 1.000 | 1.000 | **1.000** |
| nop | 6 | 0 | 0.000 | 1.000 | **0.000** |

Reproduce: `bash scripts/harbor_validate.sh` (about 4 minutes after images are built).
Full evidence: `out/evidence/REPORT.md`, `validation.json`, `screening.json`, `harbor_runs/`.

## Task package layout (Harbor v0.25, schema 1.4)

```
out/tasks/click-003-utils--lazyfile-open/
├── task.toml                  # metadata: baseline SHA, target, tier, test counts, mutants killed
├── instruction.md             # requirements, signature, docstring contract, call sites
├── environment/
│   ├── Dockerfile             # clone click @ SHA, apply ablate.patch, strip .git/tests/docs, pip install
│   └── ablate.patch           # starting repository version = baseline + this patch
├── solution/
│   ├── solve.sh               # oracle: apply reference.patch
│   └── reference.patch
└── tests/
    ├── test.sh                # restore hidden tests, run with pristine pytest config, grade
    ├── grade.py               # reward.json: reward, feature_pass_rate, regression_pass_rate
    ├── ffplugin.py            # pytest plugin dumping per-test outcomes
    ├── f2p.json  p2p.json     # feature tests / regression tests
    ├── pyproject.toml         # pristine pytest config (agent cannot tamper with it)
    └── repo_tests/            # full test tree restored at grading time
```

Reward is **1.0 only if** every feature test passes **and** every regression test still passes.

## Quickstart (Linux or WSL)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install harbor==0.25.0 pytest pytest-cov coverage

# regenerate tasks (screening is cached in .work/, rerun the same command to resume)
python -m featureforge generate -n 6 --screen 24 --budget 200

# validate on the host by executing each task's solve.sh / test.sh (needs Linux + root)
python -m featureforge validate

# validate with real Harbor + Docker: oracle = 1.0, nop = 0.0 (verified)
bash scripts/harbor_validate.sh
```

The shipped `out/tasks` were generated and validated on Linux; use them directly. Do not regenerate on native Windows
(platform-specific tests change the regression set); use WSL.

## Repository structure

```
featureforge/
├── pin.py          # clone + verified-baseline checkout
├── profile.py      # stable-test set + coverage contexts
├── candidates.py   # AST discovery, tiers (easy / medium / hard)
├── ablate.py       # stub the body, build patches
├── mutate.py       # mutation operators for the reference
├── pipeline.py     # screening, gates, selection, resumable cache
├── emit.py         # Harbor package writer
├── validate.py     # runs solve.sh/test.sh: no-op vs oracle, determinism, TaskConfig check
├── report.py       # REPORT.md
└── cli.py          # generate / validate
scripts/harbor_validate.sh
out/tasks/  out/evidence/
```

## Design choices

- **Deterministic and LLM-free** — generation and verification cost nothing and give the same result every run.
- **Hidden tests** — the agent sees no tests and no git history; the grader restores tests and the original pytest config.
- **Diversity-aware selection** — distinct module and tier first, then best mutation score.
- **Difficulty tiers** — easy (<12 body lines), medium (<35), hard (≥35).

## Limits and roadmap

- Ablated upstream code may be memorised by LLMs. Next: behaviour-twist tasks whose required behaviour differs from upstream.
- Mutation sample is small on short functions (as few as 4 mutants).
- `harbor lint` reports `shared-verifier` (the verifier runs in the agent sandbox by design; tests are hidden and restored at grading time).
- Next: multi-function features, adapters for `zod` and `jsoncpp`, Docker CI, optional Claude-assisted requirement polishing.

## Submission details

**Challenge:** Coding Task Factory

**Technology stack:** Python 3.12 (pipeline, ast-based analysis, mutation operators), pytest with a custom outcome plugin,
coverage.py dynamic contexts, Harbor v0.25.0 (task schema 1.4), Docker + git + patch, difflib. Target repo: pallets/click.

**Prototype brief:** FeatureForge turns a pinned commit of pallets/click into verified Harbor v0.25 feature-development
tasks: coverage profiling, feature ablation, execution-derived feature and regression tests, a mutation gate on the reference,
Harbor packaging, and automatic no-op/oracle validation. 6 tasks, no LLM required.

---
Built by Aditya Pandey.