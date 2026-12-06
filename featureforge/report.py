import json
from pathlib import Path


def write(out: Path, screening, validations, sha):
    ev = out / "evidence"
    (ev / "validation.json").write_text(json.dumps(validations, indent=2))
    by = {r.get("task"): r for r in screening if r.get("task")}
    L = ["# FeatureForge validation report", "", f"Baseline: pallets/click @ `{sha}`", "",
         "| Task | Tier | Feature tests | Regression tests | Mutants killed | No-op reward | Oracle reward | Pass |",
         "|---|---|---|---|---|---|---|---|"]
    for v in validations:
        r = by.get(v["task"], {})
        L.append(f"| {v['task']} | {r.get('tier')} | {r.get('f2p')} | {r.get('p2p')} | "
                 f"{r.get('mutants_killed')}/{r.get('mutants_total')} | {v['nop'].get('reward')} "
                 f"({v['nop'].get('feature_pass_rate')} feat) | {v['oracle'].get('reward')} | "
                 f"{'PASS' if v['pass'] else 'FAIL'} |")
    L += ["", "## Screening (all candidates, incl. rejected)", "", "| Candidate | Tier | F2P | Status |", "|---|---|---|---|"]
    for r in screening:
        L.append(f"| {r['id']} | {r['tier']} | {r['f2p']} | {r['status']} |")
    (ev / "REPORT.md").write_text("\n".join(L) + "\n")
