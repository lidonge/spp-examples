#!/usr/bin/env python3
"""Seeded command sequences for one CURRENCY_EXCHANGE_PAIR symbol -> cases/NAME.jsonl (structured) + cases/NAME.txt (oracle text form).
python3 tools/gen-cases.py [N=5000] [NAME=grid] [SEED=20261206]
Families: R random mixed (place GTC/IOC/FOK/FOK_BUDGET, cancel, move, reduce), D deep book (many makers, sweeps), N risk edges (poor users,
bad reserve price, size 0, negative / zero price, ask below fee), H hand cases (fixed)."""
import json, random, sys, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
NAME = sys.argv[2] if len(sys.argv) > 2 else "grid"
rnd = random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 20261206)

def place(u, o, side, typ, price, reserve, size): return {"op": "P", "u": u, "o": o, "side": side, "type": typ, "price": price, "reserve": reserve, "size": size}

HAND = [
    # price-time priority: two asks at the same price, the older fills first; a better price beats time
    ("H-prio", (1, 1, 0, 0), [(1, 1000, 0), (2, 0, 100000)], [place(1, 11, "ASK", "GTC", 10, 0, 5), place(1, 12, "ASK", "GTC", 10, 0, 5), place(1, 13, "ASK", "GTC", 9, 0, 5),
                                                            place(2, 21, "BID", "GTC", 10, 10, 12)]),
    # FOK all or nothing: not enough volume -> reject, then enough -> full fill
    ("H-fok", (10, 5, 3, 1), [(1, 10000, 0), (2, 0, 100000)], [place(1, 11, "ASK", "GTC", 10, 0, 4), place(2, 21, "BID", "FOK", 10, 12, 5), place(2, 22, "BID", "FOK", 10, 12, 4)]),
    # FOK_BUDGET: total cost within budget / over budget
    ("H-fokb", (1, 1, 1, 1), [(1, 1000, 0), (2, 0, 1000)], [place(1, 11, "ASK", "GTC", 10, 0, 3), place(1, 12, "ASK", "GTC", 12, 0, 3), place(2, 21, "BID", "FOK_BUDGET", 65, 65, 6),
                                                         place(2, 22, "BID", "FOK_BUDGET", 66, 66, 6)]),
    # IOC partial fill, remainder rejected; move a resting bid across the spread; reduce then cancel
    ("H-ioc-move", (1, 2, 2, 1), [(1, 1000, 0), (2, 0, 5000)], [place(1, 11, "ASK", "GTC", 20, 0, 3), place(2, 21, "BID", "IOC", 20, 22, 5), place(2, 22, "BID", "GTC", 15, 25, 6),
                                                              place(1, 12, "ASK", "GTC", 18, 0, 4), {"op": "M", "u": 2, "o": 22, "price": 18}, {"op": "R", "u": 2, "o": 22, "size": 1},
                                                              {"op": "C", "u": 2, "o": 22}, {"op": "C", "u": 2, "o": 22}]),
    # move over the reserve price, ask moved below the fee, reduce by 0, wrong owner
    ("H-move-rej", (1, 1, 5, 2), [(1, 1000, 0), (2, 0, 5000)], [place(2, 21, "BID", "GTC", 10, 12, 3), {"op": "M", "u": 2, "o": 21, "price": 13}, place(1, 11, "ASK", "GTC", 20, 0, 3),
                                                              {"op": "M", "u": 1, "o": 11, "price": 4}, {"op": "R", "u": 1, "o": 11, "size": 0}, {"op": "C", "u": 2, "o": 11}]),
    # NSF and invalid reserve price, budget orders
    ("H-risk", (10, 10, 1, 1), [(1, 5, 0), (2, 0, 100)], [place(1, 11, "ASK", "GTC", 10, 0, 1), place(2, 21, "BID", "GTC", 10, 9, 1), place(2, 22, "BID", "GTC", 10, 10, 1),
                                                       place(2, 23, "BID", "FOK_BUDGET", 5, 5, 1), place(1, 12, "ASK", "FOK_BUDGET", 5, 0, 1)]),
]

def seq(fam, i):
    bk = rnd.choice([1, 1, 10, 100]); qk = rnd.choice([1, 1, 2, 5, 10]); tf = rnd.choice([0, 1, 2, 3, 7]); mf = rnd.choice([0, 1, 1, 2, 5])
    nu = rnd.randint(2, 4)
    mid = rnd.randint(8, 40)
    users = []
    for u in range(1, nu + 1):
        poor = fam == "N" and rnd.random() < 0.5
        users.append((u, rnd.randint(0, 40 if poor else 400) * bk, rnd.randint(0, 200 if poor else 5000) * qk))
    ncmd = rnd.randint(5, 30) if fam != "D" else rnd.randint(20, 40)
    cmds, placed, oid = [], [], 100
    for k in range(ncmd):
        r = rnd.random()
        if fam == "D" and k < ncmd * 0.6: r = 0.0
        if r < 0.6 or not placed:
            u = rnd.randint(1, nu); side = rnd.choice(["BID", "ASK"])
            if fam == "D" and k < ncmd * 0.6:
                typ = "GTC"
            else:
                typ = rnd.choices(["GTC", "IOC", "FOK", "FOK_BUDGET"], [50, 15, 15, 15])[0]
            price = max(0, mid + rnd.randint(-6, 6)); size = rnd.randint(1, 12)
            if fam == "D" and k >= ncmd * 0.6: size = rnd.randint(5, 40)
            if typ.endswith("BUDGET"):
                price = size * max(0, mid + rnd.randint(-4, 6)) if side == "BID" else size * max(0, mid + rnd.randint(-6, 4))
            reserve = 0
            if side == "BID":
                x = rnd.random()
                reserve = price if (typ.endswith("BUDGET") or x < 0.55) else price + rnd.randint(1, 6)
                if x > 0.96: reserve = price - 1
            if fam == "N" or rnd.random() < 0.02:
                e = rnd.random()
                if e < 0.15: size = 0
                elif e < 0.25: size = -rnd.randint(1, 3)
                elif e < 0.35: price = -1; reserve = -1 if side == "BID" else 0
                elif e < 0.5: price = 0; reserve = 0 if side == "BID" else 0
                elif e < 0.65 and side == "ASK": price = rnd.randint(0, 3)
            oid += rnd.randint(1, 3)
            cmds.append(place(u, oid, side, typ, price, reserve, size)); placed.append((u, oid))
        else:
            u, o = rnd.choice(placed)
            if rnd.random() < 0.08: u = rnd.randint(1, nu)
            if rnd.random() < 0.04: o = oid + 50
            if r < 0.72: cmds.append({"op": "C", "u": u, "o": o})
            elif r < 0.86: cmds.append({"op": "M", "u": u, "o": o, "price": max(-1 if rnd.random() < 0.03 else 0, mid + rnd.randint(-8, 8))})
            else: cmds.append({"op": "R", "u": u, "o": o, "size": rnd.choice([0, -1]) if rnd.random() < 0.06 else rnd.randint(1, 12)})
    return ("%s-%05d" % (fam, i), (bk, qk, tf, mf), users, cmds)

def txt(c):
    if c["op"] == "P": return "P %d %d %s %s %d %d %d" % (c["u"], c["o"], c["side"], c["type"], c["price"], c["reserve"], c["size"])
    if c["op"] == "C": return "C %d %d" % (c["u"], c["o"])
    if c["op"] == "M": return "M %d %d %d" % (c["u"], c["o"], c["price"])
    return "R %d %d %d" % (c["u"], c["o"], c["size"])

out = list(HAND)
fams = [("R", 0.7), ("D", 0.15), ("N", 0.15)]
for f, w in fams:
    for i in range(int(N * w)): out.append(seq(f, i))
os.makedirs("cases", exist_ok=True)
with open("cases/%s.jsonl" % NAME, "w") as j, open("cases/%s.txt" % NAME, "w") as t:
    for cid, spec, users, cmds in out:
        j.write(json.dumps({"id": cid, "spec": {"baseScaleK": spec[0], "quoteScaleK": spec[1], "takerFee": spec[2], "makerFee": spec[3]},
                            "users": [{"uid": u, "base": b, "quote": q} for u, b, q in users], "cmds": cmds}) + "\n")
        t.write("%s|%d %d %d %d|%s|%s\n" % (cid, *spec, ",".join("%d:%d:%d" % x for x in users), ";".join(txt(c) for c in cmds)))
print(len(out), "sequences,", sum(len(c[3]) for c in out), "commands")
