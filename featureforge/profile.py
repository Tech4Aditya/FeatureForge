"""Stage 1: baseline profile = which tests execute which source lines (coverage dynamic contexts)."""
import os, subprocess, sys
from collections import defaultdict
from pathlib import Path

from .runner import run_pytest


def baseline_outcomes(repo):
    """Two clean runs; keep only tests that pass both times (drops env-dependent and flaky tests)."""
    a, b = run_pytest(repo), run_pytest(repo)
    return {k for k, v in a.items() if v == "passed" and b.get(k) == "passed"}, a


def line_to_tests(repo: Path, work: Path):
    from coverage import CoverageData
    covfile = work.resolve() / ".coverage"
    if covfile.exists():
        covfile.unlink()
    env = dict(os.environ, PYTHONPATH=str(repo / "src"), COVERAGE_FILE=str(covfile))
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--cov=click",
                    "--cov-context=test", "--cov-report="], cwd=repo, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    data = CoverageData(basename=str(covfile))
    data.read()
    out = {}
    for f in data.measured_files():
        rel = Path(os.path.relpath(f, repo)).as_posix()
        if not rel.startswith("src/click") or "/__" in rel:
            continue
        m = defaultdict(set)
        for line, ctxs in data.contexts_by_lineno(f).items():
            for c in ctxs:
                if c.endswith("|run"):
                    m[line].add(c[:-4])
        out[rel] = m
    return out
