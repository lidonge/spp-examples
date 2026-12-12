#!/usr/bin/env python3
"""Compare QRunner results with the oracle. usage: qdiff.py [--show N]
Checks per command: not rejected; every ordinary account balance read back from the quantum store == oracle final balance; world change == oracle world change;
conservation: per asset sum over all positions of (after - before) == 0 (world delta included, i.e. non-world sum == -world delta); """
import json, sys, collections
from decimal import Decimal
qc = {json.loads(l)["id"]: json.loads(l) for l in open(".scratch/qcases.jsonl")}
qe = {json.loads(l)["id"]: json.loads(l) for l in open(".scratch/qexpect.jsonl")}
res = [json.loads(l[8:]) for l in open(".scratch/qresults.txt") if l.startswith("@RESULT ")]
bad = collections.Counter(); show = []; checked = conserved = 0
for r in res:
    cid = r["id"]; e = qe[cid]; ok = True
    if r["rejected"]: bad["rejected"] += 1; show.append((cid, "rejected", r["message"])); continue
    oracle = {(b["account"], b["asset"]): Decimal(b["amount"]) for b in e["balances"]}
    start = {(b["account"], b["asset"]): Decimal(b["amount"]) for b in e["start"]}
    sums = collections.defaultdict(Decimal)
    for b in r["balances"]:
        k = (b["address"], b["asset"]); got = Decimal(b["amount"]); sums[b["asset"]] += got - (Decimal(b["before"]) if k[0] != "world" else 0)
        if k[0] == "world": want = oracle.get(k, Decimal(0))      # world change (oracle world starts at 0)
        else: want = oracle.get(k, start.get(k, Decimal(0)))
        if got != want: ok = False; bad["balance"] += 1; show.append((cid, k, "want", want, "got", got))
    if any(v != 0 for v in sums.values()): bad["conservation"] += 1; show.append((cid, "conservation", dict(sums)))
    else: conserved += 1
    checked += 1
print("commands %d  checked %d  conservation held %d  rejected %d  balance diffs %d" % (len(res), checked, conserved, bad["rejected"], bad["balance"]))
for s in show[:int(sys.argv[sys.argv.index("--show") + 1]) if "--show" in sys.argv else 8]: print("DIFF", *s)
sys.exit(1 if bad else 0)
