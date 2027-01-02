# Solidus promotion calculators and tax on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Solidus, Ruby, BSD-3-Clause. 196 lines in scope (layout-neutral). |
| S++ lines | 140 effective lines: 74 declarations, 66 logic. S++ is 0.71 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 9,000 cases, 9,000 compared fields, 0 differences against the original Ruby. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.71 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Solidus](https://github.com/solidusio/solidus) is a widely used open-source e-commerce framework written in Ruby on Rails (BSD-3-Clause). This directory holds a slice of its pricing logic rewritten in S++: the promotion calculators, the default tax calculator and two promotion eligibility rules. The S++ version is checked against the original Ruby on 9,000 cases with 0 differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 140 code lines) | [`spp/solidus.spp`](spp/solidus.spp), APP declaration [`spp/solidus.app`](spp/solidus.app) |
| The same source in parts: declarations, 12 calculates, 11 scenarios | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
| Case grid and the original code's results | [`cases/grid.jsonl`](cases/grid.jsonl), [`expected/grid.jsonl`](expected/grid.jsonl) |
| Oracle driver: a Ruby script that loads the original files | [`oracle/oracle.rb`](oracle/oracle.rb) |
| Comparison, mutation check and line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Ruby is not copied into this repository. `tools/fetch-upstream.sh` downloads it at the pinned commit `92907db2d0b5d717968f73e06e83c8c9f1e44de8` (main, 2026-12-06). Solidus is licensed under the BSD 3-Clause license, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## What the slice does

* **Promotion calculators.** `FlatPercentItemTotal` (percentage of the order total, capped at the total), `FlatRate`, `FlexiRate` (first item, additional items, maximum), `PercentOnLineItem`, `TieredFlatRate` and `TieredPercent` (the amount of the highest tier reached), and `DistributedAmount`, which splits a flat discount over the actionable line items the way the money gem's `Money#allocate` does.
* **Tax.** `DefaultTax` for a line item, a shipment, a shipping rate and a whole order: the rates of a zone that are active and match the item's tax category, included versus additional tax, rounded half up to two places.
* **Eligibility rules.** `ItemTotal` (greater than, or at least, the preferred amount, with an exact currency match) and `MinimumQuantity` (quantity of the actionable line items).

Out of scope: ActiveRecord persistence, Rails, database lookups of promotion rules, matching an address to a tax zone (the rates are given as input), user interface and messages, validations, and the newer `SolidusPromotions` engine, which has the same families of calculators under other class names.

## Results

* **9,000 cases, 9,000 compared fields, 0 differences.** Each case calls the original Ruby class and the generated S++ service with the same input and compares the amount or the verdict. There are no departures from the original and no classified differences. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** Seventeen one-line mutants (rounding mode, tier choice, allocation order and stop, currency exponent, category matching, eligibility operators) were put into the S++ one at a time; each one changes results. See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: 196 lines of Ruby become 140 lines of S++ (0.71 times), counted by one layout-neutral rule on both sides.** Logic: 141 Ruby lines (109 in Solidus, 32 in the money gem methods the S++ spells out: `Money#allocate`, `Money::Allocation.generate`, `Money::Currency.find` and `#exponent`) against 66 S++ lines (0.47). Declarations: 55 Ruby lines (class headers, preferences, the schema columns and associations the slice uses) against 74 S++ lines (1.35). The declarations are still larger: the S++ types every input that Ruby reads by duck typing, and names the five currency codes that are not two-decimal where Ruby uses the gem's ISO table. Without the money gem the Ruby is 164 lines and the S++ is 0.85 of it. Counting rule (since 2026-12-10, layout-neutral, identical on both sides and in every language): blank lines, comment lines, imports and lines that hold only delimiters (`{`, `}`, `)`, `];`, `});`, Ruby `end`) are not counted, and a statement or declaration wrapped over several lines counts as one line, so line breaks and brace placement do not change the numbers. The rule is written at the top of [`tools/loc.py`](tools/loc.py). See [`evidence/loc.txt`](evidence/loc.txt); the language features that would shorten it further (a currency minor-unit property, sum and max-by over a filter, reverse iteration) are proposals, not part of S++ today.
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

The grid covers ten currencies with 0 to 4 decimals, ties at the rounding digit, tier tables, included, additional and inactive tax rates that share categories, and allocation inputs with zero, negative and non-actionable parts. 1,038 cases use lower-case currency codes, because Ruby compares them with `casecmp`; S++ writes this as `~=`. With `==` instead of `~=` 701 cases differ.

## What the S++ looks like

The money gem's allocation hands out the remainder from the last part to the first: each part takes `remaining * part / sum of the parts up to it`, truncated. The S++ walks the line items by position from the last one back to the line item asked for (the one marked `isTarget`):

```spp
        for (int at = distItems.length - 1; at >= 0; at -= 1) {
            DistItem item = distItems[at];
            if (item.actionable) {
                decimal(30,6,HALF_UP) part = allZero ? 1 : item.amount;
                share = partsSum > 0 ? remaining * part / partsSum : 0;
                remaining -= share;
                partsSum -= part;
            }
            if (item.isTarget) {
                break;
            }
        }
```

`share` is a `BigDecimal(38,0,DOWN)`, so the assignment truncates like the gem. Decimal types state precision, scale and rounding, so the half-up rounding of tax and the half-even rounding of the allocation total are visible in the source (`roundHalfUp`, `roundHalfEven`).

## Behaviour kept on purpose

* `DefaultTax` sums every active zone rate of the item's category, included or not, exactly like the original.
* The allocation is made in the default currency (`Money.default_currency`), not the currency of the line items, and its total is rounded half even to the minor unit; when all parts are zero it allocates evenly.
* Currency codes are compared without regard to case where Ruby does; `ItemTotal` compares exactly.

## Representation (the adapter, not business logic)

`tools/solidus_cases.py` turns the grid into service requests and expected values. Lists become rows; the line item asked for is the row marked `isTarget` (no row is marked for `compute_line_item(nil)`); a tax rate carries the ids of its tax categories, and the zone rates are sent as `TaxRate` rows like the calculator's own rate. Only the amount or the verdict is compared. `Money::Currency#exponent` is written in S++ for the codes that are not two-decimal (JPY and VND 0, KWD and BHD 3, CLF 4); other codes give 2, which covers the ten currencies of the grid.

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded case grid.
2. `oracle/oracle.rb` loads the original Solidus files unchanged in plain Ruby (no Rails, no database) and calls them as Solidus does: preferences through the real `Spree::Preferences::Preferable`, the real `Calculator#compute` dispatch for `DefaultTax`, and the `before_validation` blocks run by a stub. Persistence-only classes are stubbed (the base class, the order, line item, shipment, tax rate and promotion objects are value objects fed from the grid). `tools/run-oracle.sh` writes `expected/grid.jsonl`; regenerating it gives a byte-identical file.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/solidus_cases.py` writes the requests.
4. `tools/difftest.py` runs every request through the generated scenarios with `tools/runner/SppRunner.java` and compares each field.

The first drafts of the calculates came from a local code model trained on S++, working from one rule card per Ruby method. Drafts had to compile and pass a sample of the grid before they were kept; the rest were corrected or rewritten by the lead model. The S++ was later rewritten for concision (400 to 252 lines: no scratch contracts, one allocation pass, rounding to a variable scale), then once more (179 to 140 lines in the layout-neutral count: sums and tier choices as filters and `.sum`/`.max`, the tax and currency rules as conditional expressions, the allocation walking positions with `break`) and checked again on the full grid and the mutants.

## Run it

Last checked with the S++ Community CLI built from spp-basic main 5e34bb28 (current syntax: `decimal(p,s,mode)`, filters `[a == b]`, `+= 1`, `x.roundHalfUp(n)`, `Scenario name = calculate;`). The recorded test counts below are unchanged by that migration.

Requirements: Git, curl, Python 3.9 or newer, JDK 25, the S++ Community CLI jar, a Maven repository with H2 2.2.224, MyBatis 3.5.15, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17 and jackson-databind-nullable 0.2.6; for the oracle, Ruby 3.3 or newer with the gems `money` 6.19.0, `monetize` 1.13.0, `activesupport` and `bigdecimal` (`tools/install-gems.sh`).

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/maven/repository        # default ~/.m2/repository

# S++ against the stored results of the original
tools/assemble.sh && tools/build-spp.sh && python3 tools/solidus_cases.py grid
python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl

# Optional: rebuild the original's results (downloads Solidus from GitHub)
export RUBY=ruby                                # the Ruby that has the gems
python3 tools/gen-cases.py && tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl

# Optional: mutation check and line counts
tools/mutants.sh
python3 tools/loc.py .upstream/solidus < tools/loc-slice.txt
python3 tools/loc.py /path/to/gems/money-6.19.0 < tools/loc-slice-money.txt
python3 tools/loc.py --spp spp/solidus.spp
```

`SOLIDUS_URL` selects another download location for the source.
