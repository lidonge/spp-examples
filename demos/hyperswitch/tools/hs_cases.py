#!/usr/bin/env python3
"""Adapter: cases/NAME.jsonl + expected/NAME.jsonl (oracle) -> .scratch/cases.jsonl + .scratch/expected.jsonl for tools/difftest.py.
Representation only: enums are upper snake case; percentages arrive as the original text (S++ validates and converts it with #text);
the amount texts of the original (e.g. "123.45") are the decimal value plus the scale (display digits). The message of a rejected precondition is an APP template,
asserted here against the oracle text. The rate and the tax rate of a surcharge are two Pct participants (rate, tax), empty when the surcharge has none.
Participant names are the S++ short names: money, pct, charge, surcharge, rate, tax, attempt, intent, methodMove, payout, gate.
Float artefact (departure D1): where the original computes with f64 and its result differs from the exact decimal (large amounts, ties of a 3 decimal currency formatted
with 2 decimals, ceil of a product just above an integer), the expectation is the exact value; those cases are listed in .scratch/artefacts.txt."""
import json, sys, os
from decimal import Decimal
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root); os.makedirs(".scratch", exist_ok=True)
name = sys.argv[1] if len(sys.argv) > 1 else "grid"
exp = {}
for l in open("expected/%s.jsonl" % name):
    r = json.loads(l); exp[r["id"]] = r
cj, ej, art = open(".scratch/cases.jsonl", "w"), open(".scratch/expected.jsonl", "w"), []
n = 0
def up(s): return s.upper()
def emit(cid, scen, req, e, rej):
    global n
    e["@failure.code"] = rej; cj.write(json.dumps({"id": cid, "scenario": scen, "request": req}) + "\n"); ej.write(json.dumps({"id": cid, "expect": e}) + "\n"); n += 1
def pct(s):
    return {"text": s}   # the percentage text as received; S++ checks and converts it (string operators v1)
def d(x): return str(Decimal(str(x)))
ACT_TEXT = {"extend authorization": "extend authorization", "increment authorization": "increment authorization"}
for l in open("cases/%s.jsonl" % name):
    c = json.loads(l); r = exp[c["id"]]; op = c["op"]; cid = c["id"]
    if op == "currency":
        dg = 0 if r["zero"] else 3 if r["three"] else 2
        emit(cid, "currencyExponent", {"money": {"currency": up(c["currency"])}}, {"money.digits": dg}, None)
    elif op in ("base_unit", "base_unit_zdc"):
        m = {"currency": up(c["currency"]), "zeroCheck": op == "base_unit_zdc", "minor": c["amount"]}
        if not r["ok"]: emit(cid, "baseUnit", {"money": m}, {}, "AMOUNT_NOT_U32"); continue
        zero = op == "base_unit_zdc" and c["currency"] in ("BIF", "CLP", "DJF", "GNF", "IRR", "JPY", "KMF", "KRW", "MGA", "PYG", "RWF", "UGX", "VND", "VUV", "XAF", "XOF", "XPF")
        sc = 0 if zero else 2
        if r["float_artefact"]: art.append("%s %s %s original %s exact %s" % (cid, op, c, r["value"], r["exact"]))
        else: assert r["value"] == r["exact"]
        emit(cid, "baseUnit", {"money": m}, {"money.major": d(r["exact"]), "money.scale": sc}, None)
    elif op == "major_string":
        if r["float_artefact"]: art.append("%s %s original %s exact %s" % (cid, c, r["value"], r["exact"]))
        dg = r["exact"].partition(".")[2]
        emit(cid, "majorString", {"money": {"currency": up(c["currency"]), "minor": c["amount"]}}, {"money.major": d(r["exact"]), "money.scale": len(dg)}, None)
    elif op == "minor_from_major":
        m = {"currency": up(c["currency"]), "major": d(c["major"])}
        if r["ok"]: emit(cid, "minorFromMajor", {"money": m}, {"money.minor": r["value"]}, None)
        else:
            assert r["error"] == "DecimalToI64ConversionFailure", r
            emit(cid, "minorFromMajor", {"money": m}, {}, "DECIMAL_TO_I64_FAILED")
    elif op == "percentage":
        emit(cid, "percentageValid", {"pct": pct(c["pct"])}, {}, None if r["valid"] else "INVALID_PERCENTAGE")
    elif op == "surcharge":
        p = pct(c["pct"]); p["base"] = c["amount"]
        if not r["valid"]: emit(cid, "applyPercentage", {"pct": p}, {}, "INVALID_PERCENTAGE")
        elif not r["ok"]: emit(cid, "applyPercentage", {"pct": p}, {}, "UNABLE_TO_APPLY_PERCENTAGE")
        else:
            if r["float_artefact"]: art.append("%s %s original %s exact %s" % (cid, c, r["value"], r["exact"]))
            emit(cid, "applyPercentage", {"pct": p}, {"pct.amount": r["exact"]}, None)
    elif op == "surcharge_details":
        g = lambda k: c.get(k, 0)
        ch = {"order": g("order"), "shipping": g("shipping"), "orderTax": g("order_tax"), "prevSurcharge": g("prev_surcharge"), "prevTaxOnSurcharge": g("prev_tax_on_surcharge"), "interest": g("installment_interest"), "offer": g("offer")}
        req = {"charge": ch, "surcharge": {"isRate": "rate" in c, "fixedAmount": g("fixed"), "hasTax": "tax_pct" in c}}
        req["rate"] = pct(c["rate"]) if "rate" in c else {}
        req["tax"] = pct(c["tax_pct"]) if "tax_pct" in c else {}
        if not r["valid"]: emit(cid, "surchargeDetails", req, {}, "INVALID_PERCENTAGE")
        elif not r["ok"]: emit(cid, "surchargeDetails", req, {}, "UNABLE_TO_APPLY_PERCENTAGE")
        else:
            if r["float_artefact"]: art.append("%s original %s/%s exact %s/%s" % (cid, r["surcharge"], r["tax_on_surcharge"], r["exact_surcharge"], r["exact_tax_on_surcharge"]))
            emit(cid, "surchargeDetails", req, {"charge.base": r["base"], "charge.surcharge": r["exact_surcharge"], "charge.taxOnSurcharge": r["exact_tax_on_surcharge"],
                 "charge.totalSurcharge": r["exact_total_surcharge"], "charge.netTotal": r["exact_net_total"], "charge.additional": r["exact_additional"]}, None)
    elif op == "attempt_facts":
        emit(cid, "attemptStatusFacts", {"attempt": {"status": up(c["status"])}}, {"attempt.intent": up(r["intent"]), "attempt.terminal": r["terminal"], "attempt.terminalFailure": r["terminal_failure"],
             "attempt.success": r["success"], "attempt.authorizationSuccess": r["auth_success"], "attempt.updatePaymentMethod": r["update_pm"],
             "attempt.paymentMethod": up(r["pm_status"]), "attempt.relayVoid": up(r["relay_void"])}, None)
    elif op == "intent_facts":
        emit(cid, "intentStatusFacts", {"intent": {"status": up(c["status"])}}, {"intent.terminal": r["terminal"], "intent.manualRetry": r["manual_retry"], "intent.forceSync": r["force_sync"]}, None)
    elif op == "pm_transition":
        emit(cid, "paymentMethodTransition", {"methodMove": {"fromStatus": up(c["from"]), "toStatus": up(c["to"])}}, {"methodMove.allowed": r["allowed"]}, None)
    elif op == "payout_facts":
        emit(cid, "payoutStatusFacts", {"payout": {"status": up(c["status"])}}, {"payout.failure": r["failure"], "payout.terminal": r["terminal"], "payout.nonTerminal": r["non_terminal"]}, None)
    elif op == "action_gate":
        a = c["action"].replace(" ", "_")
        req = {"gate": {"action": up(a), "status": up(c["status"]), "processingVoid": c.get("processing_void", False)}}
        if r["allowed"]: emit(cid, "gateAction", req, {}, None)
        else:
            text = "You cannot %s this payment because it has status %s" % ("confirm" if a == "confirm_customer" else c["action"], c["status"])   # APP template
            assert r["message"] == text, (r["message"], text)
            assert r["code"] == "PreconditionFailed"
            emit(cid, "gateAction", req, {}, "PRECONDITION_FAILED")
open(".scratch/artefacts.txt", "w").write("\n".join(art) + "\n")
print("cases", n, "float artefacts (expectation = exact)", len(art))
