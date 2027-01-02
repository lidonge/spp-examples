# Sylius cart promotions on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Sylius (Sylius/Sylius v2.3.3), PHP, MIT. 521 lines in scope (layout-neutral). |
| S++ lines | 223 effective lines: 83 declarations, 140 logic. S++ is 0.43 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. The original side is logic only, its data declarations are not counted, while the S++ total includes declarations. |
| Equivalence | 6,012 cases, 198,242 compared fields, 0 differences against the original PHP classes. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.43 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Sylius](https://github.com/Sylius/Sylius) is an open-source e-commerce framework written in PHP on Symfony (MIT licence). This directory holds its cart promotion engine rewritten in S++: which promotions apply to a cart, which rules make a promotion eligible, and what each promotion action takes off the order, the units and the shipping, including how an order discount is shared out over items and units. The S++ is checked against the original PHP classes of Sylius v2.3.3 on 6,012 carts with 0 differences.

| What | Where |
| --- | --- |
| S++ source (one file, 240 code lines) and its APP declaration | [`spp/sylius.spp`](spp/sylius.spp), [`spp/sylius.app`](spp/sylius.app) |
| Oracle driver: a PHP script that loads the original classes | [`oracle/oracle.php`](oracle/oracle.php) (`Dockerfile`, `composer.json`) |
| 12 hand cases; the 6,000 seeded carts are generated | [`cases/hand.jsonl`](cases/hand.jsonl), [`tools/gen-cases.py`](tools/gen-cases.py) |
| Comparison, mutation check and line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original PHP is not copied into this repository. `tools/fetch-upstream.sh` clones it at tag `v2.3.3`, commit `8d7541712ee4d379ede236b6917aa86391f05d12`, and checks the licence file. Sylius is licensed under the MIT licence, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## What the slice does

* **Processing.** `PromotionProcessor`: the promotions that qualify arrive in priority order; the first eligible exclusive promotion is applied alone, otherwise every eligible one is applied in order. A promotion counts as applied when one of its actions did something (`PromotionApplicator`).
* **Rules.** `PromotionRulesEligibilityChecker` and six rule checkers: cart quantity, item total (per channel), nth order (a guest has the first order), has taxon, customer group, contains product, with the comparison operators of `ComparisonOperatorMatcher` (`>=` by default).
* **Actions.** Order fixed and percentage discounts, unit fixed and percentage discounts (with price range, taxon and product filters) and the shipping percentage discount (capped by what is left of the shipping charge).
* **Sharing out a discount.** `MinimumPriceDistributor`, `ProportionalIntegerDistributor`, `IntegerDistributor` and `UnitsPromotionAdjustmentsApplicator`: an order discount is shared over the items by their totals, what the minimum price of an item refuses is shared again over the others, then each item's part is shared over its units. Items with catalog promotions are left out unless the promotion applies to discounted items.

Out of scope: Doctrine persistence, the Symfony container, promotion dates, usage limits, coupons and archival, the query that finds the pre-qualified promotions (the cases list them in priority order), the per-channel percentage action, the total-of-items-from-taxon and shipping-country rules, and taxation.

## Results

* **6,012 cases, 198,242 compared fields, 0 differences.** 6,000 seeded carts and 12 hand cases go through the original PHP classes and the generated S++ service; every unit total (order promotion and unit promotion adjustments), every shipping promotion adjustment, the items total, and for every promotion whether it applied and what it took off are compared. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** 26 one-expression mutants of the S++ (exclusive stop, remainder handling, rounding mode, ranking of units, minimum prices, catalog items, default operator, nth order, the filters, the shipping cap, the percentage bounds) were built one at a time; each one changes results on 4 to 2,751 carts. Four more are equivalent, i.e. no input can show a difference (a unit fixed discount not capped by the unit total, a percentage of 0 accepted, unit totals not clamped at 0, an order action without configuration; the minimum price keeps a unit total from going below 0, a zero percentage gives a zero discount, and the adapter sends no amount for a missing configuration). See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: 521 lines of PHP become 223 lines of S++ (0.43 times), counted by one layout-neutral rule on both sides** ([`tools/loc.py`](tools/loc.py), [`evidence/loc.txt`](evidence/loc.txt)): code lines only, no blanks, comments, imports or file prologue, a wrapped statement counts once. The PHP side is the 24 classes of the slice as whole files (constructors and class headers included, listed as logic), the S++ side is its 83 declaration lines plus 140 logic lines (the role declarations and the three enums; each enum counts as one line however its members are laid out).
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

The grid covers carts of one to five items with up to seven units each, prices from 1 to 60,000 minor units, 30% of the items with a minimum price, 20% with catalog promotions applied, zero to two shipments, no customer, a guest or a registered customer with a group and previous orders, one to four promotions (a quarter exclusive, most applying to discounted items), zero to two rules and one or two actions each, with missing channel keys, invalid percentages (0, 1.5, -0.1), a non-integer nth, empty taxon lists and filters.

## What the S++ looks like

The comparison operator of a rule is data: the signs of the difference it accepts, so one line compares for all six operators, and eligibility is that no rule of the promotion fails:

```spp
Enum CompareOp(boolean less, boolean equal, boolean greater) {
    GTE(false, true, true),
    EQ(false, true, false),
    ...
}
...
int side = (value - rule.amount).sign;
boolean cmp = side < 0 ? op.less : side == 0 ? op.equal : op.greater;
...
promo.eligible = !rules[promoNo == promo.ordinal && !holds].exists;
```

The ranking that the original gets from a stable `usort` of the units by their adjustments is the number of units of the same item that rank before this one:

```spp
u.rank = units[itemNo == u.itemNo && (adj > u.adj || (adj == u.adj && seq < u.seq))].length;
```

## Behaviour kept on purpose

* A discount smaller than the number of items can be fully dropped by `ProportionalIntegerDistributor`: when nothing was distributed the remainder is dropped (hand case h3).
* The remainder goes to the first items in order, including items whose weight is 0, and the minimum price redistribution compares against the item total before the discount.
* Unit percentage discounts have no range check on the percentage, and unit totals are clamped at 0.
* The original rounds `total * percentage` as a PHP float; the S++ uses the exact decimal product rounded half up. The two gave the same integers on all 6,000 carts; the S++ does not claim that for every float that lies just below an exact half.

## Representation (the adapter, not business logic)

`tools/sylius_cases.py` turns a cart into rows: items, one unit row per unit in creation order, shipments, promotions in priority order, rules and actions; lists of codes become taxon, rule code and filter code rows. A configuration array becomes flags: `hasConfig` says that the key the original reads exists (channel code, integer nth, taxons, percentage) and `hasOp` that a comparison operator was given (otherwise the operator carries a placeholder the S++ never reads). Percentages are sent as the decimal text of the configuration. Money is integer minor units, as in Sylius, `decimal(20,0)` in the S++; the rounding mode of each value is part of its type (half down for the share of the proportional distributor, half up for percentage products).

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded cart grid (6,000 carts, seed 20261207).
2. `oracle/oracle.php` loads the original Sylius classes unchanged (composer autoload of `src/Sylius/Component/` of the pinned tag) in PHP 8.3 and wires them as the CoreBundle configuration does (the minimum price distributor is passed to the order discount actions). The real models are used (`Order`, `OrderItem`, `OrderItemUnit`, `Adjustment`, `Shipment`, `Product`, `ProductVariant`, `ChannelPricing`, `Customer`, `Promotion`, the real service registry). Only persistence is stubbed: the provider of pre-qualified promotions returns the case's promotions, the order count of the customer comes from the case, and the lowest price display check (display only) is a stub.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it with the generic runner.
4. `tools/difftest.py` runs every request through the generated scenario and compares each field.

## Run it

Last checked with the S++ Community CLI built from spp-basic main 77793081.

Requirements: Git, Python 3.9 or newer, Docker (for the PHP oracle), JDK 25, the S++ Community CLI jar, and a Maven repository with H2 2.2.224, MyBatis 3.5.15, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17 and jackson-databind-nullable 0.2.6.

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/maven/repository        # default ~/.m2/repository

tools/setup-oracle.sh                          # once: PHP 8.3 image and composer packages
tools/build-spp.sh
tools/difftest-all.sh                          # original PHP against S++: evidence/difftest.txt
tools/mutate.py | tee evidence/mutants.txt     # mutation check
python3 tools/loc.py .upstream/sylius < tools/loc-slice.txt
python3 tools/loc.py --spp spp/sylius.spp
```
