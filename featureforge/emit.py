"""Stage 5: write a Harbor (schema 1.4) task package."""
import json, re, shutil, textwrap
from pathlib import Path

from .ablate import make_patch
from .pin import REPO_URL

PKG = Path(__file__).parent

GRADE = '''\
import json, sys
out, f2p, p2p, logdir = sys.argv[1:5]
res = json.load(open(out)) if __import__("os").path.exists(out) else {}
f2p, p2p = json.load(open(f2p)), json.load(open(p2p))
ok = lambda ids: sum(res.get(i) == "passed" for i in ids) / max(len(ids), 1)
feat, reg = ok(f2p), ok(p2p)
reward = 1.0 if (feat == 1.0 and reg == 1.0) else 0.0
json.dump({"reward": reward, "feature_pass_rate": round(feat, 4), "regression_pass_rate": round(reg, 4)},
          open(logdir + "/reward.json", "w"))
print(f"feature {feat:.3f}  regression {reg:.3f}  reward {reward}")
'''

TEST_SH = '''\
#!/bin/bash
# Verifier: restores the hidden tests, runs them with the pristine pytest config, grades.
mkdir -p /logs/verifier
cd /app || exit 1
rm -rf tests && cp -r /tests/repo_tests tests
export PYTHONPATH="/tests:${PYTHONPATH:-}" FF_OUT=/logs/verifier/outcomes.json
python -m pytest -q -c /tests/pyproject.toml --rootdir /app -p ffplugin -p no:cacheprovider \\
    --tb=short tests > /logs/verifier/pytest.log 2>&1
python /tests/grade.py /logs/verifier/outcomes.json /tests/f2p.json /tests/p2p.json /logs/verifier
'''

SOLVE_SH = '''\
#!/bin/bash
# Oracle: restore the reference implementation.
cd /app && patch -p1 --no-backup-if-mismatch < /solution/reference.patch
'''

DOCKERFILE = '''\
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git patch ca-certificates \\
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
# Starting repository version = upstream baseline commit + ablation patch (see task.toml [metadata]).
RUN git clone {url} . && git checkout {sha}
COPY ablate.patch /tmp/ablate.patch
RUN patch -p1 < /tmp/ablate.patch \\
    && rm -rf .git tests docs /tmp/ablate.patch \\
    && pip install --no-cache-dir -e . pytest==9.2.0
'''


def callers(repo: Path, name: str, own_file: str, limit=5):
    short = re.escape(name.split(".")[-1])
    pat = re.compile(r"\." + short + r"\(") if "." in name else re.compile(r"(?<![\w.])" + short + r"\(")
    hits = []
    for py in sorted((repo / "src" / "click").glob("*.py")):
        for i, l in enumerate(py.read_text().splitlines(), 1):
            if pat.search(l) and not l.lstrip().startswith(("def ", "#", '"""')):
                hits.append(f"`{py.relative_to(repo)}:{i}`  `{l.strip()[:90]}`")
    return hits[:limit]


def instruction(c, tier, n_f2p, repo, sha):
    hits = callers(repo, c.qualname, c.file)
    use = "\n".join(f"- {h}" for h in hits) or "- (no direct in-library callers; exercised through the public API)"
    doc = textwrap.indent(c.doc, "> ")
    doc = "\n".join(l if l.strip() else ">" for l in doc.splitlines())
    return f"""# Implement `{c.qualname}` in click

## Context
`/app` contains the Python CLI library **click** (upstream commit `{sha[:10]}`). One feature has been
removed: `{c.qualname}` in `{c.file}` now raises `NotImplementedError`. Everything else is untouched.

## Requirements
1. Implement `{c.qualname}` so that it fulfils the documented contract below. Keep the signature unchanged.
2. Behaviour must be consistent with how the rest of the library calls it (see call sites).
3. Do not break any existing behaviour; a regression suite over the rest of the library is also run.
4. Only edit files under `src/click/`. Test files are not available and will be restored by the grader.

Signature (unchanged):
```python
{c.signature}
```

Documented contract:

{doc}

## Call sites
{use}

## Acceptance
Hidden verification runs {n_f2p} feature tests that must go from failing to passing, and the full
regression suite must keep passing. Reward is 1 only if both hold.
"""


def emit(task_dir: Path, c, tier, f2p, p2p, src_old, src_new, repo, sha, mut, idx, tests_src: Path):
    task_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("environment", "solution", "tests"):
        (task_dir / sub).mkdir(exist_ok=True)
    ablate = make_patch(c.file, src_old, src_new)
    reference = make_patch(c.file, src_new, src_old)
    (task_dir / "environment/ablate.patch").write_text(ablate)
    (task_dir / "environment/Dockerfile").write_text(DOCKERFILE.format(url=REPO_URL, sha=sha))
    (task_dir / "solution/reference.patch").write_text(reference)
    (task_dir / "solution/solve.sh").write_text(SOLVE_SH)
    (task_dir / "tests/test.sh").write_text(TEST_SH)
    (task_dir / "tests/grade.py").write_text(GRADE)
    shutil.copy(PKG / "ffplugin.py", task_dir / "tests/ffplugin.py")
    shutil.copy(repo / "pyproject.toml", task_dir / "tests/pyproject.toml")
    (task_dir / "tests/f2p.json").write_text(json.dumps(sorted(f2p), indent=0))
    (task_dir / "tests/p2p.json").write_text(json.dumps(sorted(p2p), indent=0))
    if (task_dir / "tests/repo_tests").exists():
        shutil.rmtree(task_dir / "tests/repo_tests")
    shutil.copytree(tests_src, task_dir / "tests/repo_tests",
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    (task_dir / "instruction.md").write_text(instruction(c, tier, len(f2p), repo, sha))
    (task_dir / "task.toml").write_text(f'''schema_version = "1.4"

[metadata]
difficulty = "{tier}"
category = "software-engineering"
tags = ["python", "click", "feature-implementation", "feature-ablation"]
source_repo = "{REPO_URL}"
baseline_commit = "{sha}"
target = "{c.file}::{c.qualname}"
generator = "featureforge 0.1.0"
n_feature_tests = {len(f2p)}
n_regression_tests = {len(p2p)}
mutants_killed = {mut["killed"]}
mutants_total = {mut["total"]}

[verifier]
timeout_sec = 900.0

[agent]
timeout_sec = 1800.0

[environment]
build_timeout_sec = 600.0
''')
    for f in ("solution/solve.sh", "tests/test.sh"):
        (task_dir / f).chmod(0o755)
