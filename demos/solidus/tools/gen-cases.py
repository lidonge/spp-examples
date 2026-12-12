#!/usr/bin/env python3
"""Seeded grid for the Solidus calculators / tax / eligibility -> cases/grid.jsonl (one JSON object per case; the oracle adds the result)."""
import json, random, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root); os.makedirs("cases", exist_ok=True)
R = random.Random(20261206)
CUR = ["USD", "EUR", "GBP", "JPY", "KWD", "BHD", "CLF", "VND", "CNY", "CHF"]
def cur(): return R.choice(CUR)
def case_mix(c):  # preference currencies are free text: "usd" matches "USD" (casecmp)
    return c.lower() if R.random() < 0.25 else c
def dec(lo, hi, places):
    v = R.randint(int(lo * 10 ** places), int(hi * 10 ** places))
    s = "%.*f" % (places, v / 10 ** places)
    return s
def amt():
    t = R.random()
    if t < 0.15: return R.choice(["0", "0.00", "0.01", "0.005", "0.015", "0.025", "0.035", "0.045", "1", "0.5", "2.675", "1.005", "19.99", "100", "999.995", "1234.5678"])
    return dec(0, R.choice([20, 100, 1000, 100000]), R.choice([0, 1, 2, 2, 2, 3, 4]))
def pct():
    t = R.random()
    if t < 0.3: return R.choice(["0", "5", "7.5", "10", "12.5", "15", "20", "25", "33.333", "50", "100", "12.345", "0.5", "8.25"])
    return dec(0, 100, R.choice([0, 1, 2, 3]))
def rate():
    return R.choice(["0", "0.05", "0.0725", "0.19", "0.2", "0.0825", "0.07", "0.1", "0.15", "0.125", "0.0875", "0.23", "0.005", "0.045"]) if R.random() < 0.8 else dec(0, 0.4, R.choice([2, 3, 4]))
def tiers(valmax, n=None):
    n = R.randint(0, 4) if n is None else n
    ks = sorted({dec(1, 500, R.choice([0, 1, 2])) for _ in range(n)} - {"0", "0.0", "0.00"}, key=float)
    return {k: dec(0, valmax, R.choice([0, 1, 2])) for k in ks}
def obj(kind=None):
    k = kind or R.choice(["li", "li", "order"])
    it = amt()
    return {"kind": k, "amount": amt() if k == "li" else it, "order_currency": cur(), "item_total": it}
def pair(base):  # object currency vs preference currency: same (often) or different
    return (base, case_mix(base) if R.random() < 0.85 else cur())
cases = []
def add(kind, **kw):
    cases.append(dict(id="%s-%d" % (kind, sum(1 for c in cases if c["kind"] == kind)), kind=kind, **kw))
for _ in range(700):
    add("fpit", obj=obj(), flat_percent=pct())
for _ in range(200): add("flat_rate", has_obj=R.random() < 0.9, obj_currency=cur(), pref_amount=amt(), pref_currency=case_mix(R.choice(CUR)) if R.random() < 0.3 else None) if False else None
for _ in range(300):
    c0 = cur(); a, b = pair(c0)
    add("flat_rate", has_obj=R.random() < 0.9, obj_currency=a, pref_amount=amt(), pref_currency=b)
for _ in range(500):
    add("flexi", quantity=R.choice([0, 1, 1, 2, 3, 5, 10, 25, 100, R.randint(0, 50)]), first=amt(), additional=amt(), max_items=R.choice([0, 0, 1, 2, 3, 5, 10, 100]))
for _ in range(400): add("pol", amount=amt(), percent=pct())
for _ in range(900):
    a, b = pair(cur()); t = tiers(100)
    add("tfr", amount=amt() if R.random() < 0.7 else R.choice(list(t) + ["0", "499.99"]) if t else amt(), obj_currency=a, pref_currency=b, base_amount=amt(), tiers=t)
for _ in range(900):
    o = obj(); a, b = pair(o["order_currency"]); t = tiers(100)
    if R.random() < 0.3 and t: o["item_total"] = R.choice(list(t))
    add("tp", obj=o, base_percent=pct(), pref_currency=b, tiers=t)
    cases[-1]["obj"]["order_currency"] = a
for _ in range(2000):
    n = R.randint(1, 6); c0 = R.choice(["USD", "USD", "EUR", "JPY"]); items = []
    for _ in range(n):
        items.append({"amount": R.choice(["0", "0.00", "10", "20", "33.33", "0.01", "5.005", "-3"]) if R.random() < 0.4 else dec(0, R.choice([10, 100, 1000]), R.choice([0, 1, 2, 2, 3])),
                      "currency": c0 if R.random() < 0.95 else cur(), "actionable": R.random() < 0.8})
    tgt = None if R.random() < 0.02 else R.randrange(n)
    add("dist", pref_amount=R.choice(["0", "1", "10", "0.01", "0.005", "0.015", "100", "7.77", "0.5"]) if R.random() < 0.4 else dec(0, R.choice([5, 50, 500]), R.choice([0, 1, 2, 3, 4])),
        pref_currency=case_mix(c0) if R.random() < 0.93 else cur(), line_items=items, target=tgt, default_currency=R.choice(["USD", "USD", "USD", "JPY", "KWD"]))
def rates_pool():
    n = R.randint(1, 4)
    return [{"amount": rate(), "included": R.random() < 0.5, "active": R.random() < 0.9, "cats": sorted(R.sample([1, 2, 3], R.randint(1, 3)))} for _ in range(n)]
for _ in range(1400):
    p = rates_pool(); ci = R.randrange(len(p))
    if R.random() < 0.6:  # shared category, often a single rate
        for r in p: r["cats"] = [1]
    t = amt() if R.random() < 0.9 else "-" + amt()
    add("tax_item", rates=p, rate_idx=ci, item={"type": R.choice(["line_item", "line_item", "shipment", "shipping_rate"]), "cat": R.choice([1, 1, 2, 3]), "total_before_tax": t})
for _ in range(900):
    p = rates_pool(); ci = R.randrange(len(p))
    add("tax_order", rates=p, rate_idx=ci, line_items=[{"cat": R.choice([1, 2, 3]), "total_before_tax": amt()} for _ in range(R.randint(0, 5))])
for _ in range(500):
    a, b = pair(cur()); tot = amt()
    add("itemtotal", order_currency=a, item_total=tot, pref_amount=tot if R.random() < 0.4 else amt(), pref_currency=b, operator=R.choice(["gt", "gte"]))
for _ in range(500):
    add("minqty", line_items=[{"quantity": R.randint(0, 6), "actionable": R.random() < 0.7} for _ in range(R.randint(0, 6))], min=R.randint(1, 12))
R.shuffle(cases)
with open("cases/grid.jsonl", "w") as f:
    for c in cases: f.write(json.dumps(c) + "\n")
from collections import Counter
print(len(cases), dict(Counter(c["kind"] for c in cases)))
