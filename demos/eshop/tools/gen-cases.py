#!/usr/bin/env python3
"""Seeded command-sequence grid for the eShop Ordering.Domain oracle -> cases/grid.jsonl (one sequence per line, see oracle/driver/Program.cs)."""
import itertools, json, os, random
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root); os.makedirs("cases", exist_ok=True)
rnd = random.Random(20261206)
out = []
CREATE = {"userId": "u-1", "userName": "Alice", "street": "1 Main", "city": "Town", "state": "WA", "country": "US", "zip": "98052", "paymentToken": "tok-1", "buyerId": None, "paymentMethodId": None, "orderId": 0}
def order(id_, cmds, **kw):
    c = dict(CREATE); c.update(kw); out.append({"id": id_, "kind": "order", "create": c, "cmds": cmds})
def add(pid, name, price, disc, units): return {"op": "addItem", "productId": pid, "productName": name, "unitPrice": price, "discount": disc, "units": units, "pictureUrl": "p"}
SIMPLE = [{"op": "addItem", "productId": 1, "productName": "Mug", "unitPrice": "12.50", "discount": "0", "units": 2, "pictureUrl": "p"},
          {"op": "addItem", "productId": 2, "productName": "Cap, blue", "unitPrice": "7.99", "discount": "1.5", "units": 1, "pictureUrl": "p"},
          {"op": "addItem", "productId": 3, "productName": "Pin", "unitPrice": "0.10", "discount": "0", "units": 30, "pictureUrl": "p"}]
LIFE = ["awaitingValidation", "stockConfirmed", "paid", "shipped", "cancelled", "stockRejected"]
def life(op): return {"op": op, "rejected": [2, 9]} if op == "stockRejected" else {"op": op}
# 1. lifecycle walks: every sequence of length 1..4 over the six status commands, with 0 / 1 / 3 items
n = 0
for k in range(1, 5):
    for seq in itertools.product(LIFE, repeat=k):
        for ni in (0, 1, 3):
            order("L%d" % n, SIMPLE[:ni] + [life(o) for o in seq], orderId=n % 7 * 11); n += 1
# 2. addOrderItem grid: new line validation and merge rule (higher discount kept, units added), then a different product
n = 0
firsts = list(itertools.product([-1, 0, 1, 3], ["0", "0.01", "2.50", "19.99", "1234.5678"], ["-2", "0", "0.5", "1", "2.50", "7.4999", "10"]))
seconds = list(itertools.product([-2, 0, 1, 4, 5], ["-3", "-1", "0", "0.5", "2.50", "9.99"], ["2.50", "99"]))
for (u1, p1, d1) in firsts:
    for (u2, d2, p2) in seconds:
        order("A%d" % n, [add(7, "Widget", p1, d1, u1), add(7, "Widget2", p2, d2, u2), add(8, "Other", "3.333333", "3", 3)]); n += 1
# edge: discount equal to / just above the line total
for u in (1, 2, 5):
    for p in ("0.01", "2.50", "19.99"):
        total = __import__("decimal").Decimal(p) * u
        for dd in ("-0.000001", "0", "0.000001"):
            d = str(total + __import__("decimal").Decimal(dd))
            order("E%d_%s_%s" % (u, p, dd), [add(1, "E", p, d, u), add(1, "E", p, d, 1)])
# adding items in every status (no status guard in the original)
for j, seq in enumerate([[], ["awaitingValidation"], ["awaitingValidation", "stockConfirmed"], ["awaitingValidation", "stockConfirmed", "paid"], ["awaitingValidation", "stockConfirmed", "paid", "shipped"], ["cancelled"]]):
    order("AS%d" % j, SIMPLE[:1] + [{"op": o} for o in seq] + [add(2, "Late", "5", "1", 2), add(1, "Mug", "1", "3", 1), {"op": "total"}])
# 3. totals with decimals, random item sets
for n in range(400):
    cmds = []
    for _ in range(rnd.randint(1, 6)):
        scale = rnd.choice([0, 1, 2, 2, 3, 4, 6]); price = "%.*f" % (scale, rnd.uniform(0, 500))
        units = rnd.choice([1, 1, 2, 3, 7, 10, 100, 999]); cmds.append(add(rnd.randint(1, 4), "P%d" % rnd.randint(1, 4), price, "0", units))
    cmds.append({"op": "total"}); order("T%d" % n, cmds)
for j, (p, u) in enumerate([("0.0000001", 3), ("79228162514264337593543950.335", 1000), ("0.1", 3), ("0.3", 3), ("33.333333", 3), ("1E-6", 5)]):
    order("TX%d" % j, [add(1, "X", p, "0", u), add(2, "Y", p, "0", u), {"op": "total"}])
order("T_empty", [{"op": "total"}])
# 4. stock rejected: subsets of rejected ids in every status, product names with commas and an empty name
NAMES = [add(1, "Mug", "5", "0", 1), add(2, "Cap, blue", "5", "0", 1), add(3, "", "5", "0", 1), add(4, "Pin", "5", "0", 1)]
PATH = {"Submitted": [], "AwaitingValidation": ["awaitingValidation"], "StockConfirmed": ["awaitingValidation", "stockConfirmed"], "Paid": ["awaitingValidation", "stockConfirmed", "paid"],
        "Shipped": ["awaitingValidation", "stockConfirmed", "paid", "shipped"], "Cancelled": ["cancelled"]}
n = 0
for st, path in PATH.items():
    for r in [[], [1], [2], [3], [4], [9], [1, 2], [2, 1], [4, 3, 2, 1], [1, 1, 2], [2, 9, 3], [1, 2, 3, 4, 5]]:
        order("R%d" % n, NAMES + [{"op": o} for o in path] + [{"op": "stockRejected", "rejected": r}, {"op": "stockRejected", "rejected": [1]}]); n += 1
order("R_noitems", [{"op": "awaitingValidation"}, {"op": "stockRejected", "rejected": [1]}])
# every command from every status (6 statuses x 6 commands x twice in a row), with and without items
n = 0
for st, path in PATH.items():
    for op in LIFE:
        for ni in (0, 2):
            order("S%d" % n, SIMPLE[:ni] + [{"op": o} for o in path] + [life(op), life(op), {"op": "total"}]); n += 1
# 5. payment method set on the order, create variants
n = 0
for bid in (None, 0, 5):
    for pid in (None, 0, 3):
        order("V%d" % n, [{"op": "paymentVerified", "buyerId": 9, "paymentId": 4}, {"op": "paymentVerified", "buyerId": -1, "paymentId": 0}, {"op": "awaitingValidation"}], buyerId=bid, paymentMethodId=pid, orderId=n); n += 1
# 6. buyer aggregate
TOK = ["t1", "t2", "T1", " ", "", None, "t 1"]
n = 0
for ident, name in [("g-1", "Bob"), ("", "Bob"), (" ", "Bob"), (None, "Bob"), ("g-1", ""), ("g-1", "  "), ("g-1", None), ("", ""), (None, None)]:
    out.append({"id": "BC%d" % n, "kind": "buyer", "create": {"identity": ident, "name": name}, "cmds": [{"op": "verifyPayment", "alias": "a", "token": "t1", "orderId": 1}]}); n += 1
n = 0
for k in range(1, 5):
    for seq in itertools.product(TOK[:6], repeat=k) if k < 4 else [tuple(rnd.choice(TOK) for _ in range(4)) for _ in range(600)]:
        out.append({"id": "B%d" % n, "kind": "buyer", "create": {"identity": "g-%d" % (n % 3), "name": "Bob"},
                    "cmds": [{"op": "verifyPayment", "alias": "al%d" % i, "token": t, "orderId": n % 5 + i} for i, t in enumerate(seq)]}); n += 1
with open("cases/grid.jsonl", "w") as f:
    for o in out: f.write(json.dumps(o) + "\n")
print(len(out), "sequences")
