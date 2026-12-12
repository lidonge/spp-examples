#!/usr/bin/env python3
"""Deterministic case grid for the Kill Bill invoice generator slice -> cases/grid.tsv
Columns: id currency prorationFixedDays inArrearMode targetDate quantity events ; events = ';'-joined TYPE|date|PERIOD|MODE|recurring|fixed|bcd|PHASE|trialDays
Families: S single start x full factorial; C start+cancel; P start+plan change; T trial (fixed price) then evergreen, optionally cancelled; B bill cycle day change."""
import datetime, itertools, os, random
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
rnd = random.Random(20261206)
D = datetime.date
def ds(d): return d.isoformat()
def ev(t, d, per, mode, rec="-", fix="-", bcd=1, ph="EVERGREEN", trial=0): return "|".join([t, ds(d), per, mode, rec, fix, str(bcd), ph, str(trial)])
PERIODS = ["DAILY", "WEEKLY", "BIWEEKLY", "THIRTY_DAYS", "MONTHLY", "BIMESTRIAL", "QUARTERLY", "BIANNUAL", "ANNUAL"]
MONTHLY_BASED = {"MONTHLY", "BIMESTRIAL", "QUARTERLY", "BIANNUAL", "ANNUAL"}
MODES = ["IN_ADVANCE", "IN_ARREAR"]
STARTS = [D(2024, 1, 31), D(2024, 2, 29), D(2024, 3, 15), D(2025, 8, 1), D(2024, 12, 17), D(2023, 5, 30)]
PRICES = {"USD": ["9.99", "100.00", "29.95", "0.99"], "JPY": ["1000", "3333", "480"]}
def pick_bcd(per, start):
    return rnd.choice([start.day, 1, 15, 28, 31, 10]) if per in MONTHLY_BASED else start.day
def span(per):  # days a plan period lasts roughly, to keep item counts within the S++ row budget
    return {"DAILY": 1, "WEEKLY": 7, "BIWEEKLY": 14, "THIRTY_DAYS": 30, "MONTHLY": 30, "BIMESTRIAL": 61, "QUARTERLY": 91, "BIANNUAL": 182, "ANNUAL": 365}[per]
def cur_price(cur): return rnd.choice(PRICES[cur])
cases = []
def add(cur, fixed, arrear, target, qty, events): cases.append((cur, fixed, arrear, ds(target), qty, ";".join(events)))
def tgt_offsets(per, k=6):
    s = span(per); lim = min(40 * s, 400) if per != "DAILY" else 40
    return sorted({-1, 0, 1} | {rnd.randint(2, lim) for _ in range(k)})
# S: single start
for per, mode, start in itertools.product(PERIODS, MODES, STARTS):
    bcds = sorted({start.day, 1, 15, 31}) if per in MONTHLY_BASED else [start.day]
    for bcd in bcds:
        for off in tgt_offsets(per, 4):
            cur = rnd.choice(["USD", "USD", "JPY"]); add(cur, rnd.choice([0, 30]), rnd.choice(["DEFAULT", "GREEDY"]), start + datetime.timedelta(off), rnd.choice([1, 1, 2, 3]),
                                                       [ev("CREATE", start, per, mode, cur_price(cur), "-", bcd)])
# C: cancel
for _ in range(1800):
    per = rnd.choice(PERIODS); mode = rnd.choice(MODES); start = rnd.choice(STARTS); bcd = pick_bcd(per, start); cur = rnd.choice(["USD", "USD", "JPY"])
    s = span(per); c = rnd.randint(0, min(12 * s, 380) if per != "DAILY" else 30)
    cd = start + datetime.timedelta(c); t = cd + datetime.timedelta(rnd.choice([-3, -1, 0, 0, 1, 5, rnd.randint(2, min(10 * s, 300) if per != "DAILY" else 20)]))
    if t < start: t = start
    add(cur, rnd.choice([0, 30]), rnd.choice(["DEFAULT", "GREEDY"]), t, rnd.choice([1, 2]),
        [ev("CREATE", start, per, mode, cur_price(cur), "-", bcd), ev("CANCEL", cd, "NO_BILLING_PERIOD", mode, "-", "-", bcd)])
# P: plan change (the new plan may differ in period, billing mode, price, bill cycle day)
for _ in range(2200):
    pa, pb = rnd.choice(PERIODS), rnd.choice(PERIODS); ma, mb = rnd.choice(MODES), rnd.choice(MODES); start = rnd.choice(STARTS); cur = rnd.choice(["USD", "USD", "JPY"])
    bcda = pick_bcd(pa, start); s = span(pa)
    c = rnd.randint(0, min(10 * s, 330) if pa != "DAILY" else 25); cd = start + datetime.timedelta(c)
    bcdb = bcda if rnd.random() < 0.6 else pick_bcd(pb, cd)
    evs = [ev("CREATE", start, pa, ma, cur_price(cur), "-", bcda), ev("CHANGE", cd, pb, mb, cur_price(cur), "-", bcdb)]
    last = cd
    if rnd.random() < 0.3:  # then cancel
        c2 = rnd.randint(0, min(8 * span(pb), 250) if pb != "DAILY" else 20); last = cd + datetime.timedelta(c2)
        evs.append(ev("CANCEL", last, "NO_BILLING_PERIOD", mb, "-", "-", bcdb))
    t = last + datetime.timedelta(rnd.choice([-2, 0, 0, 3, rnd.randint(1, min(8 * span(pb), 250) if pb != "DAILY" else 20)]))
    if t < cd: t = cd
    add(cur, rnd.choice([0, 30]), rnd.choice(["DEFAULT", "GREEDY"]), t, rnd.choice([1, 2]), evs)
# T: trial with a fixed price, then evergreen
for _ in range(1200):
    per = rnd.choice(["WEEKLY", "THIRTY_DAYS", "MONTHLY", "QUARTERLY", "ANNUAL"]); mode = rnd.choice(MODES); start = rnd.choice(STARTS); bcd = pick_bcd(per, start); cur = rnd.choice(["USD", "JPY"])
    td = rnd.choice([0, 7, 14, 30]); pd = start + datetime.timedelta(td)
    fixed = rnd.choice(["0.00" if cur == "USD" else "0", cur_price(cur)])
    evs = [ev("CREATE", start, "NO_BILLING_PERIOD", mode, "-", fixed, bcd, "TRIAL", td), ev("PHASE", pd, per, mode, cur_price(cur), "-", bcd)]
    last = pd
    if rnd.random() < 0.3:
        last = pd + datetime.timedelta(rnd.randint(0, min(6 * span(per), 200))); evs.append(ev("CANCEL", last, "NO_BILLING_PERIOD", mode, "-", "-", bcd))
    t = last + datetime.timedelta(rnd.choice([-5, 0, 3, rnd.randint(1, min(6 * span(per), 200))]))
    if t < start: t = start
    add(cur, rnd.choice([0, 30]), rnd.choice(["DEFAULT", "GREEDY"]), t, rnd.choice([1, 2]), evs)
# B: bill cycle day change (same plan, new bill cycle day), optionally cancelled; BCD_CHANGE events never produce fixed items
for _ in range(700):
    per = rnd.choice(["MONTHLY", "BIMESTRIAL", "QUARTERLY", "BIANNUAL", "ANNUAL", "WEEKLY"]); mode = rnd.choice(MODES); start = rnd.choice(STARTS); bcd = pick_bcd(per, start); cur = rnd.choice(["USD", "JPY"])
    price = cur_price(cur); fixed = rnd.choice(["-", "-", cur_price(cur)]); c = rnd.randint(0, min(8 * span(per), 300)); cd = start + datetime.timedelta(c)
    evs = [ev("CREATE", start, per, mode, price, "-", bcd), ev("BCD_CHANGE", cd, per, mode, price, fixed, rnd.choice([1, 8, 15, 29, 31]))]
    last = cd
    if rnd.random() < 0.3:
        last = cd + datetime.timedelta(rnd.randint(0, min(6 * span(per), 200))); evs.append(ev("CANCEL", last, "NO_BILLING_PERIOD", mode, "-", "-", bcd))
    t = last + datetime.timedelta(rnd.choice([-2, 0, 4, rnd.randint(1, min(6 * span(per), 200))]))
    if t < cd: t = cd
    add(cur, rnd.choice([0, 30]), rnd.choice(["DEFAULT", "GREEDY"]), t, rnd.choice([1, 2]), evs)
os.makedirs("cases", exist_ok=True)
with open("cases/grid.tsv", "w") as o:
    for i, c in enumerate(cases): o.write("k%05d\t%s\t%d\t%s\t%s\t%d\t%s\n" % ((i + 1,) + c))
print(len(cases), "cases")
