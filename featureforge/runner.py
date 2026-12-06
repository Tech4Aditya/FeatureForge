import json, os, subprocess, sys, tempfile
from pathlib import Path

PLUGIN_DIR = str(Path(__file__).parent)


def run_pytest(repo, targets=(), timeout=600, extra=()):
    """Run pytest inside `repo` against repo/src; return {nodeid: outcome}."""
    repo = Path(repo)
    out = tempfile.mktemp(suffix=".json")
    env = dict(os.environ, FF_OUT=out,
               PYTHONPATH=os.pathsep.join([str(repo / "src"), PLUGIN_DIR]))
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "ffplugin", "-p", "no:cacheprovider",
           "--tb=no", *extra, *targets]
    try:
        subprocess.run(cmd, cwd=repo, env=env, timeout=timeout,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return {}
    try:
        return json.loads(Path(out).read_text())
    except FileNotFoundError:
        return {}
    finally:
        if os.path.exists(out):
            os.remove(out)
