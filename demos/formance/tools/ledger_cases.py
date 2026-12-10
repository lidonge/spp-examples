#!/usr/bin/env python3
"""Adapter: cases/NAME.jsonl + expected/NAME.jsonl (oracle: original numscript interpreter + its parsed AST) -> .scratch/cases.jsonl + .scratch/expected.jsonl for tools/difftest.py.
Representation only: the parsed program arrives as flat node rows (from the Go parser), the balance rows are those of the accounts the program mentions (and of the starting balances),
queue / posting rows are fixed blocks with a sentinel "-" for unused rows. Compared: failure code (+ needed/available for MISSING_FUNDS) or every posting row and every balance row."""
import json, sys, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "grid"
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 0
EMPTY = "-"
cases = {}
for l in open("cases/%s.jsonl" % name):
    d = json.loads(l); cases[d["id"]] = d
cj, ej = open(".scratch/cases.jsonl", "w"), open(".scratch/expected.jsonl", "w")
RUN0 = {"stmtCount": 0, "stmt": 0, "cur": 0, "goingUp": False, "done": False, "ret": "0", "asset": EMPTY, "amount": "0", "failure": "NONE", "needed": "0", "available": "0",
        "fundCount": 0, "postingCount": 0, "wantRank": 0, "childNode": 0, "childCap": "0", "childArg": "0", "childPart": "0", "childIsClause": False, "hasChild": False,
        "curKind": "SRC_ACCOUNT", "curParent": 0, "curRank": 0, "curChildCount": 0, "curNextRank": 0, "curAccount": EMPTY, "curOverdraft": "NO_OVERDRAFT",
        "curLimit": "0", "curCap": "0", "curArg": "0", "curLeft": "0", "sumNum": "0", "sumDen": "1", "allocated": "0", "delta": "0", "payer": EMPTY, "payee": EMPTY, "kept": False}
n = 0
for l in open("expected/%s.jsonl" % name):
    r = json.loads(l); c = cases[r["id"]]
    if r.get("error", {}).get("kind") in ("PARSE", "UNSUPPORTED"): continue
    n += 1
    if limit and n > limit: break
    ast = r["ast"]; sends = ast["sends"]
    nodes = []
    for nd in ast["nodes"]:
        nodes.append({"stmt": nd["stmt"], "nodeNo": nd["id"], "parent": nd["parent"], "rank": nd["rank"], "childCount": nd["childCount"], "kind": nd["kind"],
                      "account": nd["account"] or EMPTY, "overdraft": {"NONE": "NO_OVERDRAFT", "UPTO": "UP_TO"}.get(nd["od"], nd["od"]), "limit": nd["limit"], "cap": nd["cap"],
                      "isClause": bool(nd.get("isClause", False)), "isRemaining": nd["isRemaining"], "portionNum": nd["pnum"], "portionDen": nd["pden"],
                      "part": "0", "arg": "0", "left": "0", "nextRank": 0})
    srows = [{"stmt": i + 1, "asset": s["asset"], "amount": s["amount"], "srcRoot": s["srcRoot"], "dstRoot": s["dstRoot"]} for i, s in enumerate(sends)]
    keys = set((b["account"], b["asset"]) for b in (c["balances"] or []))
    for s in sends:
        for a in ast["accounts"]: keys.add((a, s["asset"]))
    if "balances" in r:
        for b in (r["balances"] or []): keys.add((b["account"], b["asset"]))
    start = {(b["account"], b["asset"]): b["amount"] for b in c["balances"]}
    keys = sorted(keys)
    brows = [{"account": a, "asset": s, "amount": start.get((a, s), "0")} for a, s in keys]
    pulls = sum(1 for nd in ast["nodes"] if nd["kind"] == "SRC_ACCOUNT") + 2
    funds = []
    postings = []
    run = dict(RUN0); run["stmtCount"] = len(sends)
    cj.write(json.dumps({"id": r["id"], "scenario": "executeNumscript", "request": {"run": run, "sends": srows, "nodes": nodes, "balances": brows, "funds": funds, "postings": postings}}) + "\n")
    e = {}
    if "error" in r:
        k = r["error"]["kind"]; e["run.failure"] = k
        if k == "MISSING_FUNDS": e["run.needed"] = r["error"]["needed"]; e["run.available"] = r["error"]["available"]
    else:
        e["run.failure"] = "NONE"
        ps = r["postings"] or []
        for i, p in enumerate(ps):
            e["postings.%d.source" % i] = p["source"]; e["postings.%d.destination" % i] = p["destination"]; e["postings.%d.asset" % i] = p["asset"]; e["postings.%d.amount" % i] = p["amount"]
        e["postings.%d.source" % len(ps)] = None
        final = {(b["account"], b["asset"]): b["amount"] for b in (r["balances"] or [])}
        for i, (a, s) in enumerate(keys):
            e["balances.%d.account" % i] = a; e["balances.%d.amount" % i] = final.get((a, s), start.get((a, s), "0"))
    ej.write(json.dumps({"id": r["id"], "expect": e}) + "\n")
print("cases", n)
