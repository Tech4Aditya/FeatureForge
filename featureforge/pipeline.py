import json, shutil, time
from pathlib import Path

from . import candidates as cd
from .ablate import ablate_text
from .emit import emit
from .mutate import mutants
from .pin import BASELINE_SHA, pin
from .profile import baseline_outcomes, line_to_tests
from .runner import run_pytest


def _slug(s):
    return "".join(ch if ch.isalnum() else "-" for ch in s).strip("-").lower()


def run(out: Path, work: Path, n_tasks=6, screen=30, min_f2p=3, max_f2p=60, min_mut=0.5, log=print, budget=None):
    t0 = time.time()
    work.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    repo = pin(work)
    log(f"[1/6] pinned baseline {BASELINE_SHA[:10]}")
    pc = work / "profile.json"
    if pc.exists():
        j = json.loads(pc.read_text())
        passing = set(j["passing"])
        cov = {f: {int(l): set(t) for l, t in m.items()} for f, m in j["cov"].items()}
    else:
        passing, _ = baseline_outcomes(repo)
        cov = line_to_tests(repo, work)
        pc.write_text(json.dumps({"passing": sorted(passing),
                                  "cov": {f: {l: sorted(t) for l, t in m.items()} for f, m in cov.items()}}))
    log(f"[2/6] baseline: {len(passing)} stable passing tests (profile cached)")
    cands = cd.find(repo, cov)
    pool = cd.sample(cands, total=screen)
    log(f"[3/6] {len(cands)} ablatable features found, screening {len(pool)}")

    records, accepted = [], []
    cache_f = work / "screen_cache.json"
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    for c in pool:
        if c.id in cache:
            e = cache[c.id]
            records.append(e["rec"])
            if e["rec"]["status"] == "accepted":
                path = repo / c.file
                old = path.read_text()
                accepted.append((c, e["f2p"], e["p2p"], old, ablate_text(old, c), e["mut"]))
            continue
        if budget and time.time() - t0 > budget:
            log("   (time budget reached - rerun the same command to resume)")
            return None, records
        path = repo / c.file
        old = path.read_text()
        new = ablate_text(old, c)
        rec = {"id": c.id, "file": c.file, "n_lines": c.n_lines, "tier": cd.tier(c), "covering_tests": len(c.tests)}
        path.write_text(new)
        try:
            res = run_pytest(repo)
        finally:
            path.write_text(old)
        f2p = sorted(t for t in passing if res.get(t) != "passed")
        p2p = sorted(t for t in passing if res.get(t) == "passed")
        rec.update(f2p=len(f2p), p2p=len(p2p))
        if not (min_f2p <= len(f2p) <= max_f2p):
            rec["status"] = f"rejected: {len(f2p)} feature tests outside [{min_f2p},{max_f2p}]"
            records.append(rec); cache[c.id] = {"rec": rec}; cache_f.write_text(json.dumps(cache)); log("   x", c.id, rec["status"]); continue
        # mutation check of the reference against feature tests
        killed = total = 0
        survivors = []
        for desc, msrc in mutants(old, c.qualname):
            path.write_text(msrc)
            try:
                r = run_pytest(repo, targets=f2p, timeout=120)
            finally:
                path.write_text(old)
            total += 1
            if any(r.get(t) != "passed" for t in f2p):
                killed += 1
            else:
                survivors.append(desc)
        rec.update(mutants_total=total, mutants_killed=killed, survivors=survivors)
        mut = {"killed": killed, "total": total}
        if total == 0 or killed / total < min_mut:
            rec["status"] = f"rejected: weak feature tests (killed {killed}/{total} mutants)"
            records.append(rec); cache[c.id] = {"rec": rec}; cache_f.write_text(json.dumps(cache))
            log("   x", c.id, rec["status"]); continue
        rec["status"] = "accepted"
        records.append(rec)
        cache[c.id] = {"rec": rec, "f2p": f2p, "p2p": p2p, "mut": mut}; cache_f.write_text(json.dumps(cache))
        accepted.append((c, f2p, p2p, old, new, mut))
        log(f"   ok {c.id}: F2P={len(f2p)} P2P={len(p2p)} mutants {killed}/{total}")
    log(f"[4/6] accepted {len(accepted)}/{len(pool)}")

    # diversity-aware selection: distinct module + tier first, then best mutation score
    accepted.sort(key=lambda a: (a[5]["total"] < 4, -a[5]["killed"] / a[5]["total"], -a[5]["total"]))
    chosen, seen = [], set()
    for a in accepted:
        key = (a[0].file, cd.tier(a[0]))
        if key not in seen and len(chosen) < n_tasks:
            chosen.append(a); seen.add(key)
    for a in accepted:
        if len(chosen) < n_tasks and a not in chosen:
            chosen.append(a)
    tasks_dir = out / "tasks"
    if tasks_dir.exists():
        shutil.rmtree(tasks_dir)
    ids = []
    for i, (c, f2p, p2p, old, new, mut) in enumerate(chosen, 1):
        tid = f"click-{i:03d}-{_slug(c.id)}"
        emit(tasks_dir / tid, c, cd.tier(c), f2p, p2p, old, new, repo, BASELINE_SHA, mut, i, repo / "tests")
        ids.append(tid)
        for r in records:
            if r["id"] == c.id:
                r["task"] = tid
    log(f"[5/6] emitted {len(ids)} Harbor tasks -> {tasks_dir}")
    ev = out / "evidence"
    ev.mkdir(exist_ok=True)
    (ev / "screening.json").write_text(json.dumps(records, indent=2))
    log(f"[6/6] done in {time.time()-t0:.0f}s")
    return ids, records
