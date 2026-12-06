"""Stage 6: validate every generated package by *executing* its own solve.sh / test.sh the way Harbor does.
(Docker is not required: /app, /tests, /solution, /logs are materialised on the host.)"""
import json, os, shutil, subprocess, sys, tomllib
from pathlib import Path

ROOTS = ["/app", "/tests", "/solution", "/logs"]


def _reset():
    for r in ROOTS:
        shutil.rmtree(r, ignore_errors=True)
    os.makedirs("/logs/verifier")


def _run(cmd, **kw):
    env = dict(os.environ, PYTHONPATH="/app/src")
    return subprocess.run(cmd, shell=True, cwd="/app", env=env, capture_output=True, text=True, **kw)


def _reward():
    p = Path("/logs/verifier/reward.json")
    return json.loads(p.read_text()) if p.exists() else {"reward": None}


def structure(task: Path):
    errs = []
    for f in ["task.toml", "instruction.md", "environment/Dockerfile", "solution/solve.sh", "tests/test.sh"]:
        if not (task / f).exists():
            errs.append(f"missing {f}")
    try:
        from harbor.models.task.config import TaskConfig
        TaskConfig.model_validate_toml((task / "task.toml").read_text())
    except Exception as e:  # noqa
        errs.append(f"TaskConfig: {e}")
    tomllib.loads((task / "task.toml").read_text())
    return errs


def validate(task: Path, repo: Path, sha: str):
    task, repo = Path(task).resolve(), Path(repo).resolve()
    res = {"task": task.name, "structure_errors": structure(task)}
    _reset()
    os.makedirs("/app", exist_ok=True)
    subprocess.run(f"git -C {repo} archive {sha} | tar -x -C /app", shell=True, check=True)
    p = _run(f"patch -p1 < {task}/environment/ablate.patch")
    res["ablate_patch_applies"] = p.returncode == 0
    _run("rm -rf .git tests docs")
    shutil.copytree(task / "tests", "/tests")
    shutil.copytree(task / "solution", "/solution")
    res["agent_view_clean"] = not Path("/app/tests").exists() and not Path("/app/.git").exists()

    _run("bash /tests/test.sh"); nop = _reward()
    res["nop"] = nop
    s = _run("bash /solution/solve.sh"); res["solve_exit"] = s.returncode
    _run("bash /tests/test.sh"); o1 = _reward()
    _run("bash /tests/test.sh"); o2 = _reward()
    res["oracle"], res["oracle_rerun"] = o1, o2
    res["deterministic"] = o1 == o2
    res["pass"] = (not res["structure_errors"] and res["ablate_patch_applies"] and res["agent_view_clean"]
                   and nop.get("reward") == 0.0 and nop.get("feature_pass_rate", 1) < 1.0
                   and o1.get("reward") == 1.0 and res["deterministic"] and res["solve_exit"] == 0)
    _reset()
    for r in ROOTS:
        shutil.rmtree(r, ignore_errors=True)
    return res
