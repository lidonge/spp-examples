#!/usr/bin/env python3
"""Seeded grid of BOM worlds + queries -> cases/grid.jsonl (input of tools/run-oracle.sh). Families:
 B basic trees (depth 1-4, branching 1-4, quantities, scrap factors, shared components, root quantities)
 D effective dates (from/thru boundaries, revisions of one line, other BOM types as noise)
 S scrap factors (null, 0, positive, negative = salvage, out of range = ignored)
 R root resolution (manufactured-as product, BOM of the virtual product of a variant, missing products, fallback to the substituted product's children)
 V virtual products and manufacturing rules (feature conditions, OR operator, quantity override, discard, link/node rules, rules of the substituted node, depth quirk)
 W excludeWIPs and single-level explosion
 E error cases (component product missing from the product table)
 Sequence numbers are unique per parent product (ties are ordered by productIdTo in the original; not modelled)."""
import json, random, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root); os.makedirs("cases", exist_ok=True)
rnd = random.Random(20261207)
MT = "MANUF_COMPONENT"
QTY = [None, "1", "2", "3", "5", "0.5", "1.25", "0.01", "12", "2.75", "0", "10.5"]
SCRAP = [None, "0", "5", "10", "12.5", "2.25", "-10", "-5.5", "99.99", "-99.99", "100", "-100", "150", "-250"]
ROOTQ = ["1", "2", "5", "0.5", "10", "3.25", "100", "0", "7"]
PTYPES = ["RAW_MATERIAL", "FINISHED_GOOD", "WIP", "SUBASSEMBLY"]
cases = []
def case(fam, query, products, assocs, rules=(), features=()):
    cases.append({"id": "%s%05d" % (fam, len(cases)), "query": query, "products": products, "assocs": assocs, "rules": list(rules), "features": list(features)})
def q(pid, day, rq=None, bom=MT, wips=False, typ=0): return {"productId": pid, "bomType": bom, "day": day, "rootQuantity": rq or rnd.choice(ROOTQ), "excludeWips": wips, "type": typ}
def prod(i, virtual=False, ptype=None): return {"id": i, "virtual": virtual, "type": ptype or rnd.choice(PTYPES)}
def assoc(p, to, seq, qty="auto", scrap="auto", frm=None, thru=None, typ=MT):
    return {"productId": p, "productIdTo": to, "type": typ, "fromDay": frm, "thruDay": thru, "seq": seq, "quantity": rnd.choice(QTY[:9]) if qty == "auto" else qty, "scrap": rnd.choice(SCRAP[:9]) if scrap == "auto" else scrap}
def tree(names, depth, branch, share=0.2):
    """layered DAG: returns assoc rows; names[0] is the root, children come from later layers only (no cycles)"""
    layers = [[names[0]]]; rest = list(names[1:]); rows = []
    for d in range(depth):
        if not rest: break
        k = min(len(rest), rnd.randint(1, branch * len(layers[-1])))
        layers.append([rest.pop(0) for _ in range(k)])
    for li in range(len(layers) - 1):
        for par in layers[li]:
            pool = layers[li + 1] + [x for l in layers[li + 2:] for x in l] if rnd.random() < share else layers[li + 1]
            kids = rnd.sample(pool, min(len(pool), rnd.randint(1, branch)))
            seqs = rnd.sample(range(5, 200, 5), len(kids))
            for k_, s in zip(kids, seqs): rows.append(assoc(par, k_, s))
    return rows, [x for l in layers for x in l]
def names(n): return ["P%d" % i for i in range(1, n + 1)]
def noise(rows, nm, day):
    out = []
    for r in rows:
        if rnd.random() < 0.15: out.append(dict(r, type="ENGINEERING_COMPONENT", quantity="9"))
    return out
# B
for _ in range(1500):
    n = rnd.randint(2, 14); nm = names(n); rows, used = tree(nm, rnd.randint(1, 4), rnd.randint(1, 4))
    day = rnd.randint(50, 150)
    for r in rows:
        if rnd.random() < 0.3: r["fromDay"] = day - rnd.randint(0, 60)
        if rnd.random() < 0.3: r["thruDay"] = day + rnd.randint(1, 60)
    allrows = rows + noise(rows, nm, day); rnd.shuffle(allrows)
    case("B", q("P1", day), [prod(x, ptype="FINISHED_GOOD" if x == "P1" else None) for x in nm], allrows)
# D
for _ in range(1500):
    n = rnd.randint(2, 8); nm = names(n); rows, used = tree(nm, rnd.randint(1, 3), 3)
    day = rnd.randint(60, 140); extra = []
    for r in rows:
        mode = rnd.choice(["none", "from-eq", "from-gt", "from-lt", "thru-eq", "thru-gt", "thru-lt", "both", "rev"])
        if mode == "from-eq": r["fromDay"] = day
        elif mode == "from-gt": r["fromDay"] = day + rnd.randint(1, 3)
        elif mode == "from-lt": r["fromDay"] = day - rnd.randint(1, 3)
        elif mode == "thru-eq": r["thruDay"] = day
        elif mode == "thru-gt": r["thruDay"] = day + rnd.randint(1, 3)
        elif mode == "thru-lt": r["thruDay"] = day - rnd.randint(1, 3)
        elif mode == "both": r["fromDay"] = day - rnd.randint(0, 3); r["thruDay"] = day + rnd.randint(0, 3)
        elif mode == "rev":   # two revisions of one line: old revision ends where the new one starts
            cut = day + rnd.randint(-2, 2); r["thruDay"] = cut
            extra.append(dict(r, fromDay=cut, thruDay=None, quantity=rnd.choice(QTY[:9]), seq=r["seq"] + 1 if rnd.random() < 0.5 else r["seq"]))
    # revisions of a line may collide on seq: keep unique per parent
    allrows = rows + extra; seen = set(); fixed = []
    for r in allrows:
        k = (r["productId"], r["seq"])
        while k in seen: r["seq"] += 1; k = (r["productId"], r["seq"])
        seen.add(k); fixed.append(r)
    rnd.shuffle(fixed)
    case("D", q("P1", day, bom=rnd.choice([MT, MT, "ENGINEERING_COMPONENT"])), [prod(x) for x in nm], fixed + noise(rows, nm, day))
# S
for _ in range(700):
    n = rnd.randint(2, 5); nm = names(n); rows, used = tree(nm, rnd.randint(1, 3), 3)
    for r in rows: r["scrap"] = rnd.choice(SCRAP); r["quantity"] = rnd.choice(QTY)
    case("S", q("P1", 100), [prod(x) for x in nm], rows)
# R root resolution
for _ in range(900):
    n = rnd.randint(4, 8); nm = names(n); day = 100
    rows, used = tree(nm[:n - 2], rnd.randint(1, 3), 3)
    prods = [prod(x) for x in nm]; target = "P1"
    kind = rnd.choice(["asmanuf", "variant", "variant-manuf", "missing", "fallback", "fallback-variant", "plain", "asmanuf-expired", "variant-expired"])
    X, Y = nm[n - 2], nm[n - 1]
    extra = []
    if kind == "asmanuf":   # queried product X is manufactured as P1
        extra.append(assoc(X, "P1", 1, None, None, frm=rnd.choice([None, 50]), thru=rnd.choice([None, 150]), typ="PRODUCT_MANUFACTURED")); target = X
    elif kind == "asmanuf-expired":
        extra.append(assoc(X, "P1", 1, None, None, frm=rnd.choice([100, 120]), thru=rnd.choice([None, 150]), typ="PRODUCT_MANUFACTURED")); extra.append(assoc(X, Y, 2, None, None, typ="PRODUCT_MANUFACTURED")) if rnd.random() < 0.5 else None; target = X
    elif kind == "variant":  # X is a variant of P1 (X has no BOM): BOM of the virtual product is used
        extra.append(assoc("P1", X, 1, None, None, typ="PRODUCT_VARIANT")); target = X
    elif kind == "variant-expired":
        extra.append(assoc("P1", X, 1, None, None, frm=100, thru=100 + rnd.choice([0, 5]) , typ="PRODUCT_VARIANT")); target = X
    elif kind == "variant-manuf":   # the virtual product is manufactured as Y
        extra.append(assoc("P1", X, 1, None, None, typ="PRODUCT_VARIANT")); extra.append(assoc("P1", Y, 2, None, None, typ="PRODUCT_MANUFACTURED"))
        # Y gets a BOM of its own
        extra.append(assoc(Y, nm[1], 5, "2", "10")); target = X
    elif kind == "missing":
        target = rnd.choice(["NOPE", X]); prods = [p for p in prods if p["id"] != target]
        if target == X: extra.append(assoc("P1", X, 1, None, None, typ="PRODUCT_VARIANT"))
    elif kind == "fallback":   # X is manufactured as Y, Y has no BOM: the substituted node (X, via manufactured product) children
        extra.append(assoc(X, Y, 1, None, None, typ="PRODUCT_MANUFACTURED")); extra.append(assoc(X, nm[1], 5, "3", "5")); target = X
    elif kind == "fallback-variant":
        extra.append(assoc("P1", X, 1, None, None, typ="PRODUCT_VARIANT")); extra.append(assoc("P1", Y, 2, None, None, typ="PRODUCT_MANUFACTURED")); target = X
        extra.append(assoc(X, nm[1], 5, "2", "5"))
    for r in rows:
        if rnd.random() < 0.2: r["fromDay"] = 90; r["thruDay"] = rnd.choice([None, 130])
    case("R", q(target, day), prods, rows + extra)
# V virtual products + rules
def rule(pid, pfor, pin, feat, op, subst, qty=None, seq="01", frm=None, thru=None):
    return {"productId": pid, "productIdFor": pfor, "productIdIn": pin, "productFeature": feat, "ruleOperator": op, "productIdInSubst": subst, "quantity": qty, "ruleSeqId": seq, "fromDay": frm, "thruDay": thru}
FEATS = ["FA", "FB", "FC", "FD"]
for _ in range(1800):
    n = rnd.randint(5, 10); nm = names(n); day = 100
    depth = rnd.choice([1, 2, 2, 3])
    rows, used = tree(nm[:n - 3], depth, 3)
    prods = [prod(x) for x in nm]
    virt = rnd.sample([x for x in used if x != "P1"], min(len(used) - 1, rnd.randint(1, 2))) if len(used) > 1 else []
    variants = nm[n - 3:]
    for v in virt:
        for p in prods:
            if p["id"] == v: p["virtual"] = True
    rules = []; seqc = [0]
    def nid(): seqc[0] += 1; return "%02d" % seqc[0]
    for v in virt:
        parents = sorted({r["productId"] for r in rows if r["productIdTo"] == v})
        for _ in range(rnd.randint(0, 4)):
            kind = rnd.choice(["part", "link", "node", "node", "part-sub"])
            tgt = rnd.choice(variants + [""] * 1)
            if rnd.random() < 0.85 and tgt == "": tgt = rnd.choice(variants)
            feat = rnd.choice(FEATS + [None, ""])
            op = rnd.choice(["OR", "OR", "OR", "AND"])
            qty = rnd.choice([None, "0", "4", "0.5"])
            par = rnd.choice(parents) if parents else "P1"
            pfr = rnd.choice(["P1", None]) if kind in ("part", "part-sub") else None
            rule_ = rule(pfr if kind in ("part", "part-sub") else None, par if kind != "node" else None, v, feat, op, tgt if tgt else rnd.choice([None, ""]), qty, nid(),
                         rnd.choice([None, None, 90, 120]), rnd.choice([None, None, 150, 100]))
            rules.append(rule_)
    # variants may have their own BOM (children) so a substituted node explodes
    for vv in variants:
        if rnd.random() < 0.5:
            leaves = [x for x in used if x != "P1" and x not in virt and not any(r["productId"] == x for r in rows)]
            k = rnd.sample(leaves, min(len(leaves), 2))    # leaves only: a variant's BOM must not lead back to a virtual product (infinite recursion in the original)
            for i, c in enumerate(k): rows.append(assoc(vv, c, 10 + i * 10))
    # an assoc row for the virtual product's own children (virtual with BOM) sometimes
    feats = rnd.sample(FEATS, rnd.randint(0, 3))
    # discard rules (empty substitute) crash the original (NPE); keep a small share of them, the rest substitutes
    rules = [r for r in rules if r["productIdInSubst"] not in (None, "") or rnd.random() < 0.15]
    root = "P1"
    if rnd.random() < 0.25:   # queried product is a variant of P1 itself: productIdForRules = P1
        root = variants[0]; rows.append(assoc("P1", root, 1, None, None, typ="PRODUCT_VARIANT"))
        for r in list(rows):
            if r["productId"] == "P1" and r["type"] == MT: pass
    case("V", q(root, day), prods, rows, rules, feats)
# W excludeWIPs + single level
for _ in range(500):
    n = rnd.randint(3, 12); nm = names(n); rows, used = tree(nm, rnd.randint(1, 4), 3)
    prods = [prod(x, ptype=rnd.choice(["WIP", "WIP", "RAW_MATERIAL", "FINISHED_GOOD"])) for x in nm]
    case("W", q("P1", 100, wips=rnd.random() < 0.7, typ=rnd.choice([0, 1])), prods, rows)
# E dangling component
for _ in range(300):
    n = rnd.randint(3, 8); nm = names(n); rows, used = tree(nm, rnd.randint(1, 3), 3)
    gone = rnd.choice(nm[1:]); prods = [prod(x) for x in nm if x != gone]
    case("E", q("P1", 100, typ=rnd.choice([0, 0, 1])), prods, rows)

# X substituted-node rules: a virtual component V1 is replaced by a variant VA that has its own BOM with another virtual component V2; rules of V2 name the substituted node V1 or the variant
# Y deep chains: the virtual component sits below depth 2, where the original looks the rules up with a null productIdForRules (getRootNode quirk): only rules without productId match
def vrule(pid, pfor, pin, feat, subst, seq, op="OR", qty=None): return rule(pid, pfor, pin, feat, op, subst, qty, seq)
for fam in range(1600):
    kind = "X" if fam % 2 == 0 else "Y"
    day = 100; feats = rnd.sample(FEATS, rnd.randint(0, 3))
    prods = [prod(x, ptype=rnd.choice(PTYPES)) for x in ["P1", "A", "B", "L1", "L2", "VB1", "VB2"]] + [prod("V1", True), prod("V2", True), prod("VA", False)]
    rows = []; rules = []
    if kind == "X":
        rows += [assoc("P1", "V1", 10), assoc("P1", "L1", 20)]
        rows += [assoc("VA", "V2", 10), assoc("VA", "L2", 20)]
        rules.append(vrule(rnd.choice(["P1", None]), "P1", "V1", rnd.choice(FEATS + [None]), "VA", "01"))
        target_for = rnd.choice(["V1", "VA", "P1", "A"])
    else:
        chain = rnd.choice([["P1", "A", "B"], ["P1", "A", "VA"], ["P1", "L1", "A", "B"]])
        for i in range(len(chain) - 1): rows.append(assoc(chain[i], chain[i + 1], 10))
        rows.append(assoc(chain[-1], "V2", 10)); rows.append(assoc("P1", "L2", 50))
        target_for = chain[-1]
    nr = rnd.randint(1, 3)
    for i in range(nr):
        rules.append(vrule(rnd.choice(["P1", None, "A", None]), rnd.choice([target_for, "V1", None]) if rnd.random() < 0.8 else target_for, "V2", rnd.choice(FEATS + [None, ""]),
                           rnd.choice(["VB1", "VB2", "VB1"]), "%02d" % (i + 2), rnd.choice(["OR", "OR", "AND"]), rnd.choice([None, "3", "0.5"])))
    # a generic node rule (no productIdFor)
    if rnd.random() < 0.4: rules.append(vrule(None, None, "V2", rnd.choice(FEATS + [None]), rnd.choice(["VB1", "VB2"]), "09"))
    case(kind, q("P1", day), prods, rows, rules, feats)

# Z priority of the part-rule lists (own parent first, then the substituted node) over the node rules (ordered by ruleSeqId)
for _ in range(600):
    feats = rnd.sample(FEATS, rnd.randint(0, 3)); day = 100
    prods = [prod(x) for x in ["P1", "L1", "L2", "VB1", "VB2", "VB3"]] + [prod("V1", True), prod("V2", True), prod("VA", False)]
    rows = [assoc("P1", "V1", 10), assoc("VA", "V2", 10), assoc("VA", "L2", 20), assoc("P1", "L1", 20)]
    rules = [vrule(rnd.choice(["P1", None]), "P1", "V1", None, "VA", "01")]
    pool = [("VA", "VB1"), ("V1", "VB2"), ("VA", "VB3"), ("V1", "VB1"), (None, "VB3")]
    for i, (pf, sb) in enumerate(rnd.sample(pool, rnd.randint(2, 4))):
        rules.append(vrule(rnd.choice(["P1", None, "P1"]), pf, "V2", rnd.choice(FEATS + [None]), sb, "%02d" % (i + 2), rnd.choice(["OR", "OR", "OR", "AND"]), rnd.choice([None, "3"])))
    rnd.shuffle(rules[1:]) if False else None
    case("Z", q("P1", day), prods, rows, rules, feats)
# T sequence ties: children with the same sequenceNum are ordered by productIdTo as text (orderBy("sequenceNum", "productIdTo")): "P10" before "P2"
for _ in range(400):
    n = rnd.randint(3, 14); nm = names(n); rows, used = tree(nm, rnd.randint(1, 3), rnd.randint(2, 4))
    for r in rows: r["seq"] = rnd.choice([10, 10, 20])
    allrows = rows + noise(rows, nm, 100); rnd.shuffle(allrows)
    case("T", q("P1", 100), [prod(x, ptype="FINISHED_GOOD" if x == "P1" else None) for x in nm], allrows)
with open("cases/grid.jsonl", "w") as f:
    for c in cases: f.write(json.dumps(c) + "\n")
from collections import Counter
print("cases", len(cases), dict(Counter(c["id"][0] for c in cases)))
