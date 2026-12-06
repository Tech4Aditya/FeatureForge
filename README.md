# FeatureForge — Innodata AI Hackathon, Track 1 (Coding Task Factory)

Reusable strategy: **feature ablation + mutation-verified tests**, emitting Harbor (v0.25.x, schema 1.4) task packages.
Baseline repo: `pallets/click` @ `08b803cf32ceb2ae6a772c62d5da42757a897d44` (change `BASELINE_SHA` in `featureforge/pin.py` if the organiser doc names another commit).

## Pipeline
1. pin baseline -> 2. coverage-context profile (test -> lines) -> 3. find documented, test-covered functions ->
4. ablate (keep signature+docstring, raise NotImplementedError); F2P = pass->fail tests, P2P = still-passing tests ->
5. mutation gate: mutate the reference, feature tests must kill >=50% of mutants ->
6. emit Harbor package (instruction.md, task.toml, Dockerfile = clone@SHA + ablate.patch, solve.sh = reference.patch, hidden tests) ->
7. validate by executing solve.sh/test.sh (no-op must score 0, oracle 1, deterministic).

## Run
```
pip install harbor==0.25.0 pytest pytest-cov coverage
python -m featureforge generate -n 6 --screen 24 --budget 200   # rerun to resume
python -m featureforge validate                                  # host emulation, needs root (/app,/tests,/logs)
bash scripts/harbor_validate.sh                                  # real Docker check with Harbor
```
`out/tasks/` = 6 generated tasks, `out/evidence/` = screening.json, validation.json, REPORT.md.

## Known limits
Ablated upstream functions can be memorised by LLMs (leakage risk); mutation sample is small on short functions;
Docker/Harbor runs were not executed in the build sandbox (use scripts/harbor_validate.sh).
