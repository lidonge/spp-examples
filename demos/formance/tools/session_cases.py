#!/usr/bin/env python3
"""Adapter: cases/NAME.jsonl -> .scratch/sess-in.jsonl (SessionRunner input). Representation only: every script is parsed by the
ORIGINAL numscript parser (oracle/ns-oracle exports the flat node table), and the parsed program becomes the request of the
generated scenario ledger.postTransaction (engine state rows + empty settlement/journal participants + metadata rows).
Balances are NOT supplied: the scenario reads them through its query service.
2026-12-10 rewrite of the S++: smaller engine state (as in ledger_cases.py) and a Settlement without counters and key fields
(the S++ uses list lengths and filters). Representation only; what session_diff.py compares is unchanged."""
import json, sys, os, subprocess
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "sessions"
EMPTY = "-"
sessions = [json.loads(l) for l in open("cases/%s.jsonl" % name)]
with open(".scratch/sess-parse.jsonl", "w") as o:
    for s in sessions:
        for i, t in enumerate(s["txs"]): o.write(json.dumps({"id": "%s/%d" % (s["session"], i), "script": t["script"], "balances": []}) + "\n")
subprocess.run(["bash", "-c", "source tools/env.sh && oracle/ns-oracle .scratch/sess-parse.jsonl .scratch/sess-ast.jsonl"], check=True)
asts = {json.loads(l)["id"]: json.loads(l) for l in open(".scratch/sess-ast.jsonl")}
RUN0 = {"stmt": 0, "cur": 0, "asset": EMPTY, "amount": "0", "failure": "NONE", "needed": "0", "available": "0"}
bad = 0
with open(".scratch/sess-in.jsonl", "w") as o:
    for s in sessions:
        txs = []
        for i, t in enumerate(s["txs"]):
            r = asts["%s/%d" % (s["session"], i)]
            if "ast" not in r: bad += 1; raise SystemExit("unparsed script %s %s" % (r["id"], r.get("error")))
            ast = r["ast"]; sends = ast["sends"]
            nodes = [{"stmt": nd["stmt"], "nodeNo": nd["id"], "parent": nd["parent"], "rank": nd["rank"], "kind": nd["kind"],
                      "account": nd["account"] or EMPTY, "overdraft": {"NONE": "NO_OVERDRAFT", "UPTO": "UP_TO"}.get(nd["od"], nd["od"]), "limit": nd["limit"], "cap": nd["cap"],
                      "isClause": bool(nd.get("isClause", False)), "isRemaining": nd["isRemaining"], "portionNum": nd["pnum"], "portionDen": nd["pden"],
                      "arg": "0", "left": "0"} for nd in ast["nodes"]]
            keys = sorted(set((a, x["asset"]) for x in sends for a in ast["accounts"]))
            run = dict(RUN0)
            req = {"run": run, "sends": [{"stmt": j + 1, "asset": x["asset"], "amount": x["amount"], "srcRoot": x["srcRoot"], "dstRoot": x["dstRoot"]} for j, x in enumerate(sends)],
                   "nodes": nodes, "balances": [{"account": a, "asset": x, "amount": "0"} for a, x in keys], "funds": [], "postings": [],
                   "settlement": {"floor": "0", "between": [], "issued": [], "burned": []},
                   "volumeFilter": {"prefix": "", "metaKey": "", "metaValue": ""}, "volumes": [], "ordinaries": [], "reserves": [], "entries": [],
                   "txMetas": [{"metaKey": k, "metaValue": v} for k, v in sorted(t["metadata"].items())],
                   "accountMetas": [{"address": a, "metaKey": k, "metaValue": v} for a, m in sorted(t["accountMetadata"].items()) for k, v in sorted(m.items())]}
            txs.append({"request": req})
        o.write(json.dumps({"session": s["session"], "txs": txs, "queries": s["queries"]}) + "\n")
print("sessions", len(sessions), "transactions", sum(len(s["txs"]) for s in sessions))
