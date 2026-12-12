#!/usr/bin/env python3
"""Seeded case grid for the Hyperswitch slice -> cases/grid.jsonl (oracle input; run tools/run-oracle.sh).
Families: CUR currency exponent class (all currencies), BU/BZ to_currency_base_unit (+_with_zero_decimal_check), MS minor -> major string, MM major string -> minor,
PV percentage validity, SC apply_and_ceil_result, SD surcharge details (surcharge, tax on surcharge, net amount), AF attempt status facts, IF intent status facts, PM payment method transitions,
PO payout facts, AG action gates (status checks of the payment operations)."""
import json, os, random, subprocess, itertools
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root); os.makedirs("cases", exist_ok=True); os.makedirs("expected", exist_ok=True)
R = random.Random(20261206)
BIN = os.path.join(os.environ.get("CARGO_TARGET_DIR", os.path.join(root, ".scratch", "target")), "release", "hs-oracle")   # tools/build-oracle.sh
cur = json.loads(subprocess.run([BIN], input='{"id":0,"op":"currencies"}\n', capture_output=True, text=True).stdout)["list"]
json.dump(cur, open("cases/currencies.json", "w"))
ZERO = ["BIF", "CLP", "DJF", "GNF", "IRR", "JPY", "KMF", "KRW", "MGA", "PYG", "RWF", "UGX", "VND", "VUV", "XAF", "XOF", "XPF"]
THREE = ["BHD", "IQD", "JOD", "KWD", "LYD", "OMR", "TND"]
REP = ["USD", "EUR", "JPY", "KRW", "KWD", "BHD", "CLF", "INR", "GBP", "VND"]   # one or more per exponent class
ATT = "started authentication_failed router_declined authentication_pending authentication_successful authorized authorization_failed charged authorizing cod_initiated voided voided_post_charge void_initiated capture_initiated capture_failed void_failed auto_refunded partial_charged partially_authorized partial_charged_and_chargeable unresolved pending failure payment_method_awaited confirmation_awaited device_data_collection_pending integrity_failure expired capture_review".split()
INT = "succeeded failed cancelled cancelled_post_capture processing requires_customer_action requires_merchant_action requires_payment_method requires_confirmation requires_capture partially_captured partially_captured_and_capturable partially_authorized_and_requires_capture partially_captured_and_processing conflicted expired review".split()
PMS = "active inactive processing awaiting_data new redacted".split()
POS = "success failed cancelled initiated expired reversed pending ineligible requires_creation requires_confirmation requires_payout_method_data requires_fulfillment requires_review requires_vendor_account_creation not_permitted".split()
ACT = ["confirm", "confirm_customer", "cancel", "reject", "approve", "cancel_post_capture", "extend authorization", "increment authorization", "update_metadata", "update", "recurrence"]
cases = []
def add(fam, **kw): cases.append(dict(id="%s-%d" % (fam, len(cases)), **kw))
for c in cur: add("CUR", op="currency", currency=c)
# amounts: edges, ties, magnitudes
EDGE = [0, 1, 2, 5, 9, 10, 15, 25, 99, 100, 101, 105, 999, 1000, 1005, 1015, 1025, 1035, 1045, 1055, 12345, 99999, 4294967294, 4294967295, 4294967296, 2147483648, 9007199254740991, 9007199254740993, 70368744177664, 9223372036854775807]
NEG = [-1, -5, -99, -100, -1005, -12345, -4294967296, -9223372036854775807, -9223372036854775808]
def mags(n):
    out = []
    for _ in range(n):
        e = R.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18]); out.append(R.randrange(10 ** (e - 1), 10 ** e))
    return out
for c in cur:
    for a in EDGE[:19] + [R.randrange(0, 10 ** 9) for _ in range(6)]:
        add("BU", op="base_unit", currency=c, amount=a); add("BZ", op="base_unit_zdc", currency=c, amount=a)
    for a in [-1, -100, 4294967296]: add("BU", op="base_unit", currency=c, amount=a)
for c in cur:
    for a in EDGE + NEG[:5]: add("MS", op="major_string", currency=c, amount=a)
for c in REP:
    for a in mags(120) + [R.randrange(-10 ** 12, 10 ** 12) for _ in range(60)] + [R.randrange(0, 100000) for _ in range(60)]: add("MS", op="major_string", currency=c, amount=a)
    for a in NEG: add("MS", op="major_string", currency=c, amount=a)
# major -> minor: plain decimal strings
def dec():
    ip = R.choice([0, 0, 1, 5, 12, 99, 100, 1234, 123456789, 10 ** 12 + 7, 10 ** 16 + 3, 92233720368547758, 922337203685477580, 10 ** 20])
    fl = R.choice([0, 0, 1, 2, 2, 2, 3, 3, 4, 6, 10, 28 - len(str(ip)) if len(str(ip)) < 27 else 0])
    f = "".join(R.choice("0123456789") for _ in range(fl))
    s = str(ip) + ("." + f if fl else "")
    if R.random() < 0.15: s = "00" + s
    if R.random() < 0.15: s = "-" + s
    return s
FIXED_MAJOR = ["0", "0.00", "0.01", "0.005", "0.015", "12.34", "12.345", "12.349999", "-12.345", "-0.001", "-0.999", "1000", "1000.5", "92233720368547758.07", "92233720368547758.08", "-92233720368547758.08", "-92233720368547758.09",
               "92233720368547758", "92233720368547757.99", "9223372036854775807", "9223372036854775808", "922337203685477580.7", "922337203685477580.8", "9223372036854775.807", "9223372036854775.808", "-9223372036854775.808", "-9223372036854775.809"]
for c in REP:
    for s in FIXED_MAJOR: add("MM", op="minor_from_major", currency=c, major=s)
    for _ in range(300): add("MM", op="minor_from_major", currency=c, major=dec())
for c in cur[::7]:
    for s in FIXED_MAJOR[:14]: add("MM", op="minor_from_major", currency=c, major=s)
# percentage validity (plain decimals only: d+(.d*)?, optional leading -)
PCT_OK = ["0", "0.0", "0.00", "0.01", "0.05", "0.5", "1", "1.0", "1.5", "2", "2.2", "2.22", "2.5", "3.14", "5", "7.25", "10", "12", "12.0", "12.50", "18", "18.7", "19.99", "25", "33.33", "49.5", "50", "75.25", "99", "99.99", "100", "100.0", "100.00", "007", "07.5", "5.", "2.500000", "-0", "-0.0"]
PCT_BAD = ["100.01", "101", "-1", "-0.01", "0.001", "2.221", "2.2201", "12.345", "99.999", "100.1", "1000", "-5.5", "0.0001", "1.005", "33.333"]
for s in PCT_OK + PCT_BAD: add("PV", op="percentage", pct=s)
for _ in range(300):
    w = R.choice([0, 1, 2, 3, 5, 10, 33, 99, 100, 101, 250]); f = "".join(R.choice("0123456789") for _ in range(R.choice([0, 1, 2, 2, 3, 4])))
    add("PV", op="percentage", pct=str(w) + ("." + f if f else ""))
# surcharge on an amount: boundary i64::MAX/10000 = 922337203685477
B = 922337203685477
AMT = [0, 1, 2, 3, 5, 7, 9, 10, 11, 33, 99, 100, 101, 199, 250, 999, 1000, 1001, 1234, 5000, 9999, 10000, 12345, 99999, 100000, 123456, 1000000, 10 ** 7 + 1, 10 ** 9, 10 ** 12 + 1, 10 ** 14, B - 1, B, B + 1, B * 2, 9223372036854775807, -1, -100, -999, -12345, -10 ** 9]
AMT += list(range(1, 400, 7)) + [R.randrange(10, 10 ** 6) for _ in range(40)] + [R.randrange(10 ** 6, 10 ** 13) for _ in range(30)]
for s in PCT_OK[:30] + ["33.33", "99.99", "0.01"]:
    for a in AMT: add("SC", op="surcharge", pct=s, amount=a)
for s in PCT_BAD[:6]:
    for a in (100, 1000): add("SC", op="surcharge", pct=s, amount=a)
# surcharge details
PLAIN = [p for p in PCT_OK if p[0] != "-" and not p.endswith(".")]
def m(): return R.choice([0, 0, 1, 50, 100, 250, 999, 1000, 10000, R.randrange(0, 10 ** 6)])
for _ in range(2500):
    c = dict(op="surcharge_details", order=R.choice([100, 999, 1000, 4999, 10000, 123456, R.randrange(1, 10 ** 7), R.randrange(1, 10 ** 12)]))
    for k in ("shipping", "order_tax", "prev_surcharge", "prev_tax_on_surcharge", "installment_interest"):
        if R.random() < 0.5: c[k] = m()
    if R.random() < 0.2: c["offer"] = R.randrange(0, 500)
    if R.random() < 0.5: c["rate"] = R.choice(PLAIN)
    else: c["fixed"] = m()
    if R.random() < 0.5: c["tax_pct"] = R.choice(PLAIN)
    add("SD", **c)
for pct in ("2.5", "10"):   # exceed the i64::MAX/10000 bound
    for o in (B, B + 1, 2 * B): add("SD", op="surcharge_details", order=o, rate=pct, tax_pct="18")
add("SD", op="surcharge_details", order=1000, rate="12.345"); add("SD", op="surcharge_details", order=1000, fixed=100, tax_pct="100.5")
for s in ATT: add("AF", op="attempt_facts", status=s)
for s in INT: add("IF", op="intent_facts", status=s)
for a, b in itertools.product(PMS, PMS): add("PM", op="pm_transition", **{"from": a, "to": b})
for s in POS: add("PO", op="payout_facts", status=s)
for a in ACT:
    for s in INT:
        add("AG", op="action_gate", action=a, status=s)
        if a == "cancel": add("AG", op="action_gate", action=a, status=s, processing_void=True)
with open("cases/grid.jsonl", "w") as f:
    for c in cases: f.write(json.dumps(c) + "\n")
from collections import Counter
print(len(cases), "cases", dict(Counter(c["id"].split("-")[0] for c in cases)))
