#!/usr/bin/env python3
"""Seeded carts for the Sylius promotion oracle: tools/gen-cases.py [N] [seed] > .scratch/cases/grid.jsonl
Each case: channel, customer (none / guest / registered with previous orders and an optional group), items (product, taxons, unit price, quantity,
minimum price, catalog promotion applied), shipments (shipping charge) and 1-4 pre-qualified promotions in priority order (exclusive, applies to discounted,
0-2 rules, 1-2 actions with channel / filter configurations as the admin forms write them, including missing keys and invalid percentages)."""
import json, random, sys
N = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 20261207)
PRODUCTS = ["P1", "P2", "P3", "P4", "P5", "P6"]
TAXONS = ["T1", "T2", "T3", "T4"]
OPS = [">=", "===", "!==", "<", "<=", ">"]
def price():
    r = rnd.random()
    if r < 0.15: return rnd.randint(1, 20)
    if r < 0.6: return rnd.randint(100, 3000)
    if r < 0.9: return rnd.choice([999, 1000, 1999, 333, 250, 125, 4995, 10000])
    return rnd.randint(3000, 60000)
def pct(order=False):
    r = rnd.random()
    if order and r < 0.06: return rnd.choice([0, 1.5, -0.1])            # invalid for the order percentage discount (0 < p <= 1)
    if r < 0.55: return rnd.randint(1, 100) / 100
    if r < 0.8: return rnd.choice([0.05, 0.1, 0.15, 0.125, 0.175, 0.33, 0.5, 0.07, 1])
    return rnd.randint(1, 999) / 1000
def chan_key(ch): return ch if rnd.random() < 0.9 else ("MOBILE" if ch == "WEB" else "WEB")
def op(cfg):
    if rnd.random() < 0.6: cfg["comparison_operator"] = rnd.choice(OPS)
    return cfg
def rule(ch, items, total_qty, total):
    k = rnd.choice(["cart_quantity", "item_total", "nth_order", "has_taxon", "customer_group", "contains_product"])
    if k == "cart_quantity": c = op({"count": rnd.choice([total_qty, total_qty + 1, max(0, total_qty - 1), rnd.randint(0, 12)])})
    elif k == "item_total": c = {chan_key(ch): op({"amount": rnd.choice([total, total + 1, max(0, total - 1), rnd.randint(0, 20000)])})}
    elif k == "nth_order":
        c = {} if rnd.random() < 0.05 else {"nth": rnd.choice([1, 1, 2, 3, 4, 5]) if rnd.random() < 0.95 else "2"}
    elif k == "has_taxon": c = {} if rnd.random() < 0.05 else {"taxons": rnd.sample(TAXONS, rnd.randint(0, 2))}
    elif k == "customer_group": c = {"group_code": rnd.choice(["G1", "G2"])}
    else: c = {"product_code": rnd.choice(PRODUCTS + [items[0]["product"]])}
    return {"type": k, "configuration": c}
def filters():
    f = {}
    if rnd.random() < 0.3:
        pr = {}
        if rnd.random() < 0.7: pr["min"] = rnd.choice([0, 100, 500, 1000, 2500])
        if rnd.random() < 0.7: pr["max"] = rnd.choice([500, 1000, 3000, 20000])
        f["price_range_filter"] = pr
    if rnd.random() < 0.3: f["taxons_filter"] = {"taxons": rnd.sample(TAXONS, rnd.randint(0, 2))}
    if rnd.random() < 0.2: f["products_filter"] = {"products": rnd.sample(PRODUCTS, rnd.randint(0, 2))}
    return f
def action(ch, total):
    k = rnd.choice(["order_fixed_discount", "order_fixed_discount", "order_percentage_discount", "order_percentage_discount",
                    "unit_fixed_discount", "unit_percentage_discount", "shipping_percentage_discount"])
    if k == "order_fixed_discount":
        c = {chan_key(ch): {"amount": rnd.choice([1, 2, 3, rnd.randint(1, 500), rnd.randint(1, 5000), total, total + 100, rnd.randint(1, max(1, total))])}}
    elif k == "order_percentage_discount": c = {} if rnd.random() < 0.03 else {"percentage": pct(True)}
    elif k in ("unit_fixed_discount", "unit_percentage_discount"):
        cc = {"amount": rnd.choice([0, 1, rnd.randint(1, 300), rnd.randint(1, 3000), 100000])} if k == "unit_fixed_discount" else ({"percentage": pct()} if rnd.random() < 0.95 else {})
        f = filters()
        if f: cc["filters"] = f
        c = {chan_key(ch): cc}
    else: c = {} if rnd.random() < 0.03 else {"percentage": pct()}
    return {"type": k, "configuration": c}
def case(i):
    ch = "WEB"
    r = rnd.random()
    cust = None if r < 0.12 else {"id": None if r < 0.27 else rnd.randint(1, 999), "group": rnd.choice([None, "G1", "G2"]), "orders": rnd.randint(0, 4)}
    items = []
    for n in range(rnd.choice([1, 1, 2, 2, 3, 3, 4, 5])):
        p = price()
        mp = 0 if rnd.random() < 0.7 else rnd.choice([1, p // 2, p - 1, p, rnd.randint(0, p)])
        items.append({"product": rnd.choice(PRODUCTS), "taxons": rnd.sample(TAXONS, rnd.randint(0, 2)), "price": p, "qty": rnd.choice([1, 1, 2, 3, 4, 5, 7]),
                      "minPrice": mp, "catalog": rnd.random() < 0.2})
    total = sum(it["price"] * it["qty"] for it in items); tq = sum(it["qty"] for it in items)
    ships = [rnd.choice([0, 500, 999, rnd.randint(1, 3000)]) for _ in range(rnd.choice([0, 1, 1, 1, 2]))]
    promos = []
    for k in range(rnd.choice([1, 2, 2, 3, 3, 4])):
        promos.append({"code": "PR%d" % k, "exclusive": rnd.random() < 0.25, "discounted": rnd.random() < 0.7,
                       "rules": [rule(ch, items, tq, total) for _ in range(rnd.choice([0, 0, 1, 1, 2]))],
                       "actions": [action(ch, total) for _ in range(rnd.choice([1, 1, 1, 2]))]})
    return {"id": "g%05d" % i, "channel": ch, "customer": cust, "items": items, "shipping": ships, "promotions": promos}
for i in range(N): print(json.dumps(case(i)))
