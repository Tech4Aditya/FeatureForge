import argparse, json
from pathlib import Path

from . import pipeline, report
from .pin import BASELINE_SHA


def main(argv=None):
    ap = argparse.ArgumentParser("featureforge", description="Generate verified Harbor feature-development tasks")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="run the full pipeline"); g.add_argument("--out", default="out")
    g.add_argument("--work", default=".work"); g.add_argument("-n", type=int, default=6)
    g.add_argument("--screen", type=int, default=24)
    g.add_argument("--budget", type=int, default=None, help="seconds per invocation; rerun to resume")
    v = sub.add_parser("validate", help="execute each task's solve.sh/test.sh (no-op vs oracle)")
    v.add_argument("--out", default="out"); v.add_argument("--work", default=".work")
    a = ap.parse_args(argv)
    out, work = Path(a.out), Path(a.work)
    if a.cmd == "generate":
        pipeline.run(out, work, n_tasks=a.n, screen=a.screen, budget=a.budget)
    else:
        from .validate import validate
        repo = work / "repo"
        screening = json.loads((out / "evidence/screening.json").read_text())
        vals = [validate(t, repo, BASELINE_SHA) for t in sorted((out / "tasks").iterdir())]
        report.write(out, screening, vals, BASELINE_SHA)
        for x in vals:
            print(("PASS" if x["pass"] else "FAIL"), x["task"], x["nop"], x["oracle"])
        raise SystemExit(0 if all(x["pass"] for x in vals) else 1)


if __name__ == "__main__":
    main()
