#!/usr/bin/env python3
"""Adapter (representation only, no business logic): .scratch/cases/NAME.jsonl + .scratch/expected/NAME.jsonl (Sylius oracle) -> .scratch/cases.jsonl + .scratch/expected.jsonl.
The cart becomes rows: items, one Unit row per unit (creation order), shipments, promotions in priority order, rules, actions; lists of codes become
Taxon / RuleCode / TaxonFilter / ProductFilter rows. Configuration arrays become flags: hasConfig = the key the original reads exists (channel code, nth as an integer,
taxons, percentage), hasOp = comparison_operator given (when it is not, op carries the placeholder LT, never read by a correct rule: a slip that reads it instead of the default >= shows as differences). Percentages are passed as the decimal text of the configuration. Working fields of rows are sent as 0."""
import json, sys, os
from decimal import Decimal
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "grid"
OPS = {">=": "GTE", "===": "EQ", "!==": "NE", "<": "LT", "<=": "LTE", ">": "GT"}
RULES = {"cart_quantity": "CART_QUANTITY", "item_total": "ITEM_TOTAL", "nth_order": "NTH_ORDER", "has_taxon": "HAS_TAXON", "customer_group": "CUSTOMER_GROUP", "contains_product": "CONTAINS_PRODUCT"}
ACTIONS = {"order_fixed_discount": "ORDER_FIXED", "order_percentage_discount": "ORDER_PERCENTAGE", "unit_fixed_discount": "UNIT_FIXED", "unit_percentage_discount": "UNIT_PERCENTAGE", "shipping_percentage_discount": "SHIPPING_PERCENTAGE"}
def request(c):
    ch = c["channel"]; cu = c["customer"]
    cart = {"channel": ch, "hasCustomer": cu is not None, "registered": cu is not None and cu["id"] is not None, "hasGroup": cu is not None and cu["group"] is not None,
            "groupCode": (cu or {}).get("group") or "-", "previousOrders": (cu or {}).get("orders", 0), "itemsTotal": 0, "nonDiscountedTotal": 0, "totalQuantity": 0, "itemCount": 0}
    items, units, taxons = [], [], []
    for n, it in enumerate(c["items"]):
        items.append({"ordinal": n, "product": it["product"], "unitPrice": it["price"], "quantity": it["qty"], "minPrice": it["minPrice"], "catalog": it["catalog"],
                      "total": 0, "base": 0, "share": 0, "promotion": 0, "minWork": 0, "inSet": False, "filtered": False})
        units += [{"itemNo": n, "seq": q, "unitPrice": it["price"], "minPrice": it["minPrice"], "ord": 0, "unitAdj": 0, "total": 0, "rank": 0} for q in range(it["qty"])]
        taxons += [{"itemNo": n, "code": t} for t in it["taxons"]]
    promos, rules, actions, rcodes, tfilters, pfilters = [], [], [], [], [], []
    for k, p in enumerate(c["promotions"]):
        promos.append({"ordinal": k, "exclusive": p["exclusive"], "discounted": p["discounted"], "applied": False, "amount": 0})
        for r in p["rules"]:
            t, cfg = r["type"], r["configuration"]; no = len(rules)
            row = {"promoNo": k, "ordinal": no, "kind": RULES[t], "hasConfig": True, "hasOp": False, "op": "LT", "amount": 0, "code": "-"}
            if t == "cart_quantity": src = cfg; row["amount"] = cfg["count"]
            elif t == "item_total":
                src = cfg.get(ch); row["hasConfig"] = src is not None
                if src: row["amount"] = src["amount"]
            else: src = {}
            if src and "comparison_operator" in src: row["hasOp"] = True; row["op"] = OPS[src["comparison_operator"]]
            if t == "nth_order":
                row["hasConfig"] = isinstance(cfg.get("nth"), int)
                if row["hasConfig"]: row["amount"] = cfg["nth"]
            if t == "has_taxon":
                row["hasConfig"] = "taxons" in cfg; rcodes += [{"ruleNo": no, "code": x} for x in cfg.get("taxons", [])]
            if t == "customer_group": row["code"] = cfg["group_code"]
            if t == "contains_product": row["code"] = cfg["product_code"]
            rules.append(row)
        for a in p["actions"]:
            t, cfg = a["type"], a["configuration"]; no = len(actions)
            row = {"promoNo": k, "ordinal": no, "kind": ACTIONS[t], "hasConfig": False, "amount": 0, "percentage": "0", "hasMin": False, "hasMax": False, "priceMin": 0, "priceMax": 0}
            if t == "order_fixed_discount" and ch in cfg: row["hasConfig"] = True; row["amount"] = cfg[ch]["amount"]
            if t in ("order_percentage_discount", "shipping_percentage_discount") and "percentage" in cfg: row["hasConfig"] = True; row["percentage"] = str(cfg["percentage"])
            if t in ("unit_fixed_discount", "unit_percentage_discount") and ch in cfg:
                cc = cfg[ch]
                if t == "unit_fixed_discount": row["hasConfig"] = True; row["amount"] = cc["amount"]
                elif "percentage" in cc: row["hasConfig"] = True; row["percentage"] = str(cc["percentage"])
                f = cc.get("filters", {}); pr = f.get("price_range_filter", {})
                if "min" in pr: row["hasMin"] = True; row["priceMin"] = pr["min"]
                if "max" in pr: row["hasMax"] = True; row["priceMax"] = pr["max"]
                tfilters += [{"actionNo": no, "code": x} for x in f.get("taxons_filter", {}).get("taxons", [])]
                pfilters += [{"actionNo": no, "code": x} for x in f.get("products_filter", {}).get("products", [])]
            actions.append(row)
    ships = [{"shipping": s, "adj": 0} for s in c["shipping"]]
    return "applyPromotions", {"cart": cart, "items": items, "units": units, "ships": ships, "promos": promos, "rules": rules, "actions": actions,
                               "taxons": taxons, "ruleCodes": rcodes, "taxonFilters": tfilters, "productFilters": pfilters}
exp = {}
for l in open(".scratch/expected/%s.jsonl" % name):
    r = json.loads(l); exp[r["id"]] = r
os.makedirs(".scratch", exist_ok=True)
cj, ej = open(".scratch/cases.jsonl", "w"), open(".scratch/expected.jsonl", "w")
for l in open(".scratch/cases/%s.jsonl" % name):
    c = json.loads(l); sc, req = request(c); r = exp[c["id"]]
    if "error" in r: continue
    e = {("cart.itemsTotal" if k == "itemsTotal" else k[:-5] + ".unitAdj" if k.endswith(".unit") else k): ((v == "true") if v in ("true", "false") else v) for k, v in r["expect"].items()}
    cj.write(json.dumps({"id": c["id"], "scenario": sc, "request": req}) + "\n"); ej.write(json.dumps({"id": c["id"], "expect": e}) + "\n")
