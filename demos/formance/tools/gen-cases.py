#!/usr/bin/env python3
"""Seeded generator of Numscript programs + starting balances -> cases/grid.jsonl (and cases/smoke.jsonl).
Programs are plain Numscript text (parsed by the original parser inside tools/run-oracle.sh); families:
 alloc  destination allotments with rounding (remainder distribution), kept items
 src    random source trees: inorder / max caps / allotments / overdraft variants
 dst    random destination trees: allotments, inorder with max caps, nested, kept
 full   random source and destination trees
 multi  two or three send statements in one script (balances carry over), one or two assets
 edge   hand written corner cases and error shapes"""
import json, random, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
R = random.Random(20261206)
ACCTS = ["alice", "bob", "carol", "dave", "erin", "fee:platform", "user:1", "user:2"]
ASSETS = ["USD/2", "EUR/2", "COIN"]
AMOUNTS = [0, 1, 2, 3, 5, 7, 10, 11, 13, 20, 50, 99, 100, 101, 250, 333, 1000, 4567, 100000, 1000003, 10**9 + 7, 10**12 + 39, 10**18 + 9, 10**20 - 1]
GOOD = [[(1, 2), (1, 2)], [(1, 3), (1, 3), (1, 3)], [(1, 3), (2, 3)], [(1, 4), (1, 4), (1, 2)], [(1, 7)] * 7, [(2, 7), (5, 7)], [(1, 6), (1, 3), (1, 2)],
        [(1, 10)] * 10, [(3, 8), (3, 8), (1, 4)], [(1, 5), (2, 5), (2, 5)]]
GOOD_PCT = [["50%", "50%"], ["33.3%", "33.3%", "33.4%"], ["20%", "30%", "50%"], ["12.5%", "87.5%"], ["0.1%", "99.9%"], ["1%", "2%", "3%", "94%"], ["33%", "33%", "34%"], ["0.01%", "99.99%"]]
class Ctx:
    def __init__(self, asset): self.asset = asset; self.accts = set()
def acct(c, world=False):
    if world and R.random() < 0.35: a = "world"
    else: a = R.choice(ACCTS)
    c.accts.add(a); return a
def mon(c, n): return "[%s %d]" % (c.asset, n)
def capval(c): return R.choice([0, 1, 3, 5, 10, 25, 40, 100, 333, 5000])
def portions(allow_bad=True):
    r = R.random()
    if r < 0.45:
        return ["%d/%d" % p for p in R.choice(GOOD)]
    if r < 0.65:
        return list(R.choice(GOOD_PCT))
    if r < 0.88:  # with remaining
        k = R.randint(1, 3); base = R.choice(["1/3", "1/4", "10%", "25%", "0.5%", "2/7", "1/2", "7%"]); out = [base] + [R.choice(["1/10", "5%", "1/5", "2%", "1/8"]) for _ in range(k - 1)]
        out.insert(R.randint(0, len(out)), "remaining"); return out
    if not allow_bad: return ["1/2", "1/2"]
    return R.choice([["1/2", "1/3"], ["1/2", "1/2", "1/2"], ["3/4", "remaining", "1/2"], ["remaining", "remaining"], ["1/2", "remaining", "remaining"], ["60%", "50%"], ["1/3", "1/3"]])
def src(c, d):
    r = R.random()
    if d <= 0 or r < 0.30:
        k = R.random()
        a = acct(c, True)
        if a == "world": return "@world"
        if k < 0.55: return "@" + a
        if k < 0.75: return "@%s allowing unbounded overdraft" % a
        return "@%s allowing overdraft up to %s" % (a, mon(c, R.choice([1, 5, 20, 50, 100, 1000])))
    if r < 0.58:
        n = R.randint(2, 4); return "{\n" + "\n".join(src(c, d - 1) for _ in range(n)) + "\n}"
    if r < 0.78:
        return "max %s from %s" % (mon(c, capval(c)), src(c, d - 1))
    ps = portions(); return "{\n" + "\n".join("%s from %s" % (p, src(c, d - 1)) for p in ps) + "\n}"
def keptdst(c, d, kept_ok=True):
    if kept_ok and R.random() < 0.25: return "kept"
    return "to " + dst(c, d)
def dst(c, d):
    r = R.random()
    if d <= 0 or r < 0.35: return "@" + acct(c)
    if r < 0.70:
        ps = portions(); return "{\n" + "\n".join("%s %s" % (p, keptdst(c, d - 1)) for p in ps) + "\n}"
    k = R.randint(0, 3); cl = ["max %s %s" % (mon(c, capval(c)), keptdst(c, d - 1)) for _ in range(k)]
    return "{\n" + "\n".join(cl + ["remaining %s" % keptdst(c, d - 1)]) + "\n}"
def send(c, amount, s, dd): return "send %s (\n source = %s\n destination = %s\n)" % (mon(c, amount), s, dd)
def balances(c, amount, per_asset=None):
    rows = []
    for a in sorted(c.accts):
        r = R.random()
        if a == "world": continue
        if r < 0.25: v = 0
        elif r < 0.45: v = R.choice([-5, -40, -300, -1000])
        else:
            f = R.choice([0.1, 0.3, 0.6, 1, 1, 2, 5]); v = int(amount * f) + R.choice([0, 0, 1, 7])
        rows.append({"account": a, "asset": c.asset, "amount": str(v)})
    return rows
cases = []
def add(fam, script, bal): cases.append({"id": "f%05d" % (len(cases) + 1), "family": fam, "script": script, "balances": bal})
def one(fam, s_depth, d_depth, world_src=False):
    c = Ctx(R.choice(ASSETS)); amount = R.choice(AMOUNTS)
    s = "@world" if world_src else src(c, s_depth); c.accts.add("world") if world_src else None
    dd = dst(c, d_depth); add(fam, send(c, amount, s, dd), balances(c, amount))
for _ in range(1300):  # alloc: destination allotment rounding from world
    c = Ctx(R.choice(ASSETS)); amount = R.choice(AMOUNTS); ps = portions(); c.accts.add("world")
    items = ["%s %s" % (p, keptdst(c, 0)) for p in ps]
    add("alloc", send(c, amount, "@world", "{\n" + "\n".join(items) + "\n}"), [])
for _ in range(1500): one("src", 2, 0)
for _ in range(1500): one("dst", 1, 3, world_src=R.random() < 0.6)
for _ in range(2200): one("full", 2, 2)
for _ in range(1100):  # multi statements
    a1 = R.choice(ASSETS); n = R.randint(2, 3); parts = []; c = Ctx(a1); balsrc = {}
    cs = []
    for i in range(n):
        ci = Ctx(R.choice([a1, a1, R.choice(ASSETS)])); cs.append(ci)
        amount = R.choice(AMOUNTS[:20]); parts.append(send(ci, amount, src(ci, 1), dst(ci, 2)))
    bal = []
    seen = set()
    for ci in cs:
        for a in sorted(ci.accts):
            if a == "world" or (a, ci.asset) in seen: continue
            seen.add((a, ci.asset)); bal.append({"account": a, "asset": ci.asset, "amount": str(R.choice([0, 5, 40, 100, 300, 1000, -50]))})
    add("multi", "\n".join(parts), bal)
EDGE = [
 ("send [USD/2 0] (\n source = @world\n destination = @a\n)", []),
 ("send [USD/2 100] (\n source = @a\n destination = @a\n)", [("a", "USD/2", 100)]),
 ("send [USD/2 100] (\n source = @world\n destination = { 1/2 kept 1/2 kept }\n)", []),
 ("send [USD/2 100] (\n source = @a\n destination = { max [USD/2 30] kept remaining to @b }\n)", [("a", "USD/2", 100)]),
 ("send [USD/2 100] (\n source = { @a @a }\n destination = @b\n)", [("a", "USD/2", 70)]),
 ("send [USD/2 100] (\n source = { max [USD/2 30] from @a max [USD/2 30] from @a @b }\n destination = { max [USD/2 50] to @c remaining to @d }\n)", [("a", "USD/2", 100), ("b", "USD/2", 100)]),
 ("send [USD/2 100] (\n source = { 1/2 from @a 1/2 from @a }\n destination = @b\n)", [("a", "USD/2", 100)]),
 ("send [USD/2 100] (\n source = { @a @b }\n destination = { 50% to @c 50% to @c }\n)", [("a", "USD/2", 60), ("b", "USD/2", 60)]),
 ("send [USD/2 1] (\n source = @world\n destination = { 1/3 to @a 1/3 to @b 1/3 to @c }\n)", []),
 ("send [USD/2 2] (\n source = @world\n destination = { 1/3 to @a 1/3 to @b 1/3 to @c }\n)", []),
 ("send [USD/2 100] (\n source = @a allowing overdraft up to [USD/2 50]\n destination = @b\n)", [("a", "USD/2", 80)]),
 ("send [USD/2 100] (\n source = @a allowing overdraft up to [USD/2 50]\n destination = @b\n)", [("a", "USD/2", 40)]),
 ("send [USD/2 100] (\n source = @a allowing overdraft up to [USD/2 50]\n destination = @b\n)", [("a", "USD/2", -10)]),
 ("send [USD/2 100] (\n source = @a allowing overdraft up to [USD/2 50]\n destination = @b\n)", [("a", "USD/2", -50)]),
 ("send [USD/2 100] (\n source = @a allowing unbounded overdraft\n destination = @b\n)", [("a", "USD/2", -50)]),
 ("send [USD/2 100] (\n source = max [USD/2 0] from @world\n destination = @b\n)", []),
 ("send [USD/2 100] (\n source = { @a max [USD/2 20] from @b allowing unbounded overdraft }\n destination = { max [USD/2 0] to @c remaining kept }\n)", [("a", "USD/2", 10)]),
 ("send [USD/2 10] (\n source = @world\n destination = { 1/2 to { max [USD/2 3] to @a remaining to @b } 1/2 to { 1/3 to @c 2/3 to @d } }\n)", []),
 ("send [USD/2 10] (\n source = @a\n destination = { 1/2 to @b 1/2 to @c }\n)\nsend [USD/2 10] (\n source = @b\n destination = @a\n)", [("a", "USD/2", 10)]),
 ("send [USD/2 10] (\n source = @a\n destination = @b\n)\nsend [USD/2 10] (\n source = @a\n destination = @c\n)", [("a", "USD/2", 10)]),
]
for s, b in EDGE: add("edge", s, [{"account": a, "asset": x, "amount": str(v)} for a, x, v in b])
os.makedirs("cases", exist_ok=True)
with open("cases/grid.jsonl", "w") as o:
    for c in cases: o.write(json.dumps(c) + "\n")
with open("cases/smoke.jsonl", "w") as o:
    for c in cases[:40] + cases[-len(EDGE):]: o.write(json.dumps(c) + "\n")
print(len(cases), "cases")
