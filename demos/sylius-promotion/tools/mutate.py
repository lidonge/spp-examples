#!/usr/bin/env python3
"""Mutation check (output: evidence/mutants.txt). Each mutant changes one expression of spp/sylius.spp; it is built and compared with the original's
results on the 6,000 carts (run tools/difftest-all.sh first: it leaves .scratch/cases.jsonl and .scratch/expected.jsonl). A mutant is caught when at
least one cart differs. Usage: tools/mutate.py [NAME...]"""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
M = [
 ("exclusive-no-stop", "done = pass == 0;", "done = false;"),
 ("nonexclusive-skipped", "p.exclusive == (pass == 0)", "p.exclusive"),
 ("remainder-quirk-dropped", "remainder == amount ? 0 : remainder.abs", "remainder.abs"),
 ("remainder-one-short", "it.inSet && count > 0", "it.inSet && count > 1"),
 ("share-half-up", "decimal(20,0,HALF_DOWN) share;", "decimal(20,0,HALF_UP) share;"),
 ("rank-ascending", "adj > u.adj ||", "adj < u.adj ||"),
 ("rank-tie-last", "seq < u.seq", "seq > u.seq"),
 ("extra-unit-boundary", "u.rank < high :", "u.rank <= high :"),
 ("min-price-ignored", "it.inSet && it.minWork >= it.total + it.share", "it.inSet && it.minWork > it.total + it.share + 100000000"),
 ("redistribution-single-pass", "if (refused == 0 || distributable == 0)", "if (true)"),
 ("catalog-not-excluded", "it.base = !promo.discounted && it.catalog ? 0 : it.total;", "it.base = it.total;"),
 ("discounted-base-ignored", "promo.discounted ? cart.itemsTotal : cart.nonDiscountedTotal", "cart.itemsTotal"),
 ("unit-catalog-not-excluded", "(promo.discounted || !it.catalog)", "true"),
 ("default-op-gt", "rule.op : CompareOp.GTE;", "rule.op : CompareOp.GT;"),
 ("cart-quantity-as-total", "CART_QUANTITY ? cart.totalQuantity", "CART_QUANTITY ? cart.itemsTotal"),
 ("item-total-without-config", "rule.holds = rule.hasConfig && cmp;", "rule.holds = cmp;"),
 ("guest-nth-any", ": rule.amount == 1;", ": true;"),
 ("nth-off-by-one", "cart.previousOrders == rule.amount - 1", "cart.previousOrders == rule.amount"),
 ("has-taxon-inverted", "ruleCodes[ruleNo == rule.ordinal && code == t.code]", "ruleCodes[ruleNo == rule.ordinal && code != t.code]"),
 ("customer-group-inverted", "cart.groupCode == rule.code", "cart.groupCode != rule.code"),
 ("contains-product-inverted", "items[product == rule.code]", "items[product != rule.code]"),
 ("ship-no-cap", "min(s.shipping + s.adj, full)", "full"),
 ("equiv-unit-fixed-no-cap", "min(u.total, action.amount)", "action.amount"),
 ("percentage-upper-open", "action.percentage > 1 ? 0", "action.percentage >= 1 ? 0"),
 ("equiv-percentage-zero-valid", "action.percentage < 0 ||", "action.percentage <= 0 ||"),
 ("price-min-exclusive", "it.unitPrice >= action.priceMin", "it.unitPrice > action.priceMin"),
 ("price-max-exclusive", "it.unitPrice > action.priceMax", "it.unitPrice >= action.priceMax"),
 ("product-filter-any", "productFilters[actionNo == action.ordinal && code == it.product]", "productFilters[actionNo == action.ordinal]"),
 ("equiv-unit-total-not-clamped", "max(u.unitPrice + u.ord + u.unitAdj, 0)", "u.unitPrice + u.ord + u.unitAdj"),
 ("equiv-order-action-without-config", "cart.itemCount != 0 && action.hasConfig && amount != 0", "cart.itemCount != 0 && amount != 0"),
]
names = sys.argv[1:]
src = open("spp/sylius.spp").read()
def run(m):
    name, old, new = m
    if src.count(old) != 1: return f"{name}: pattern occurs {src.count(old)} times"
    d = f".scratch/mut-{name}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    shutil.copy("spp/sylius.app", d); open(f"{d}/sylius.spp", "w").write(src.replace(old, new))
    env = dict(os.environ, SRC=d, GEN=f".scratch/gen-mut-{name}")
    b = subprocess.run(["tools/build-spp.sh"], env=env, capture_output=True, text=True)
    if b.returncode: return f"{name}: build failed"
    r = subprocess.run(["tools/difftest.py", "--cases", ".scratch/cases.jsonl", "--expected", ".scratch/expected.jsonl",
                        "--classpath", f".scratch/gen-mut-{name}/classpath", "--show", "0"], capture_output=True, text=True)
    shutil.rmtree(d, ignore_errors=True); shutil.rmtree(f".scratch/gen-mut-{name}", ignore_errors=True)
    out = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "no output"
    if name.startswith("equiv-"): return f"{name}: {out}" + ("   (equivalent mutant, see README)" if not r.returncode else "   UNEXPECTEDLY DIFFERS")
    return f"{name}: {out}" + ("" if r.returncode else "   NOT CAUGHT")
with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(run, [m for m in M if not names or m[0] in names]))
print("\n".join(results))
real = [r for r in results if not r.startswith("equiv-")]
caught = sum(1 for r in real if "NOT CAUGHT" not in r and "failed" not in r and "occurs" not in r)
print(f"{caught} of {len(real)} mutants caught; {len(results) - len(real)} equivalent mutants (no difference possible) reported separately")
