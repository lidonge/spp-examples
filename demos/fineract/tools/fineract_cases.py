#!/usr/bin/env python3
"""Adapter: cases/*.tsv + expected/*.tsv (Fineract oracle) -> .scratch/cases.jsonl + .scratch/expected.jsonl for difftest.py.
Representation only: due dates are passed and compared as ISO dates (S++ Date); the schedule starts as an empty list that the
service appends to, and "scheduleRows.N.number": None (one row beyond the last) checks that no extra row is generated."""
import json, sys, datetime, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "grid"
exp = {}
for l in open("expected/%s.tsv" % name):
    f = l.rstrip("\n").split("\t"); exp.setdefault(f[0], []).append(f)
cj, ej = open(".scratch/cases.jsonl", "w"), open(".scratch/expected.jsonl", "w")
for l in open("cases/%s.tsv" % name):
    if l[0] == "#" or not l.strip(): continue
    c = l.split(); d = datetime.date.fromisoformat(c[11]); n = int(c[3])
    req = {"loanTerms": {"principal": c[1], "annualRate": c[2], "numberOfRepayments": n, "repaymentEvery": int(c[4]), "freq": c[5], "amortization": c[6],
                         "interestMethod": c[7], "calcPeriod": c[8], "daysInMonth": c[9], "daysInYear": c[10],
                         "disbursementDate": d.isoformat()},
           "rates": {}, "scheduleRows": []}
    cj.write(json.dumps({"id": c[0], "scenario": "generateSchedule", "request": req}) + "\n")
    e = {"scheduleRows.%d.number" % len(exp[c[0]]): None}   # no row beyond the last
    for r in exp[c[0]]:
        i = int(r[1]) - 1
        e["scheduleRows.%d.number" % i] = r[1]
        e["scheduleRows.%d.dueDay" % i] = r[2]
        e["scheduleRows.%d.principal" % i] = r[3]; e["scheduleRows.%d.interest" % i] = r[4]; e["scheduleRows.%d.balance" % i] = r[5]
    ej.write(json.dumps({"id": c[0], "expect": e}) + "\n")
