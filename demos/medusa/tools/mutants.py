#!/usr/bin/env python3
"""Mutation check (output: evidence/mutants.txt): every mutant of spp/medusa.spp must be caught by the difftest (non-zero differing cases).
usage: tools/mutants.py [NAME ...]   (needs the environment of tools/build-spp.sh and .scratch/cases.jsonl / .scratch/expected.jsonl)"""
import os, re, shutil, subprocess, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
RHU = "roundHalfUp"
M = [
 ("inclusive-item-not-divided", "decimal(100,60,HALF_UP) full = incl ? roundHalfUp(gross / (1 + rate), DIVISION_PLACES) : gross;", "decimal(100,60,HALF_UP) full = gross;"),
 ("default-tax-mode-ignores-cart", "item.taxMode == TaxMode.DEFAULT ? taxed :", "item.taxMode == TaxMode.DEFAULT ? false :"),
 ("automatic-taxes-ignored", "boolean taxed = cart.includeTaxes || cart.automaticTaxes;", "boolean taxed = cart.includeTaxes;"),
 ("returned-includes-requested", "kind in {DetailKind.RETURN_RECEIVED, DetailKind.RETURN_DISMISSED}].quantity.sum;", "kind in {DetailKind.RETURN_REQUESTED, DetailKind.RETURN_RECEIVED, DetailKind.RETURN_DISMISSED}].quantity.sum;"),
 ("discount-per-unit-12-places", "decimal(100,20,HALF_UP) discountPerUnit", "decimal(100,12,HALF_UP) discountPerUnit"),
 ("item-tax-on-undiscounted", "taxLine.total = (currentSubtotal - currentDiscount) * taxLine.fraction;", "taxLine.total = currentSubtotal * taxLine.fraction;"),
 ("original-tax-on-discounted", "taxLine.subtotal = currentSubtotal * taxLine.fraction;", "taxLine.subtotal = (currentSubtotal - currentDiscount) * taxLine.fraction;"),
 ("refundable-inclusive-taxed", "(item.taxMode == TaxMode.INCLUSIVE ? 0 : refundableSubtotal * item.taxLines.fraction.sum)", "(refundableSubtotal * item.taxLines.fraction.sum)"),
 ("refundable-discount-subtotal-only", "(item.taxMode == TaxMode.INCLUSIVE ? item.adjustments.total.sum : discount)", "discount"),
 ("per-unit-zero-quantity", "/ (item.quantity == 0 ? 1 : item.quantity);", "/ item.quantity;"),
 ("adjustment-inclusive-ignored", "adj.subtotal = adj.inclusive ? roundHalfUp(adj.amount / (1 + rate), DIVISION_PLACES) : adj.amount;", "adj.subtotal = adj.amount;"),
 ("credit-epsilon-strict", "credit.abs <= epsilon", "credit.abs < epsilon"),
 ("kwd-two-decimals", "Currency.JOD, Currency.KWD,", "Currency.JOD,"),
 ("shipping-original-subtotal", "line.originalSubtotal = line.originalTotal - originalTaxSum;", "line.originalSubtotal = line.originalTotal;"),
 ("shipping-discount-tax-zero", "line.discountTaxTotal = line.discountTotal - discount;", "line.discountTaxTotal = 0;"),
 ("original-item-subtotal", "cart.originalItemSubtotal = cart.itemSubtotal;", "cart.originalItemSubtotal = cart.items.originalSubtotal.sum;"),
 ("pending-epsilon-inclusive", "pending.abs > epsilon", "pending.abs >= epsilon"),
 ("budget-zero-limit-counts", "promotion.limit != null && promotion.limit != 0 &&", "promotion.limit != null &&"),
 ("budget-ignores-allotted", "used + promotion.allotted + promotion.amount", "used + promotion.amount"),
 ("budget-spend-by-attribute-used", "promotion.budgetType == BudgetType.SPEND_BY_ATTRIBUTE ? 0 : promotion.used", "promotion.used"),
 ("once-ties-last-first", "price == promotion.items[!done].price.min].first", "price == promotion.items[!done].price.min].last"),
 ("across-empty-pool-not-skipped", "across && pool <= 0 || once && quota <= 0", "across && pool < 0 || once && quota <= 0"),
 ("applied-ratio-inverted", "roundHalfUp(item.subtotal / item.originalTotal, DIVISION_PLACES) : promotion.amount", "roundHalfUp(item.originalTotal / item.subtotal, DIVISION_PLACES) : promotion.amount"),
 ("fixed-across-cap", "if (value > applicable) {", "if (value > applicable + 1) {"),
 ("once-quota-one-per-item", "quota -= once ? cap : 0;", "quota -= once ? 1 : 0;"),
 ("undiscountable-ignored", "item.done = item.undiscountable || item.subtotal <= 0;", "item.done = item.subtotal <= 0;"),
 ("shipping-once-quota", "quota -= once ? 1 : 0;", "quota -= 0;"),
 ("shipping-across-not-shared", "value = roundHalfUp(room / pool, DIVISION_PLACES) * promotion.value;", "value = promotion.value;"),
 ("usage-budget-counts-amount", "totalUsed = spend ? used + promotion.allotted + promotion.amount : used + 1;", "totalUsed = used + promotion.allotted + promotion.amount;"),
]
only = set(sys.argv[1:])
caught = ran = 0
for name, old, new in M:
    if only and name not in only: continue
    text = open("spp/medusa.spp").read()
    d = ".scratch/mut-" + name
    if old not in text: print("%s: pattern not found" % name, flush=True); continue
    os.makedirs(d, exist_ok=True); open(d + "/medusa.spp", "w").write(text.replace(old, new, 1))
    shutil.copy("spp/medusa.app", d)
    b = subprocess.run(["tools/build-spp.sh"], env=dict(os.environ, SRC=d, GEN=".scratch/gen-mut-" + name), capture_output=True, text=True)
    if b.returncode: print("%s: build failed" % name, flush=True); continue
    r = subprocess.run(["tools/difftest.py", "--cases", ".scratch/cases.jsonl", "--expected", ".scratch/expected.jsonl", "--classpath", ".scratch/gen-mut-%s/classpath" % name, "--show", "0"], capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or ["?"])[-1]
    n = int((re.search(r"differing cases (\d+)", last) or [0, -1])[1]) if "differing cases" in last else -1
    ran += 1; caught += n != 0
    print("%s: %s" % (name, last if n >= 0 else "run failed " + r.stderr[-200:]), flush=True)
    shutil.rmtree(d); shutil.rmtree(".scratch/gen-mut-" + name, ignore_errors=True); os.remove(".scratch/gen-mut-%s.generate.log" % name)
print("mutants %d, caught %d" % (ran, caught))
