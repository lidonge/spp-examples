# Medusa cart totals and promotions on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Medusa, TypeScript, MIT. 675 lines in scope (layout-neutral). |
| S++ lines | 324 effective lines: 136 declarations, 188 logic. S++ is 0.48 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 10,500 cases, 472,066 compared values, 0 differences against the original TypeScript. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.48 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Medusa](https://github.com/medusajs/medusa) is a widely used open-source commerce engine written in TypeScript (MIT). This directory holds the part of it that decides what a cart costs, rewritten in S++: line item, shipping and cart totals with tax, discounts, credit lines and return quantities, and the computation of promotion actions (percentage or fixed, each, across or once, tax inclusive, campaign budgets). The S++ version is checked against the original TypeScript on 10,500 cases with 0 differences.

| What | Where |
| --- | --- |
| S++ source (one file, 188 logic lines and 136 declaration lines) | [`spp/medusa.spp`](spp/medusa.spp), APP declaration [`spp/medusa.app`](spp/medusa.app) |
| Case grid and the original code's results (gzip) | [`cases/grid.resolved.jsonl.gz`](cases/), [`expected/grid.jsonl.gz`](expected/) |
| Oracle: the original files bundled unchanged, driven by a script | [`oracle/`](oracle/) |
| 105 of the cases as native S++ functional tests | [`tests/spptest/`](tests/spptest/) |
| Comparison, mutation check, native tests, line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original TypeScript is not copied into this repository. `tools/fetch-upstream.sh` downloads the two directories the oracle needs at the pinned commit `f3d5606e1913720219ac1c0d8cbf151763ffe78b` (develop, 2026-12-06). Medusa is licensed under the MIT License, and so is this translation; see [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE). The upstream `ENTERPRISE-LICENSE.md` names three directories (`packages/modules/rbac`, `packages/modules/providers/auth-oidc`, `packages/modules/audit`) as proprietary Enterprise Materials. None of them is read, bundled, translated or downloaded here; the slice lives in `packages/core/utils` and `packages/modules/promotion`, which are MIT.

## What the slice does

* **Totals.** `decorateCartTotals` with `getLineItemTotals`, `getShippingMethodTotals`, `calculateAdjustmentTotal`, `calculateTaxTotal` and `calculateCreditLinesTotal`: tax inclusive and exclusive prices, per-line tax rates, adjustments (some tax inclusive, some without an amount), quantities that were received or dismissed on a return, refundable totals, fulfilled / shipped / returned / written-off totals, credit lines, the currency epsilon and the pending difference of the cart summary.
* **Promotions.** `getComputedActionsForItems` and `getComputedActionsForShippingMethods` with `calculateAdjustmentAmountFromPromotion`, `computeActionForBudgetExceeded` and the price sort of the `once` allocation: percentage and fixed values, `each`, `across` and `once`, `max_quantity`, tax inclusive promotions, and the four campaign budget types.

Out of scope: price selection (done in SQL by the pricing module), buy-get promotions, promotion rule and target rule evaluation (no rules are given), persistence, HTTP and workflows, and `MathBN` / `BigNumber` themselves (S++ has exact decimals).

## Results

* **10,500 cases, 472,066 compared values, 0 differences.** Each case runs the original TypeScript and the generated S++ service on the same input and compares every total, every tax line and adjustment amount, every action (kind, target, amount) and the in/out values (`applied`, `allotted`). No departures from the original and no classified differences. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** 30 mutants of the S++ (a tax mode ignored, a rounding scale changed, an epsilon boundary moved, a budget term dropped, `once` ties taken from the wrong end, ...) are listed in [`evidence/mutants.txt`](evidence/mutants.txt): 29 are caught by differences, one is equivalent (a shipping method without subtotal is skipped without using the `once` quota, so its sort position cannot matter). Two of the caught ones make the generated code fail instead of returning a wrong number (a division by zero, an empty selection); the difftest counts that as caught.
* **105 native S++ tests pass** ([`evidence/spptest.txt`](evidence/spptest.txt)): every 100th case of each scenario, written as `.spptest` (request and every value the original returned). Changing one expected value makes the run fail with the S++ line.
* **Size: 675 lines of TypeScript become 324 lines of S++ (0.48 times), counted by one layout-neutral rule on both sides.** Logic: 593 TypeScript lines against 188 S++ lines (0.32). Declarations: 82 against 136 (1.66): S++ declares every input and every output field in one place, while the TypeScript types in the slice files cover only part of them (the promotion input types live in `@medusajs/types` and are not counted, which favours the TypeScript). The TypeScript logic is long mostly because each operation is a `MathBN.add(...)` call chain; in S++ it is `+`, and a sum over a field of a list is `item.taxLines.rate.sum`. Counting rule (since 2026-12-10, identical on both sides and in every language): blank lines, comment lines, imports and lines that hold only delimiters are not counted, and a statement wrapped over several lines counts once. Not counted on the TypeScript side: `validateContext`, the untranslated helpers, `math.ts` and the `BigNumber` class, and the 128-entry currency table (S++ lists only the 46 currencies that are not two-decimal; counting the table would make the TypeScript larger). See [`evidence/loc.txt`](evidence/loc.txt) and [`tools/loc-slice.txt`](tools/loc-slice.txt). Tokei sizes of the upstream, for context ([`evidence/tokei.txt`](evidence/tokei.txt)): 1,033,987 code lines of TypeScript, TSX and JavaScript in the repository without the Enterprise directories, 2,837 in the whole `totals` directory, 4,585 in the promotion module.
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

The grid has 6,000 carts (0 to 4 items, 0 to 2 shipping methods, credit lines, summaries, 128 currency codes plus lower case and unknown ones, tri-state tax inclusion, up to three tax lines with rates up to four decimals, adjustments that are negative, tax inclusive or without an amount, detail quantities, quantities of 0, fractions, 2^21 and 2^22 so that ties occur at the 20th decimal), 3,000 item promotions and 1,500 shipping promotions (every allocation and type, all four budget types, values already applied, amounts the size of the epsilon).

## What the S++ looks like

The `once` allocation applies a promotion to the cheapest items first. S++ has no sort, and none is needed: each round takes the first item that is not done and has the lowest price, so equal prices keep their input order, like the stable sort of the original.

```spp
for (PromoItem round : promotion.items) {
    PromoItem item = once ? promotion.items[!done && price == promotion.items[!done].price.min].first : promotion.items[!done].first;
    if (item == null || across && pool <= 0 || once && quota <= 0) {
        break;
    }
    item.done = true;
    ...
}
```

Prices, quantities and rates are `decimal(100,60,HALF_UP)`, so `+ - *` are exact like BigNumber.js; each division that BigNumber.js rounds to its 20 places is `roundHalfUp(a / b, DIVISION_PLACES)`.

## Behaviour kept on purpose

* A quotient is rounded half up to 20 places, as BigNumber.js does, including the quotients inside the tax-inclusive subtotal, the discount per unit and the `across` shares.
* The per-line tax rate (`rate / 100`, rounded) and the sum of the rates (`sum / 100`, rounded) are two different values in the original; both are kept.
* `is_discountable` is only a veto when it is explicitly false; a shipping method without subtotal is skipped; a budget `limit` of 0 means no limit; an inclusive item's refundable tax is zero only when the item itself says inclusive, not when the cart does.

## Representation (the adapter, not business logic)

`tools/medusa_cases.py` turns the grid into service requests. The currency is upper-cased (the original calls `toUpperCase`; S++ maps the code to the `Currency` enum, other codes become `OTHER`). The tri-state `is_tax_inclusive` is the enum `TaxMode`; the six optional detail quantities are one `Detail` row each when given; an optional number that is undefined is left out of the request (the three whose absence differs from 0 are declared nullable, `decimal(100,60,HALF_UP)?`, so `!= null` tells them apart); `is_discountable` is sent as `undiscountable`; the `Map` arguments of the original (`appliedPromotionsMap`, `budgetAllottedAmounts`) are the `applied` and `allotted` fields, in and out; an action refers to its item or shipping method by id.

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded case grid (seed 20261207; regenerated byte-identical).
2. `oracle/oracle.mjs` runs the original `decorateCartTotals`, `getComputedActionsForItems` and `getComputedActionsForShippingMethods`, bundled unchanged by esbuild from the pinned commit. Only the module wiring is replaced (`oracle/build.mjs`: the framework utils re-export the original enums and `MathBN`, the persistence models and the rule validation are stubs). It writes the expected values as exact decimal strings and resolves the cart summary so that `pending_difference` lands near the currency epsilon. Regenerating gives byte-identical files.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it; `tools/medusa_cases.py` writes the requests.
4. `tools/difftest.py` runs every request through the generated scenario with `tools/runner/SppRunner.java` and compares each value.

The S++ was written by hand from the TypeScript (an earlier draft of this slice, built with a local code model and flat row lists, was replaced by this version that uses nested lists and the list operators). It compiles with the Community CLI without errors; the only lint warning is `SPP_LONG_CALCULATE` for `cartTotals` (see the SDK notes below).

## SDK notes found while writing it

Minimal reproductions; none was worked around in a way that changes the result.

1. A numeric field always has a value (an unset one reads 0), so a request that leaves out an amount, a limit or a subtotal needs no `!= null` test: the source has none, and the adapter fills unset numbers with 0 before the call (`tools/runner/SppRunner.java`).
2. A projection or filter cannot cross two list levels: `cart.items.details[kind == DetailKind.FULFILLED].total.sum` fails with "Array selection requires a one-dimensional array" and `cart.items.adjustments.subtotal.sum` with "Undefined participant attribute". With it, the six cart-level detail totals would be six one-line assignments instead of six initialisations and six `+=` lines.
3. A calculate cannot be called once per element of a loop: `for (Item item : cart.items) { lineTotals; }` fails with "Calculation participant binding missing or ambiguous: Item". The cart totals therefore stay one calculate of 107 statements (`SPP_LONG_CALCULATE`, limit 40) with no way to split it.
4. A nested list that is missing from a request arrives as null and fails at run time in `for` and in filters; the adapter sends empty lists.

## Run it

Requirements: Git, curl, Python 3.9 or newer, JDK 25, the S++ Community CLI jar, a Maven repository with H2 2.2.224, MyBatis 3.5.15, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17 and jackson-databind-nullable 0.2.6; for the oracle, Node.js 20 or newer with npm; for the native tests, Maven 3.9 and a repository that holds the installed S++ SDK.

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/maven/repository        # default ~/.m2/repository

# S++ against the stored results of the original
tools/build-spp.sh && python3 tools/medusa_cases.py grid
python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl

# Native S++ tests (105)
tools/run-spptest.sh

# Optional: rebuild the original's results (downloads Medusa from GitHub, npm installs bignumber.js and esbuild)
python3 tools/gen-cases.py && tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl cases/grid.resolved.jsonl

# Optional: mutation check, native test export and line counts
tools/mutants.py
python3 tools/export_spptest.py 100
python3 tools/loc.py .upstream/medusa < tools/loc-slice.txt
python3 tools/loc.py --spp spp/medusa.spp
```

`MEDUSA_URL` selects another download location for the source. Verified from a clean copy on a second machine (Intel Xeon E3-1275 v3) as well as on the build server.
