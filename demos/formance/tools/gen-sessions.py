#!/usr/bin/env python3
"""Seeded generator of ledger sessions -> cases/sessions.jsonl.
A session is one fresh ledger: a few funding transactions from @world, then random Numscript transactions on the balances
they build up (source trees with overdraft / inorder / max caps / allotments, destination trees, kept, several send
statements), with transaction metadata and account metadata, followed by the read side: account volumes, aggregate
volumes (all, address prefix, account metadata), volumes grouped by prefixes, transactions by metadata."""
import json, random, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
R = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 20261210)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
ACCTS = ["alice", "bob", "users:1", "users:10", "users:2:wallet", "platform:fees", "merchants:7", "escrow"]
ASSETS = ["USD/2", "EUR/2", "COIN"]
AMOUNTS = [0, 1, 2, 3, 5, 7, 10, 11, 13, 20, 50, 99, 100, 101, 250, 333, 1000, 4567]
FUND = [1000, 4567, 10000, 100000, 10 ** 6, 10 ** 9 + 7, 10 ** 20 - 1]
GOOD = [["1/2", "1/2"], ["1/3", "1/3", "1/3"], ["1/3", "2/3"], ["1/4", "1/4", "1/2"], ["2/7", "5/7"], ["1/6", "1/3", "1/2"],
        ["50%", "50%"], ["33.3%", "33.3%", "33.4%"], ["20%", "30%", "50%"], ["12.5%", "87.5%"], ["0.1%", "99.9%"]]
BAD = [["1/2", "1/3"], ["1/2", "1/2", "1/2"], ["remaining", "remaining"], ["60%", "50%"]]
def portions():
    r = R.random()
    if r < 0.6: return list(R.choice(GOOD))
    if r < 0.93:
        out = [R.choice(["1/3", "1/4", "10%", "25%", "2/7", "1/2", "7%"])] + [R.choice(["1/10", "5%", "1/5"]) for _ in range(R.randint(0, 1))]
        out.insert(R.randint(0, len(out)), "remaining"); return out
    return list(R.choice(BAD))
class Ctx:
    def __init__(s, asset): s.asset = asset
def mon(c, n): return "[%s %d]" % (c.asset, n)
def src(c, d):
    r = R.random()
    if d <= 0 or r < 0.35:
        if R.random() < 0.12: return "@world"
        a = R.choice(ACCTS); k = R.random()
        if k < 0.65: return "@" + a
        if k < 0.75: return "@%s allowing unbounded overdraft" % a
        return "@%s allowing overdraft up to %s" % (a, mon(c, R.choice([1, 5, 20, 50, 100, 1000])))
    if r < 0.62: return "{\n" + "\n".join(src(c, d - 1) for _ in range(R.randint(2, 3))) + "\n}"
    if r < 0.80: return "max %s from %s" % (mon(c, R.choice([0, 1, 5, 25, 100, 333, 5000])), src(c, d - 1))
    return "{\n" + "\n".join("%s from %s" % (p, src(c, d - 1)) for p in portions()) + "\n}"
def kd(c, d): return "kept" if R.random() < 0.15 else "to " + dst(c, d)
def dst(c, d):
    r = R.random()
    if d <= 0 or r < 0.4: return "@" + R.choice(ACCTS + ["world"] * (1 if R.random() < 0.2 else 0))
    if r < 0.72: return "{\n" + "\n".join("%s %s" % (p, kd(c, d - 1)) for p in portions()) + "\n}"
    cl = ["max %s %s" % (mon(c, R.choice([0, 1, 5, 25, 100, 333])), kd(c, d - 1)) for _ in range(R.randint(0, 2))]
    return "{\n" + "\n".join(cl + ["remaining %s" % kd(c, d - 1)]) + "\n}"
def send(c, amount, s, d): return "send %s (\n source = %s\n destination = %s\n)" % (mon(c, amount), s, d)
def tx(script):
    t = {"script": script, "metadata": {}, "accountMetadata": {}}
    if R.random() < 0.5: t["metadata"]["kind"] = R.choice(["payout", "fee", "transfer"])
    if R.random() < 0.3: t["metadata"]["note"] = "n%d" % R.randint(1, 99)
    for _ in range(R.choice([0, 0, 1, 2])): t["accountMetadata"].setdefault(R.choice(ACCTS), {})["tier"] = R.choice(["gold", "silver"])
    return t
out = []
for i in range(N):
    txs = []
    for _ in range(R.randint(4, 7)):
        c = Ctx(R.choice(ASSETS)); txs.append(tx(send(c, R.choice(FUND), "@world", dst(c, 2))))
    for _ in range(R.randint(8, 20)):
        if R.random() < 0.15:
            parts = []
            for _ in range(R.randint(2, 3)):
                c = Ctx(R.choice(ASSETS)); parts.append(send(c, R.choice(AMOUNTS), src(c, 1), dst(c, 1)))
            txs.append(tx("\n".join(parts)))
        else:
            c = Ctx(R.choice(ASSETS)); txs.append(tx(send(c, R.choice(AMOUNTS + [10000, 50000] if R.random() < 0.1 else AMOUNTS), src(c, 2), dst(c, 2))))
    out.append({"session": "s%04d" % (i + 1), "txs": txs,
                "queries": {"prefixes": ["users:", "users:1", "platform:"], "meta": [["tier", "gold"], ["tier", "silver"]],
                            "groups": ["users:1", "users:", "platform:", "world"], "txMeta": [["kind", "payout"], ["kind", "fee"]]}})
os.makedirs("cases", exist_ok=True)
with open("cases/sessions.jsonl", "w") as o:
    for s in out: o.write(json.dumps(s) + "\n")
print(len(out), "sessions", sum(len(s["txs"]) for s in out), "transactions")
