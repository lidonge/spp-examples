#!/usr/bin/env python3
"""Adapter for the quantum settlement run. usage: quantum_cases.py NAME ENGINE_RESULTS.jsonl
Takes the postings the S++ engine produced (results dumped by difftest.py --dump), sorts them for settleLegs (between ordinary accounts / issued from world / burned to world),
drops self postings (a -> a moves nothing; QService rejects a self transfer by design) and derives the safety-net floor from the program (lowest balance it allows an ordinary account to reach).
Writes .scratch/qcases.jsonl (QRunner input) and .scratch/qexpect.jsonl (oracle: final balances, postings count)."""
import json, sys, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name, engine = sys.argv[1], sys.argv[2]
UNBOUNDED_FLOOR = -10 ** 50
cases = {json.loads(l)["id"]: json.loads(l) for l in open("cases/%s.jsonl" % name)}
res = [json.loads(l) for l in open(engine)]
ids = [json.loads(l)["id"] for l in open(".scratch/cases.jsonl")]
exp = {json.loads(l)["id"]: json.loads(l) for l in open("expected/%s.jsonl" % name)}
qc, qe = open(".scratch/qcases.jsonl", "w"), open(".scratch/qexpect.jsonl", "w")
n = skipped = selfposts = 0
for cid, r in zip(ids, res):
    x = exp[cid]
    if r["run"]["failure"] != "NONE" or "error" in x: skipped += 1; continue
    posts = [p for p in r["postings"] if p["source"] != "-"]
    if not posts: skipped += 1; continue
    ast = x["ast"]; c = cases[cid]
    legs = {"between": [], "issued": [], "burned": []}
    for p in posts:
        leg = {"source": p["source"], "destination": p["destination"], "asset": p["asset"], "amount": str(p["amount"])}
        if p["source"] == p["destination"]: selfposts += 1; continue
        if p["source"] == "world" and p["destination"] == "world": continue
        legs["issued" if p["source"] == "world" else "burned" if p["destination"] == "world" else "between"].append(leg)
    if not any(legs.values()): skipped += 1; continue   # only self postings: nothing to move
    floor = min([0] + [int(b["amount"]) for b in (c["balances"] or []) if b["account"] != "world"])
    for nd in ast["nodes"]:
        if nd["kind"] == "SRC_ACCOUNT" and nd["account"] != "world":
            if nd["od"] == "UNBOUNDED": floor = UNBOUNDED_FLOOR
            elif nd["od"] == "UPTO": floor = min(floor, -int(nd["limit"]))
    start = [{"address": b["account"], "asset": b["asset"], "amount": b["amount"]} for b in (c["balances"] or []) if b["account"] != "world"]
    qc.write(json.dumps(dict(id=cid, start=start, floor=str(floor), **legs)) + "\n")
    qe.write(json.dumps({"id": cid, "balances": x["balances"] or [], "legs": sum(len(v) for v in legs.values()), "start": c["balances"] or []}) + "\n"); n += 1
print("settlements", n, "skipped (engine error or no posting)", skipped, "self postings dropped", selfposts)
