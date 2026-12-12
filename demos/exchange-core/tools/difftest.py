#!/usr/bin/env python3
"""tools/difftest.py EXPECTED ACTUAL [--show N] [--classified FILE]: compares, per sequence, every command's result code, matcher events and every
user's base/quote balance, then the open orders and the collected fees. Exit 0 = no unexplained difference.
--classified: lines 'CODE case-id' of deliberate departures (not counted as differences)."""
import json, sys
args = sys.argv[1:]; show = 5; cls = {}; only = None
if "--show" in args: i = args.index("--show"); show = int(args[i + 1]); del args[i:i + 2]
if "--fields" in args: i = args.index("--fields"); only = set(args[i + 1].split(",")); del args[i:i + 2]
if "--classified" in args:
    i = args.index("--classified"); f = args[i + 1]; del args[i:i + 2]
    for l in open(f):
        if l.strip(): code, cid = l.split()[:2]; cls[cid] = code
exp = {}
for l in open(args[0]):
    d = json.loads(l); exp[d["id"]] = d
act = {}
for l in open(args[1]):
    d = json.loads(l); act[d["id"]] = d
cases = fields = diff_cases = diff_fields = classified = cmds = mism = 0; shown = 0
for cid, e in exp.items():
    cases += 1; a = act.get(cid); bad = []
    if a is None: bad.append("missing")
    else:
        mism += a.get("storeMismatch", 0)
        for k, (se, sa) in enumerate(zip(e["steps"], a["steps"])):
            cmds += 1
            for key in ("code", "ev", "bal"):
                if only and key not in only: continue
                fields += 1
                if se[key] != sa[key]: bad.append("step %d %s: expected %s got %s" % (k, key, se[key], sa[key]))
        if len(e["steps"]) != len(a["steps"]): bad.append("steps %d vs %d" % (len(e["steps"]), len(a["steps"])))
        for key in ("orders", "fees"):
            if only and key not in only: continue
            fields += 1
            if e[key] != a[key]: bad.append("%s: expected %s got %s" % (key, e[key], a[key]))
    if bad:
        if cid in cls: classified += 1; continue
        diff_cases += 1; diff_fields += len(bad)
        if shown < show:
            shown += 1; print("DIFF", cid, "|", " ; ".join(bad[:3]))
print("cases %d  commands %d  fields compared %d  differing cases %d  differing fields %d  classified %d  store mismatches %d" % (cases, cmds, fields, diff_cases, diff_fields, classified, mism))
sys.exit(1 if diff_cases or (mism and not only) else 0)
