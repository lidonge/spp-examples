#!/usr/bin/env python3
"""Safety-net test of the uniform lower bound: a leg set that takes an account below the floor is rejected as a whole (no leg applied, no journal entry);
a later leg that repays an earlier overdrawing leg is accepted (bounds are checked on the net result); world is unbounded."""
import json, subprocess, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
def L(s, d, n, asset="USD/2"): return {"source": s, "destination": d, "asset": asset, "amount": str(n)}
S = lambda **k: [{"address": a, "asset": "USD/2", "amount": str(v)} for a, v in k.items()]
T = [
 ("violating set rejected atomically", dict(id="t1", start=S(a=10, b=0, c=0), between=[L("a", "b", 5), L("a", "c", 8)], issued=[], burned=[], floor="0"), True, {"a": 10, "b": 0, "c": 0}),
 ("violation by the last of three legs rolls back the first two", dict(id="t2", start=S(a=10, b=0, c=0, d=0), between=[L("a", "b", 4), L("a", "c", 4), L("a", "d", 4)], issued=[], burned=[], floor="0"), True, {"a": 10, "b": 0, "c": 0, "d": 0}),
 ("overdraft inside the floor accepted", dict(id="t3", start=S(a=10, b=0), between=[L("a", "b", 40)], issued=[], burned=[], floor="-30"), False, {"a": -30, "b": 40}),
 ("one unit below the overdraft floor rejected", dict(id="t4", start=S(a=10, b=0), between=[L("a", "b", 41)], issued=[], burned=[], floor="-30"), True, {"a": 10, "b": 0}),
 ("later leg repays an earlier overdrawing leg: net bound only", dict(id="t5", start=S(a=10, b=0, c=20), between=[L("a", "b", 15), L("c", "a", 10)], issued=[], burned=[], floor="0"), False, {"a": 5, "b": 15, "c": 10}),
 ("world issues without limit", dict(id="t6", start=S(a=0), between=[], issued=[L("world", "a", 10 ** 30)], burned=[], floor="0"), False, {"a": 10 ** 30}),
 ("burn to world below the floor rejected", dict(id="t7", start=S(a=5), between=[], issued=[], burned=[L("a", "world", 6)], floor="0"), True, {"a": 5}),
]
inp = "\n".join(json.dumps(t[1]) for t in T) + "\n"
cp = open(".scratch/genq/classpath").read().strip()
p = subprocess.run([os.path.join(os.environ["JAVA_HOME"], "bin", "java"), "-cp", cp, "QRunner"], input=inp, capture_output=True, text=True)
res = [json.loads(l[8:]) for l in p.stdout.splitlines() if l.startswith("@RESULT ")]
fail = 0
for (name, c, want_rej, want_bal), r in zip(T, res):
    from decimal import Decimal
    bal = {b["address"]: Decimal(b["amount"]) for b in r["balances"] if b["address"] != "world"}
    okb = all(bal.get(k) == v for k, v in want_bal.items())
    # the scenario answers a bound rejection with an ordinary (empty) response; the store shows the rollback: no leg applied, no journal entry
    ok = (not r["rejected"]) and okb and ((r["journal"] == 0) == want_rej)
    fail += not ok
    print("%s  %s  journal=%d %s" % ("PASS" if ok else "FAIL", name, r["journal"], r["message"][:90].replace("\n", " ")))
print("failed", fail)
raise SystemExit(1 if fail else 0)
