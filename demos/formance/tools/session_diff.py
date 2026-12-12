#!/usr/bin/env python3
"""Compares the S++ session results (.scratch/sess-out.jsonl) with the original ledger (expected/NAME.jsonl).
Per transaction: committed or not, the error class, the transaction id, every posting. Per session: account volumes
(input/output/balance per account and asset), aggregate volumes (all, by address prefix, by account metadata), grouped
volumes, transaction ids by metadata. Also checks, on the S++ side only, the quantum store against the journal
(balance of every position == input - output) and conservation (all balances of an asset sum to 0, world included)."""
import json, sys, os, re
from decimal import Decimal
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "sessions"
exp = {json.loads(l)["session"]: json.loads(l) for l in open("expected/%s.jsonl" % name)}
got = [json.loads(l[8:], parse_float=Decimal) for l in open(".scratch/sess-out.jsonl") if l.startswith("@RESULT ")]
ERR = {"MISSING_FUNDS": "INSUFFICIENT_FUNDS", "INVALID_ALLOTMENT_SUM": "NUMSCRIPT_EXECUTION_ERROR", "INVALID_REMAINING": "NUMSCRIPT_EXECUTION_ERROR"}
def n(x): return str(Decimal(str(x)).normalize()) if x not in (None, "") else x
def vrows(rows, with_addr=False, group=False):
    return sorted(((r["address"],) if with_addr else ()) + ((r["groupPrefix"] or "",) if group else ()) + (r["asset"], n(r["input"]), n(r["output"]), n(r["balance"])) for r in rows)
stats = dict(sessions=0, txs=0, committed=0, failed=0, postings=0, fields=0, diffs=0, quantum_positions=0, quantum_diffs=0, conservation_breaks=0, rejected_by_bounds=0)
errs = {}; shown = 0
def diff(where, want, have):
    global shown
    stats["fields"] += 1
    if want != have:
        stats["diffs"] += 1
        if shown < 12: print("DIFF", where, "expected", str(want)[:300], "got", str(have)[:300]); shown += 1
for g in got:
    e = exp[g["session"]]; stats["sessions"] += 1
    for i, (te, tg) in enumerate(zip(e["txs"], g["txs"])):
        stats["txs"] += 1; w = "%s tx%d" % (g["session"], i)
        if tg["failure"] == "REJECTED" and "EMPTY_TRANSACTION" in tg.get("message", ""): kind = "VALIDATION"
        elif tg["failure"] == "REJECTED" and "DUPLICATE_REMAINING" in tg.get("message", ""): kind = "NUMSCRIPT_COMPILE_ERROR"
        elif tg["failure"] == "REJECTED": kind = "REJECTED:" + tg.get("message", "")[:120]; stats["rejected_by_bounds"] += 1
        elif tg["failure"] != "NONE": kind = ERR.get(tg["failure"], tg["failure"])
        else: kind = None
        if "error" in te:
            stats["failed"] += 1; errs[te["error"]] = errs.get(te["error"], 0) + 1
            diff(w + " error", te["error"], kind)
            if te["error"] == "INSUFFICIENT_FUNDS" and kind == "INSUFFICIENT_FUNDS":
                m = re.search(r'amount="(\d+)".*balance="(-?\d+)"', te["message"])
                diff(w + " needed/available", (n(m.group(1)), n(m.group(2))), (n(tg["needed"]), n(tg["available"])))
        else:
            stats["committed"] += 1; stats["postings"] += len(te["postings"])
            diff(w + " outcome", None, kind)
            diff(w + " id", te["id"], tg.get("id"))
            diff(w + " postings", [(p["source"], p["destination"], p["asset"], n(p["amount"])) for p in te["postings"]],
                 [(p["source"], p["destination"], p["asset"], n(p["amount"])) for p in tg["postings"]])
    diff(g["session"] + " tx count", len(e["txs"]), len(g["txs"]))
    diff(g["session"] + " accounts", vrows(e["accounts"], True), vrows(g["accounts"], True))
    for k, rows in e["aggregate"].items(): diff(g["session"] + " aggregate " + k, vrows(rows), vrows(g["aggregate"][k]))
    diff(g["session"] + " grouped", vrows(e["grouped"], group=True), vrows(g["grouped"], group=True))
    for k, ids in e["txByMeta"].items(): diff(g["session"] + " txByMeta " + k, ids, g["txByMeta"][k])
    bal = {(r["address"], r["asset"]): Decimal(str(r["balance"])) for r in g["accounts"]}
    total = {}
    for q in g["quantum"]:
        stats["quantum_positions"] += 1
        qb = Decimal("0") if q["balance"] == "none" else Decimal(q["balance"])
        if qb != bal[(q["address"], q["asset"])]:
            stats["quantum_diffs"] += 1
            if shown < 12: print("QUANTUM", g["session"], q, "journal", bal[(q["address"], q["asset"])]); shown += 1
        total[q["asset"]] = total.get(q["asset"], 0) + qb
    stats["conservation_breaks"] += sum(1 for v in total.values() if v != 0)
print(" ".join("%s %d" % kv for kv in stats.items()))
print("oracle errors by code:", errs)
sys.exit(1 if stats["diffs"] or stats["quantum_diffs"] or stats["conservation_breaks"] else 0)
