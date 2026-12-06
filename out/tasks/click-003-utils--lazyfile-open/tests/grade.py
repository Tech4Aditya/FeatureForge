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
