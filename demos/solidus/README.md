# Solidus promotion calculators and tax on S++

[Solidus](https://github.com/solidusio/solidus) is a widely used open-source e-commerce framework written in Ruby on Rails (BSD-3-Clause). This directory holds a slice of its pricing logic rewritten in S++: the promotion calculators, the default tax calculator and two promotion eligibility rules. The S++ version is checked against the original Ruby on 9,000 cases with 0 differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 400 code lines) | [`spp/solidus.spp`](spp/solidus.spp), APP declaration [`spp/solidus.app`](spp/solidus.app) |
| The same source in parts: declarations, 20 calculates, 11 scenarios | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
| Case grid and the original code's results | [`cases/grid.jsonl`](cases/grid.jsonl), [`expected/grid.jsonl`](expected/grid.jsonl) |
| Oracle driver: a Ruby script that loads the original files | [`oracle/oracle.rb`](oracle/oracle.rb) |
| Comparison, mutation check and line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Ruby is not copied into this repository. `tools/fetch-upstream.sh` downloads it at the pinned commit `92907db2d0b5d717968f73e06e83c8c9f1e44de8` (main, 2026-12-06). Solidus is licensed under the BSD 3-Clause license, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## What the slice does

* **Promotion calculators.** `FlatPercentItemTotal` (percentage of the order total, capped at the total), `FlatRate`, `FlexiRate` (first item, additional items, maximum), `PercentOnLineItem`, `TieredFlatRate` and `TieredPercent` (the amount of the highest tier reached), and `DistributedAmount`, which splits a flat discount over the actionable line items the way the money gem's `Money#allocate` does.
* **Tax.** `DefaultTax` for a line item, a shipment, a shipping rate and a whole order: the rates of a zone that are active and match the item's tax category, included versus additional tax, rounded to the currency exponent half up.
* **Eligibility rules.** `ItemTotal` (greater than, or at least, the preferred amount, with an exact currency match) and `MinimumQuantity` (quantity of the actionable line items).

Out of scope: ActiveRecord persistence, Rails, database lookups of promotion rules, matching an address to a tax zone (the rates are given as input), user interface and messages, validations, and the newer `SolidusPromotions` engine, which has the same families of calculators under other class names.

## Results

* **9,000 cases, 9,000 compared fields, 0 differences.** Each case calls the original Ruby class and the generated S++ service with the same input and compares the amount or the verdict. There are no departures from the original and no classified differences. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** Eight one-line mutants were put into the S++ one at a time, and every one changes at least one case (from 4 to 485). See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: 334 lines of Ruby become 400 lines of S++, so the S++ is larger (1.20 times).** The Ruby is 12 files; the money gem's allocation code (41 lines) is used through `Money#allocate` and not counted. 136 of the S++ lines are declarations. The reasons are listed in [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

The grid covers ten currencies with 0 to 4 decimals, ties at the rounding digit, tier tables, included, additional and inactive tax rates that share categories, and allocation inputs with zero, negative and non-actionable parts. 1,038 cases use lower-case currency codes, because Ruby compares them with `casecmp`; S++ writes this as `~=`. With `==` instead of `~=` 701 cases differ.

## What the S++ looks like

The money gem's allocation hands out the remainder from the last part to the first: each part takes `remaining * part / sum of the parts up to it`, truncated. That cascade is one loop:

```spp
atomic calculate distSplit(DistItem[], Cents) {
    Cents.step = Cents.count - 1;
    while (Cents.step >= 0) {
        Cents.partsSum = 0;
        for (DistItem row : DistItem[]) {
            if (row.ordinal <= Cents.step && row.actionable) {
                Cents.partsSum = Cents.partsSum + row.part;
            }
        }
        for (DistItem row : DistItem[]) {
            if (row.ordinal == Cents.step && row.actionable) {
                row.share = 0;
                if (Cents.partsSum > 0) {
                    BigDecimal(38,12,DOWN) quotient = Cents.remaining * row.part / Cents.partsSum;
                    row.share = quotient;
                }
                Cents.remaining = Cents.remaining - row.share;
            }
        }
        Cents.step = Cents.step - 1;
    }
}
```

Decimal types state precision, scale and rounding, so the half-up rounding of tax and the half-even rounding of the allocation total are visible in the source (`roundHalfUp`, `roundHalfEven`).

## Behaviour kept on purpose

* `DefaultTax` sums every active zone rate of the item's category, included or not, exactly like the original.
* The allocation is made in the default currency (`Money.default_currency`), not the currency of the line items, and its total is rounded half even to the minor unit; when all parts are zero it allocates evenly.
* Currency codes are compared without regard to case where Ruby does; `ItemTotal` compares exactly.

## Representation (the adapter, not business logic)

`tools/solidus_cases.py` turns the grid into service requests and expected values. Lists become rows, optional tax categories become three flags, and numeric working fields of a row are sent as 0 (a missing numeric input arrives as null and a comparison on it throws). `Money::Currency#exponent` is a table in S++ with the ten currencies of the grid; other codes default to 2. Rounding to a variable number of places needs one typed local per scale (0, 2, 3, 4).

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded case grid.
2. `oracle/oracle.rb` loads the original Solidus files unchanged in plain Ruby (no Rails, no database) and calls them as Solidus does: preferences through the real `Spree::Preferences::Preferable`, the real `Calculator#compute` dispatch for `DefaultTax`, and the `before_validation` blocks run by a stub. Persistence-only classes are stubbed (the base class, the order, line item, shipment, tax rate and promotion objects are value objects fed from the grid). `tools/run-oracle.sh` writes `expected/grid.jsonl`; regenerating it gives a byte-identical file.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/solidus_cases.py` writes the requests.
4. `tools/difftest.py` runs every request through the generated scenarios with `tools/runner/SppRunner.java` and compares each field.

The first drafts of the 20 calculates came from a local code model trained on S++, working from one rule card per Ruby method. Drafts had to compile and pass a sample of the grid before they were kept; the rest were corrected or rewritten by the lead model.

## Run it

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
python3 tools/loc.py --spp spp/solidus.spp
```

`SOLIDUS_URL` selects another download location for the source.
