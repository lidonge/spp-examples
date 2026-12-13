#!/usr/bin/env python3
"""Adapter: cases/NAME.jsonl + expected/NAME.jsonl (oracle: original OFBiz BOMTree/BOMNode) -> .scratch/cases.jsonl + .scratch/expected.jsonl (+ .scratch/classified.txt) for tools/difftest.py.
Representation only: product / BOM line / rule rows as in the fixture (a BOM line without a quantity is sent with hasQuantity false; a null scrap and a null rule quantity are sent as 0,
which the original treats exactly like null; a null rule string is an empty string); the node, line and sum lists start empty and the S++ appends to them.
The printed lines and the sums are compared row by row, with a "no row beyond the last" expectation (lines.N.partNo / sums.N.partNo: None) so that extra rows are detected.
The oracle's NullPointerExceptions are mapped to the named outcomes by the stack frame that threw (BOMNode.<init> = DANGLING_COMPONENT, BOMNode.configurator = RULE_DISCARD); those cases are listed in classified.txt."""
import json, sys, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "grid"
stride = int(sys.argv[2]) if len(sys.argv) > 2 else 1          # stratified sample: every stride-th case
cases = {}
for l in open("cases/%s.jsonl" % name):
    d = json.loads(l); cases[d["id"]] = d
cj, ej, cl = open(".scratch/cases.jsonl", "w"), open(".scratch/expected.jsonl", "w"), open(".scratch/classified.txt", "w")
import datetime
def iso(n): return (datetime.date(1970, 1, 1) + datetime.timedelta(days=n)).isoformat()
def z(v): return "" if v is None else v
def dec(v): return "0" if v is None else v
RUN0 = {"productId": "", "bomType": "", "day": None, "rootQuantity": "0", "excludeWips": False, "mode": 0, "failure": "NONE", "virtualSeen": False, "rootForRules": ""}
REN = {'productId': 'partNo', 'productTypeId': 'partType', 'featureId': 'feature', 'ruleSeqId': 'ruleSeq', 'substId': 'substPart', }
def ren(o):
    if isinstance(o, dict): return {REN.get(k, k) if k not in ("productIdTo",) else k: ren(v) for k, v in o.items()}
    if isinstance(o, list): return [ren(x) for x in o]
    return o
n = 0; k = 0
for l in open("expected/%s.jsonl" % name):
    r = json.loads(l); c = cases[r["id"]]; k += 1
    if stride > 1 and k % stride: continue
    n += 1; q = c["query"]
    run = dict(RUN0, productId=q["productId"], bomType=q["bomType"], day=iso(q["day"]), rootQuantity=q["rootQuantity"], excludeWips=q["excludeWips"], mode=q["type"])
    parts = [{"productId": p["id"], "isVirtual": p["virtual"], "productTypeId": p["type"]} for p in c["products"]]
    assocs = [{"productId": a["productId"], "productIdTo": a["productIdTo"], "assocType": a["type"], "fromDay": None if a["fromDay"] is None else iso(a["fromDay"]), "thruDay": None if a["thruDay"] is None else iso(a["thruDay"]),
               "seq": a["seq"], "hasQuantity": a["quantity"] is not None, "quantity": a["quantity"], "scrap": dec(a["scrap"])} for a in c["assocs"]]
    rules = [{"productId": z(x["productId"]), "productIdFor": z(x["productIdFor"]), "productIdIn": z(x["productIdIn"]), "productFeature": z(x["productFeature"]), "ruleOperator": z(x["ruleOperator"]), "productIdInSubst": z(x["productInSubst"] if "productInSubst" in x else x["productIdInSubst"]),
              "quantity": dec(x["quantity"]), "ruleSeqId": z(x["ruleSeqId"]), "fromDay": None if x["fromDay"] is None else iso(x["fromDay"]), "thruDay": None if x["thruDay"] is None else iso(x["thruDay"])} for x in c["rules"]]
    feats = [{"featureId": f} for f in c["features"]]
    e = {}; st = r["status"]
    nlines = len(r.get("nodes", [])); nsums = len(r.get("sums", {}))
    if st == "OK":
        e["run.failure"] = "NONE"; e["run.virtualSeen"] = not r["configured"]
        for i, nd in enumerate(r["nodes"]):
            e["lines.%d.productId" % i] = nd["product"]; e["lines.%d.depth" % i] = nd["depth"]; e["lines.%d.quantity" % i] = nd["quantity"]
            e["lines.%d.multiplier" % i] = nd["multiplier"]; e["lines.%d.scrap" % i] = nd["scrap"]; e["lines.%d.subst" % i] = nd["subst"]; e["lines.%d.rule" % i] = nd["rule"]
        e["lines.%d.productId" % nlines] = None
        for i, (p, v) in enumerate(r["sums"].items()): e["sums.%d.productId" % i] = p; e["sums.%d.quantity" % i] = v
        e["sums.%d.productId" % nsums] = None
    elif st == "NO_ROOT": e["run.failure"] = "NO_ROOT"
    elif st == "NPE":
        e["run.failure"] = {"BOMNode.<init>": "DANGLING_COMPONENT", "BOMNode.configurator": "RULE_DISCARD"}[r["npeAt"]]; cl.write(r["id"] + "\n")
    else: raise SystemExit("oracle error case %s: %s" % (r["id"], r.get("error")))
    cj.write(json.dumps({"id": r["id"], "scenario": "explodeBom", "request": ren({"run": run, "parts": parts, "assocs": assocs, "mfgRules": rules, "features": feats, "nodes": [], "lines": [], "sums": []})}) + "\n")
    ej.write(json.dumps({"id": r["id"], "expect": {k.replace(".productId", ".partNo"): v for k, v in e.items()}}) + "\n")

print("cases", n)
