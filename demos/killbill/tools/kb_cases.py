#!/usr/bin/env python3
"""Adapter: cases/NAME.tsv + expected/NAME.tsv (Kill Bill oracle) -> .scratch/cases.jsonl + .scratch/expected.jsonl for difftest.py.
Representation only: dates are passed and compared as ISO dates (S++ Date). A missing price or end date is null:
an event without a recurring or fixed price omits that price, and an item without an end expects endDay null (the
oracle prints "-"). After the last expected item, invoiceItems.N.kind must be null, so extra items are still detected.
The S++ scratch contracts Interval and Proration are passed empty."""
import json, sys, datetime, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "grid"
E = datetime.date(1970, 1, 1)
def day(s): return s   # ISO date text: the slice uses the Date type
exp = {}
for l in open("expected/%s.tsv" % name):
    f = l.rstrip("\n").split("\t"); exp.setdefault(f[0], []).append(f)
cj, ej = open(".scratch/cases.jsonl", "w"), open(".scratch/expected.jsonl", "w")
for l in open("cases/%s.tsv" % name):
    if l[0] == "#" or not l.strip(): continue
    c = l.rstrip("\n").split("\t"); evs = []
    for e in c[6].split(";"):
        t, d, per, mode, rec, fix, bcd, ph, trial = e.split("|")
        ev = {"transition": t, "effectiveDay": day(d), "period": per, "mode": mode, "billCycleDay": int(bcd), "phaseType": ph, "trialDays": int(trial)}
        if rec != "-": ev["hasRecurring"], ev["recurringPrice"] = True, rec
        if fix != "-": ev["hasFixed"], ev["fixedPrice"] = True, fix
        evs.append(ev)
    req = {"billingContext": {"targetDay": day(c[4]), "prorationFixedDays": int(c[2]), "arrearMode": c[3], "currencyScale": 0 if c[1] == "JPY" else 2, "quantity": int(c[5])},
           "billingEvents": evs, "invoiceItems": [], "interval": {}, "proration": {}}
    cj.write(json.dumps({"id": c[0], "scenario": "generateInvoiceItems", "request": req}) + "\n")
    e = {}; n = 0
    for r in exp[c[0]]:
        if r[2] in ("NONE", "ERROR"): continue
        p = "invoiceItems.%d." % n; n += 1
        e[p + "kind"] = r[2]; e[p + "startDay"] = day(r[3]); e[p + "endDay"] = day(r[4]) if r[4] != "-" else None
        e[p + "amount"] = r[5]
        if r[2] == "RECURRING": e[p + "rate"] = r[6]
    e["invoiceItems.%d.kind" % n] = None
    ej.write(json.dumps({"id": c[0], "expect": e}) + "\n")
