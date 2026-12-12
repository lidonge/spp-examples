#!/usr/bin/env python3
"""Adapter: cases/NAME.resolved.jsonl + expected/NAME.jsonl (Medusa oracle) -> .scratch/cases.jsonl + .scratch/expected.jsonl for difftest.py.
Representation only: currency upper-cased (the original calls toUpperCase); tri-state is_tax_inclusive becomes the TaxMode enum;
detail quantities become one row per defined quantity; an undefined optional number is left out of the request; the is_discountable flag
is sent inverted (undiscountable); budget, limit and attribute usage use the field names of the S++ roles."""
import gzip, json, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "grid"
MODE = {None: "DEFAULT", True: "INCLUSIVE", False: "EXCLUSIVE"}
DETAILS = (("fulfilled_quantity", "FULFILLED"), ("shipped_quantity", "SHIPPED"), ("return_requested_quantity", "RETURN_REQUESTED"),
           ("return_received_quantity", "RETURN_RECEIVED"), ("return_dismissed_quantity", "RETURN_DISMISSED"), ("written_off_quantity", "WRITTEN_OFF"))
def given(d, k): return k in d and d[k] is not None
def lines(x): return [{"rate": t["rate"]} for t in x["tax_lines"]]
def adjustments(x): return [({"amount": a["amount"]} if "amount" in a else {}) | {"inclusive": bool(a.get("is_tax_inclusive"))} for a in x["adjustments"]]
def cart_req(c):
    items = []
    for it in c["items"]:
        d = it.get("detail") or {}
        items.append({"taxMode": MODE[it["is_tax_inclusive"]], "unitPrice": it["unit_price"], "quantity": it["quantity"], "taxLines": lines(it),
                      "adjustments": adjustments(it), "details": [{"kind": k, "quantity": d[f]} for f, k in DETAILS if given(d, f)]})
    ships = [{"taxMode": MODE[s["is_tax_inclusive"]], "amount": s["amount"], "taxLines": lines(s), "adjustments": adjustments(s)} for s in c["shipping_methods"] or []]
    cart = {"currency": c["currency"].upper(), "includeTaxes": bool(c["include_taxes"]), "automaticTaxes": bool((c["region"] or {}).get("automatic_taxes")),
            "items": items, "shippingLines": ships, "creditLines": [({"amount": l["amount"]} if given(l, "amount") else {}) for l in c["credit_lines"] or []]}
    if c["summary"]: cart |= {"summarized": True, "transactionTotal": c["summary"].get("transaction_total", 0)}
    return "computeCartTotals", {"cart": cart}
def promo(p, **rows):
    b = p["budget"]
    out = {"type": p["type"].upper(), "allocation": p["allocation"].upper(), "value": p["value"], "taxInclusive": bool(p.get("is_tax_inclusive")),
           "budgetType": b["type"].upper() if b else "NONE", "used": (b or {}).get("used", 0), "allotted": (b or {}).get("allotted") or 0,
           "items": [], "methods": [], "actions": []} | rows
    if p["max_quantity"] is not None: out |= {"hasMaxQuantity": True, "maxQuantity": p["max_quantity"]}
    if b and b["limit"] is not None: out["limit"] = b["limit"]
    if b and b["attribute_used"] is not None: out |= {"hasAttributeUsed": True, "attributeUsed": b["attribute_used"]}
    return {"promotion": out}
def pitems_req(c):
    rows = [{"id": i["id"], "subtotal": i["subtotal"], "originalTotal": i["original_total"], "quantity": i["quantity"],
             "undiscountable": i["is_discountable"] is False, "applied": i["applied"] or 0} for i in c["items"]]
    return "computeItemPromotion", promo(c["promotion"], items=rows)
def pship_req(c):
    rows = [{"id": m["id"], "applied": m["applied"] or 0} | ({"subtotal": m["subtotal"]} if m["subtotal"] is not None else {}) for m in c["methods"]]
    return "computeShippingPromotion", promo(c["promotion"], methods=rows)
def rows(path):
    """The stored files are gzip compressed; a freshly written plain file wins."""
    return open(path) if os.path.exists(path) else gzip.open(path + ".gz", "rt")
exp = {}
for l in rows("expected/%s.jsonl" % name):
    r = json.loads(l); exp[r["id"]] = r
os.makedirs(".scratch", exist_ok=True)
cj, ej = open(".scratch/cases.jsonl", "w"), open(".scratch/expected.jsonl", "w")
for l in rows("cases/%s.resolved.jsonl" % name):
    c = json.loads(l); r = exp[c["id"]]
    if "error" in r: continue
    sc, req = {"cart": cart_req, "pitems": pitems_req, "pship": pship_req}[c["kind"]](c)
    cj.write(json.dumps({"id": c["id"], "scenario": sc, "request": req}) + "\n"); ej.write(json.dumps({"id": c["id"], "expect": r["expect"]}) + "\n")
