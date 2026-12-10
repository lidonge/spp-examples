#!/usr/bin/env python3
"""Adapter: cases/NAME.jsonl + expected/NAME.jsonl (eShop Ordering.Domain oracle) -> .scratch/cases.jsonl + .scratch/expected.jsonl for difftest.py.
Every oracle step (state before, command) is one S++ scenario call; the expected side is the state after, the event and the rejection code.
Representation only: enum names are upper snake case, nullable values are has* flags, blank strings arrive as flags (APP normalisation), line lists are plain lists (AddOrderItem and VerifyOrAddPaymentMethod append with `+=`),
the Order constructors key/buyer/payment arguments arrive as the Orders own fields, and a returned payment method is named by its token (unique: SingleOrDefault).
Steps where the original threw after it had already changed state (AddOrderItem: new discount stored, then AddUnits throws) expect the unchanged state: S++ rejects without state change;
the original never persists that object (see README, departure D1); such steps are counted in .scratch/partial.txt."""
import json, sys, os, re
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
name = sys.argv[1] if len(sys.argv) > 1 else "grid"
def snake(s): return re.sub(r"(?<!^)(?=[A-Z])", "_", s).upper()
def blank(s): return s is None or s.strip() == ""
CODE = {"Invalid number of units": "INVALID_UNITS", "The total of order item is lower than applied discount": "DISCOUNT_EXCEEDS_TOTAL", "Discount is not valid": "INVALID_DISCOUNT", "Invalid units": "INVALID_UNITS_ADDED",
        "paymentToken": "BLANK_PAYMENT_TOKEN"}
def code(exc):
    if exc is None: return None
    m = exc["message"]
    if exc["type"] == "OverflowException": return "TOTAL_OVERFLOW"
    if exc["type"] == "ArgumentNullException": return "BLANK_BUYER_IDENTITY" if "identity" in m else "BLANK_BUYER_NAME"
    if m.startswith("Is not possible to change the order status"): return "SHIP_NOT_PAID" if m.endswith("to Shipped.") else "CANCEL_AFTER_PAYMENT"
    return CODE[m]
SCEN = {"addItem": "addOrderItem", "paymentVerified": "setPaymentMethodVerified", "awaitingValidation": "setAwaitingValidationStatus", "stockConfirmed": "setStockConfirmedStatus", "paid": "setPaidStatus",
        "shipped": "setShippedStatus", "cancelled": "setCancelledStatus", "stockRejected": "setCancelledStatusWhenStockIsRejected", "total": "getTotal", "verifyPayment": "verifyOrAddPaymentMethod"}
TEXT = {"STOCK_CONFIRMED": "All the items were confirmed with available stock.", "PAID": "The payment was performed at a simulated \"American Bank checking bank account ending on XX35071\"",
        "SHIPPED": "The order was shipped.", "CANCELLED": "The order was cancelled."}
def kind_of(s):
    d = s["description"]
    if d is None: return "NONE"
    for k, t in TEXT.items():
        if d == t: return k
    assert d.startswith("The product items don't have stock: (") and d.endswith(")."); return "STOCK_REJECTED"
def order_json(s):
    o = {"orderNumber": s["orderId"], "status": snake(s["status"]), "hasBuyer": s["buyerId"] is not None, "buyerNumber": s["buyerId"] or 0, "hasPayment": s["paymentId"] is not None,
         "paymentNumber": s["paymentId"] or 0, "total": "0", "descriptionKind": kind_of(s)}
    return o
def lines_json(s):
    rows = [{"productNumber": i["productId"], "productName": i["productName"], "unitPrice": i["unitPrice"], "discount": i["discount"], "units": i["units"]} for i in s["items"]]
    return rows
def order_expect(s, lines=True):
    o = order_json(s); e = {}
    for k in ("status", "descriptionKind", "hasBuyer", "hasPayment"): e["order." + k] = o.get(k)
    if o["hasBuyer"]: e["order.buyerNumber"] = o["buyerNumber"]
    if o["hasPayment"]: e["order.paymentNumber"] = o["paymentNumber"]
    if lines: e.update(lines_expect(s))
    return e
def lines_expect(s):
    e = {"orderLines.%d.productNumber" % len(s["items"]): None}   # no row beyond the last
    for n, r in enumerate(lines_json(s)):
        for k, v in r.items(): e["orderLines.%d.%s" % (n, k)] = v
    return e
def event_expect(evs, p="domainEvent.", methods=None):
    if not evs: return {p + "kind": "NONE"}
    assert len(evs) == 1; ev = evs[0]; t = ev["type"]
    e = {p + "kind": snake(t)}
    if t == "OrderStarted": e.update({p + "userCode": ev["userId"], p + "userName": ev["userName"], p + "paymentToken": ev["paymentToken"]})
    else:
        e[p + "orderNumber"] = ev["orderId"]
        if "itemCount" in ev: e[p + "itemCount"] = ev["itemCount"]
        if "paymentIndex" in ev: e[p + "paymentToken"] = methods[ev["paymentIndex"]]["token"]
    return e
def buyer_json(b, n):
    return {"identity": b["identity"], "name": b["name"], "identityBlank": blank(b["identity"]), "nameBlank": blank(b["name"])}
def methods_json(b):
    rows = [{"alias": m["alias"], "token": m["token"]} for m in b["methods"]]
    return rows
cj, ej = open(".scratch/cases.jsonl", "w"), open(".scratch/expected.jsonl", "w")
partial = []; n = 0
def emit(cid, scen, req, exp, rej):
    global n
    exp["_rejected"] = rej; cj.write(json.dumps({"id": cid, "scenario": scen, "request": req}) + "\n"); ej.write(json.dumps({"id": cid, "expect": exp}) + "\n"); n += 1
for l in open("cases/%s.jsonl" % name):
    c = json.loads(l); r = json.loads(open("expected/%s.jsonl" % name).readline()) if False else None
exp_by_id = {}
for l in open("expected/%s.jsonl" % name):
    r = json.loads(l); exp_by_id[r["id"]] = r
for l in open("cases/%s.jsonl" % name):
    c = json.loads(l); r = exp_by_id[c["id"]]; cr = c["create"]; cx = r["create"]
    if c["kind"] == "order":
        req = {"order": {"orderNumber": cr["orderId"], "hasBuyer": cr["buyerId"] is not None, "buyerNumber": cr["buyerId"] or 0, "hasPayment": cr["paymentMethodId"] is not None, "paymentNumber": cr["paymentMethodId"] or 0},
               "newOrder": {"userCode": cr["userId"], "userName": cr["userName"], "paymentToken": cr["paymentToken"]}, "domainEvent": {"kind": "NONE"}}
        e = order_expect(cx["state"]); e.update(event_expect(cx["events"])); emit(c["id"] + "#c", "createOrder", req, e, None)
    else:
        b = {"identity": cr["identity"], "name": cr["name"]}
        req = {"buyer": buyer_json(b, 0)}
        rej = code(cx["exception"])
        emit(c["id"] + "#c", "createBuyer", req, {}, rej)
        if rej: continue
    for i, s in enumerate(r["steps"]):
        cmd = s["cmd"]; op = cmd["op"]; rej = code(s["exception"]); before = s["before"]; after = before if (s.get("partial") or rej) else s["after"]
        if s.get("partial"): partial.append(c["id"] + "#%d" % i)
        cid = "%s#%d" % (c["id"], i)
        if c["kind"] == "order":
            req = {"order": order_json(before)}
            if op == "addItem":   # AddOrderItem changes only the lines
                req = {"orderLines": lines_json(before), "orderLine": {"productNumber": cmd["productId"], "productName": cmd["productName"], "unitPrice": cmd["unitPrice"], "discount": cmd["discount"], "units": cmd["units"]}}
            elif op == "paymentVerified": req["paymentVerification"] = {"buyerNumber": cmd["buyerId"], "paymentNumber": cmd["paymentId"]}
            elif op == "stockRejected":
                rp = [{"productNumber": x} for x in cmd["rejected"]]
                req.update({"orderLines": lines_json(before), "rejectedProducts": rp})
            elif op == "total": req["orderLines"] = lines_json(before)
            else: req["domainEvent"] = {"kind": "NONE"}
            if op in ("awaitingValidation", "paid"): req["orderLines"] = lines_json(before)
            e = lines_expect(after) if op == "addItem" else order_expect(after, op == "stockRejected") if op != "total" else {}
            if op == "stockRejected" and not rej and after["status"] == "Cancelled" and before["status"] == "AwaitingValidation":
                # APP format template: the text is built from the marked lines (names joined with ", ")
                names = [i["productName"] for i in after["items"] if i["productId"] in cmd["rejected"]]
                assert after["description"] == "The product items don't have stock: (%s)." % ", ".join(n or "" for n in names), cid
                for n_, i in enumerate(after["items"]): e["orderLines.%d.stockRejected" % n_] = i["productId"] in cmd["rejected"]
            if op == "total" and rej is None: e["order.total"] = s["result"]
            if op in ("awaitingValidation", "stockConfirmed", "paid", "shipped", "cancelled"): e.update(event_expect(s["events"] if not rej else []))
            emit(cid, SCEN[op], req, e, rej)
        else:
            req = {"paymentMethods": methods_json(before),
                   "paymentRequest": {"alias": cmd["alias"], "token": cmd["token"] or "", "tokenBlank": blank(cmd["token"]), "orderNumber": cmd["orderId"]}, "domainEvent": {"kind": "NONE"}}
            ms = after["methods"] if rej is None else before["methods"]
            e = {"paymentMethods.%d.token" % len(ms): None}   # no row beyond the last
            for k, m in enumerate(ms):
                e["paymentMethods.%d.alias" % k] = m["alias"]; e["paymentMethods.%d.token" % k] = m["token"]
            if rej is None:
                assert ms[s["result"]]["token"] == cmd["token"], cid   # the returned method is the one with the token
                e.update(event_expect(s["events"], methods=ms))
            else: e["domainEvent.kind"] = "NONE"
            emit(cid, SCEN[op], req, e, rej)
open(".scratch/partial.txt", "w").write("\n".join(partial))
print("cases", n, "partial-mutation steps", len(partial))
