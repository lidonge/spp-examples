#!/usr/bin/env python3
"""Adapter: cases/NAME.jsonl + expected/NAME.jsonl (Solidus oracle) -> .scratch/cases.jsonl + .scratch/expected.jsonl for difftest.py.
Representation only: currency codes arrive as written; S++ compares them with ~= where Ruby uses String#casecmp, rule ItemTotal compares exactly (Ruby ==);
lists become rows (working numeric fields of a row are sent as 0: a missing numeric input field reaches the generated code as null and a comparison throws); the optional tax categories become three flags."""
import json, sys, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "grid"
U = lambda s: s   # codes as received: S++ compares them with ~= (Ruby casecmp)
def tiers(t): return [{"key": k, "value": v} for k, v in t.items()]
def flags(cats): return {"cat1": 1 in cats, "cat2": 2 in cats, "cat3": 3 in cats}
def request(c):
    k = c["kind"]; E = {"result": {}}; C = {"cur": {}, "result": {}}
    if k == "fpit":
        return "computeFlatPercent", dict(C, flatPercent={"amount": c["obj"]["amount"], "percent": c["flat_percent"], "orderCurrency": U(c["obj"]["order_currency"])})
    if k == "pol": return "computeLinePercent", dict(E, linePercent={"amount": c["amount"], "percent": c["percent"]})
    if k == "flat_rate":
        return "computeFlatRate", dict(E, flatRate={"hasObject": c["has_obj"], "objectCurrency": U(c["obj_currency"]), "prefAmount": c["pref_amount"], "prefCurrency": U(c["pref_currency"])})
    if k == "flexi": return "computeFlexiRate", dict(E, flexiRate={"quantity": c["quantity"], "firstItem": c["first"], "additionalItem": c["additional"], "maxItems": c["max_items"]})
    if k == "tfr":
        return "computeTieredFlat", dict(E, tieredFlat={"amount": c["amount"], "objectCurrency": U(c["obj_currency"]), "baseAmount": c["base_amount"], "prefCurrency": U(c["pref_currency"])}, tiers=tiers(c["tiers"]), tierPick={})
    if k == "tp":
        o = c["obj"]
        return "computeTieredPercent", dict(C, tieredPct={"amount": o["amount"], "itemTotal": o["item_total"], "orderCurrency": U(o["order_currency"]), "basePercent": c["base_percent"], "prefCurrency": U(c["pref_currency"])}, tiers=tiers(c["tiers"]), tierPick={})
    if k == "dist":
        rows = [{"amount": h["amount"], "currency": U(h["currency"]), "actionable": h["actionable"], "isTarget": c["target"] == i, "ordinal": 0, "part": 0, "share": 0} for i, h in enumerate(c["line_items"])]
        return "computeDistributed", dict(C, distribution={"prefAmount": c["pref_amount"], "prefCurrency": U(c["pref_currency"]), "defaultCurrency": c["default_currency"], "hasTarget": c["target"] is not None}, distItems=rows, cents={})
    if k in ("tax_item", "tax_order"):
        r = c["rates"][c["rate_idx"]]; rate = dict(amount=r["amount"], included=r["included"], active=r["active"], **flags(r["cats"]))
        if k == "tax_item":
            return "computeTaxItem", dict(E, taxRate=rate, zoneRates=[dict(amount=z["amount"], active=z["active"], **flags(z["cats"])) for z in c["rates"]],
                                          taxItem={"total": c["item"]["total_before_tax"], "category": c["item"]["cat"]}, taxWork={})
        return "computeTaxOrder", dict(E, taxRate=rate, taxItems=[{"total": h["total_before_tax"], "category": h["cat"]} for h in c["line_items"]], taxWork={})
    if k == "itemtotal":
        return "checkItemTotal", dict(E, itemTotalRule={"orderCurrency": c["order_currency"], "prefCurrency": c["pref_currency"], "itemTotal": c["item_total"], "prefAmount": c["pref_amount"], "operator": c["operator"].upper()})
    if k == "minqty":
        return "checkMinimumQuantity", dict(E, quantityRule={"minimum": c["min"]}, qtyLines=[{"quantity": h["quantity"], "actionable": h["actionable"]} for h in c["line_items"]], qtyWork={})
    raise SystemExit("kind " + k)
exp = {}
for l in open("expected/%s.jsonl" % name):
    r = json.loads(l); exp[r["id"]] = r
cj, ej = open(".scratch/cases.jsonl", "w"), open(".scratch/expected.jsonl", "w")
for l in open("cases/%s.jsonl" % name):
    c = json.loads(l); sc, req = request(c); r = exp[c["id"]]
    if "error" in r: continue          # oracle raised: no expectation (none in the grid)
    v = r["result"]
    e = {"result.eligible": v == "true"} if v in ("true", "false") else {"result.amount": v}
    cj.write(json.dumps({"id": c["id"], "scenario": sc, "request": req}) + "\n"); ej.write(json.dumps({"id": c["id"], "expect": e}) + "\n")
