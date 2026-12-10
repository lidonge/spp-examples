#!/usr/bin/env python3
"""Seeded case grid for the Medusa pricing/totals slice -> cases/grid.jsonl (input of oracle/oracle.mjs).
Kinds: cart (decorateCartTotals), pitems (computeActions for items), pship (computeActions for shipping methods)."""
import json, os, random, sys
from decimal import Decimal
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root); os.makedirs("cases", exist_ok=True)
R = random.Random(20261207)
N_CART, N_PITEMS, N_PSHIP = [int(x) for x in sys.argv[1:4]] if len(sys.argv) > 3 else (6000, 3000, 1500)
ALLCUR = "AFN ALL AMD BIF CLP COP CRC DJF GNF HUF IDR IQD IRR IRT ISK JPY KMF KRW LBP MGA MMK MNT MUR PKR PYG RSD RWF SOS SYP TZS UGX UZS VND XAF XOF XPF YER ZMK ZWL BHD JOD KWD LYD OMR TND USD CAD EUR AED AOA ARS AUD AWG AZN BAM BDT BGN BND BOB BRL BWP BYN BZD CDF CHF CNY CVE CZK DKK DOP DZD EEK EGP ERN ETB GBP GEL GHS GMD GTQ HKD HNL HRK HTG ILS INR JMD KES KHR KZT LKR LTL LVL MAD MDL MKD MOP MWK MXN MYR MZN NAD NGN NIO NOK NPR NZD PAB PEN PHP PLN QAR RON RUB SAR SDG SEK SGD THB TOP TJS TRY TTD TWD UAH UYU VEF ZAR".split()
CUR = ["USD", "USD", "EUR", "usd", "xxx", "jpy", "kwd"] + ALLCUR
PRICES = ["0", "0.01", "0.99", "1", "5", "9.99", "10", "19.99", "24.5", "100", "123.45", "999.99", "1234.5678", "0.3333", "7.125", "50.005", "2500", "0.0001", "33.3333", "15.15"]
QTY = ["0", "1", "1", "2", "2", "3", "4", "5", "7", "10", "12", "1.5", "2.25", "0.5", "2097152", "4194304", "3", "6", "9"]
RATES = ["0", "5", "7.5", "8.25", "8.875", "10", "19", "20", "25.5", "0.0001", "6.625", "12.3456", "100", "21"]
ADJ = ["0", "0.01", "1", "2.5", "3.33", "5", "10", "12.3456", "0.005", "7.77", "19.99", "50", "1000", "-2.5", "0.3333", "33.3333", "100"]
TRI = [None, None, True, False]
def pick(l): return R.choice(l)
def tax_lines(maxn=3):
    return [{"rate": pick(RATES)} for _ in range(R.choice([0, 0, 1, 1, 1, 2, 2, 3][: 8 if maxn >= 3 else 6]))]
def cart_case(i):
    nitems = R.choice([0, 1, 1, 1, 2, 2, 3, 4]); nship = R.choice([0, 0, 1, 1, 1, 2])
    c = {"id": "cart-%d" % i, "kind": "cart", "currency": pick(CUR), "include_taxes": pick([None, True, False, False]), "region": pick([None, {"automatic_taxes": True}, {"automatic_taxes": False}, {"automatic_taxes": False}]), "items": [], "shipping_methods": None, "credit_lines": None, "summary": None}
    for _ in range(nitems):
        q = pick(QTY)
        it = {"unit_price": pick(PRICES), "quantity": q, "is_tax_inclusive": pick(TRI), "tax_lines": tax_lines(), "adjustments": [], "detail": None}
        for _ in range(R.choice([0, 0, 1, 1, 2, 3])):
            a = {"amount": pick(ADJ), "is_tax_inclusive": pick([None, True, False])}
            if R.random() < 0.05: del a["amount"]
            it["adjustments"].append(a)
        if R.random() < 0.35:
            d = {}
            keys = ["fulfilled_quantity", "shipped_quantity", "return_requested_quantity", "return_received_quantity", "return_dismissed_quantity", "written_off_quantity"]
            for k in keys:
                if R.random() < 0.5:
                    if k.startswith("return") and Decimal(q) == 0: continue
                    d[k] = str(R.choice([0, 0, 1, 1, 2, 3]))
            it["detail"] = d if d else None
        c["items"].append(it)
    if nship or R.random() < 0.3:
        c["shipping_methods"] = []
        for _ in range(nship):
            s = {"amount": pick(PRICES + ["8", "12.5", "4.99"]), "is_tax_inclusive": pick(TRI), "tax_lines": tax_lines(2), "adjustments": [{"amount": pick(ADJ)} for _ in range(R.choice([0, 0, 1, 2]))]}
            c["shipping_methods"].append(s)
    if R.random() < 0.3:
        c["credit_lines"] = [({"amount": pick(["0", "0.004", "0.0004", "0.01", "5", "12.34", "0.001", "100", "0.0049", "0.0001"])} if R.random() > 0.05 else {}) for _ in range(R.choice([0, 1, 1, 2, 3]))]
    if R.random() < 0.3:
        c["summary"] = {"auto": True, "delta": pick(["0", "0", "0.004", "-0.004", "0.005", "0.01", "-0.01", "0.011", "0.0005", "0.001", "-0.001", "0.5", "3"])}
    return c
def promo_case_items(i):
    typ = pick(["percentage", "fixed"]); alloc = pick(["each", "across", "once"]); n = R.choice([1, 2, 2, 3, 3, 4, 5])
    p = {"type": typ, "allocation": alloc, "target_type": pick(["items", "items", "order"]), "value": pick(["5", "10", "15", "20", "25.5", "33.3333", "50", "100"] if typ == "percentage" else ["1", "2.5", "5", "10", "15.55", "20", "50", "100", "250", "0.01", "0.0001", "0.0002"]),
         "max_quantity": pick([None, 0, 1, 1, 2, 3, 5]), "is_tax_inclusive": pick([False, False, True]), "code": "PROMO%d" % i, "budget": None}
    if alloc == "once" and p["max_quantity"] in (None, 0): p["max_quantity"] = pick([1, 2, 3, 5])
    if R.random() < 0.4:
        bt = pick(["usage", "spend", "use_by_attribute", "spend_by_attribute"])
        p["budget"] = {"id": "b1", "type": bt, "limit": pick([None, 0, 1, 2, 3, "10", "25", "60.5", "100", "1000"]), "used": pick(["0", "0", "1", "2", "5", "20.25"]),
                       "attribute_used": pick([None, None, "0", "1", "3", "40"]), "allotted": pick([None, "0", "5", "12.5"])}
    items = []
    for k in range(n):
        sub = Decimal(pick(["0", "10", "20", "25", "49.99", "100", "150", "250", "75.5", "300", "1", "1000", "33.33", "-5", "199.99", "2097151", "0.01", "0.0001", "0.0002", "0.00015"]))
        rate = Decimal(pick(["0", "0", "0.05", "0.0825", "0.2", "0.19"]))
        orig = (sub * (1 + rate)).quantize(Decimal("0.0001"))
        it = {"id": "i%d" % k, "subtotal": str(sub), "original_total": str(orig), "quantity": str(R.choice([1, 1, 2, 3, 4, 5, 10, 1, 2097152] if k == 1 and sub == 1 else [1, 1, 2, 3, 4, 5, 10, "1.5"])), "is_discountable": pick([None, None, None, True, False]),
              "applied": pick([None, None, None, "0", "5", "12.5", "10", "50"])}
        items.append(it)
    if R.random() < 0.08 and n >= 2:  # exact 1/2^21 share
        items[0]["subtotal"] = items[0]["original_total"] = "1"; items[1]["subtotal"] = items[1]["original_total"] = "2097151"; items[0]["quantity"] = "1"; items[1]["quantity"] = "1"; p["is_tax_inclusive"] = False
        p["allocation"] = "across"; p["type"] = "fixed"
    if p["is_tax_inclusive"]:
        for it in items:
            if Decimal(it["subtotal"]) <= 0: it["original_total"] = it["subtotal"]
    return {"id": "pitems-%d" % i, "kind": "pitems", "promotion": p, "items": items}
def promo_case_ship(i):
    typ = pick(["percentage", "fixed"]); alloc = pick(["each", "across", "once"]); n = R.choice([1, 2, 2, 3, 4])
    p = {"type": typ, "allocation": alloc, "value": pick(["5", "10", "20", "33.3333", "50", "100"] if typ == "percentage" else ["1", "2.5", "5", "10", "15", "20", "100"]),
         "max_quantity": pick([None, 1, 2, 3]), "code": "SHIP%d" % i, "budget": None}
    if alloc == "once" and p["max_quantity"] is None: p["max_quantity"] = pick([1, 2])
    if R.random() < 0.4:
        p["budget"] = {"id": "b1", "type": pick(["usage", "spend", "spend_by_attribute", "use_by_attribute"]), "limit": pick([None, 1, 2, "5", "10", "25.5", "100"]), "used": pick(["0", "1", "5"]), "attribute_used": pick([None, None, "0", "2"]), "allotted": pick([None, "0", "3"])}
    ms = [{"id": "m%d" % k, "subtotal": pick([None, "0", "5", "8", "12.5", "4.99", "20", "100", "33.33", "0.01", "0.0001"]), "applied": pick([None, None, "0", "2", "5", "12.5"])} for k in range(n)]
    return {"id": "pship-%d" % i, "kind": "pship", "promotion": p, "methods": ms}
with open("cases/grid.jsonl", "w") as f:
    for i in range(N_CART): f.write(json.dumps(cart_case(i)) + "\n")
    for i in range(N_PITEMS): f.write(json.dumps(promo_case_items(i)) + "\n")
    for i in range(N_PSHIP): f.write(json.dumps(promo_case_ship(i)) + "\n")
