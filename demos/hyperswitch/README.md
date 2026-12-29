# Hyperswitch money rules on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Hyperswitch, Rust, Apache-2.0. 974 lines in scope (layout-neutral). |
| S++ lines | 240 effective lines: 73 declarations, 167 logic. S++ is 0.25 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 29,041 cases, 85,207 compared fields, 0 unexplained differences against the original Rust (624 cases classified: the original computes money in floating point). |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.25 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Hyperswitch](https://github.com/juspay/hyperswitch) is an open-source payments switch written in Rust (Apache-2.0). This directory holds three of its core business rule sets rewritten in S++: money amount conversion between minor and major units, surcharge calculation, and the payment, payment method and payout status rules. The S++ version is checked against the original Rust on 29,041 cases with 0 unexplained differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 240 code lines) | [`spp/payments.spp`](spp/payments.spp), APP declaration [`spp/payments.app`](spp/payments.app) |
| The same source in parts: declarations, 5 checks, 14 calculates, 12 scenarios | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
| Case grid and the original code's results | [`cases/grid.jsonl`](cases/grid.jsonl), [`expected/grid.jsonl`](expected/grid.jsonl) |
| Oracle driver: a small Rust crate that calls the original functions | [`oracle/driver/`](oracle/driver/) |
| Comparison, mutation check and line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Rust is not copied into this repository, apart from three short pieces inside the oracle driver (see below). `tools/fetch-upstream.sh` downloads the source at tag `2026.12.04.0`, commit `ebe38bb12ec58ab2375b883f9b70baa0a409609d`. Hyperswitch is licensed under the Apache License 2.0, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## What the rules do

* **Currency exponents and amount conversion.** Which of the 160 currencies have 0, 2 or 3 decimals; minor units to the major-unit text; a major-unit text to minor units (truncation, 64-bit range check); the `to_currency_base_unit` conversions, including the 32-bit range check.
* **Surcharges.** Percentage text validation (0 to 100, at most two decimals), percentage of an amount rounded up, fixed or rate surcharge, tax on the surcharge, and the new net amount with earlier surcharges, interest and offers.
* **Status rules.** Attempt status to intent status and to payment method status; terminal, failure, success and retry flags of attempts, intents and payouts; the allowed moves of a stored payment method; the status checks of eleven payment operations (confirm, cancel, capture-related, update and others), which reject with `PRECONDITION_FAILED`.

The Rust it replaces lives in `common_enums`, `common_utils`, `hyperswitch_domain_models` and `router` (surcharge decision glue and the operation status lists). Routing, connectors, storage and HTTP are out of scope.

## Results

* **29,041 cases, 85,207 compared fields, 0 unexplained differences.** 28,417 cases match the original exactly. In the other 624 the original computes money through floating point (`f64`) and gets a wrong result; there the comparison expects the exact decimal value, which the S++ produces in every case. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** 28 one-line mutants were put into the S++ one at a time, and every one changes at least one case (up to 5,797). The status grids list each status once, so a mutant of one status changes only a few cases. See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: 974 lines of Rust become 240 lines of S++**, counted by one layout-neutral rule on both sides (code lines only, declarations and logic apart, [`tools/loc.py`](tools/loc.py)): declarations 279 against 73 (S++/Rust 0.26), logic 695 against 167 (0.24), total 0.25. The Rust side is the slice in [`tools/loc-slice.txt`](tools/loc-slice.txt), including the status lists at the call sites of the payment operations. Two Rust functions list every currency with its decimal class (319 logic lines) and the `Currency` enum takes 162 lines; S++ declares the enum in one line and names the 24 exceptional currencies in one 7-line calculate. Without those two tables the logic is 376 Rust lines against 160 S++ lines (0.43). Counting rule (since 2026-12-10, layout-neutral, identical on both sides and in every language): blank lines, comment lines, imports and lines that hold only delimiters (`{`, `}`, `)`, `];`, `});`, Ruby `end`) are not counted, and a statement or declaration wrapped over several lines counts as one line, so line breaks and brace placement do not change the numbers. The rule is written at the top of [`tools/loc.py`](tools/loc.py). See [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

### The 624 floating point cases

These are defects of the original, all of one kind: money handled as binary floating point.

* `Percentage::apply_and_ceil_result` computes `(amount as f64 * (pct / 100.0)).ceil()`. 2.2% of 1000 gives 23 instead of 22 (29 cases).
* Minor units to major-unit text goes through `f64`. From about 3.6 × 10^15 minor units the text is wrong; for the largest 64-bit amount in AED the original prints `92233720368547760.00` instead of `92233720368547758.07` (495 cases).
* `to_currency_base_unit` formats a three-decimal currency with two decimals through `f64`, so ties round either way depending on the binary value (1,015 BHD fils gives 1.01 or 1.02). S++ rounds half up (100 cases).

S++ has no floating point type. Decimal types state their precision, scale and rounding, for example `BigDecimal(40,0,DOWN)` for minor units.

Behaviour of the original is otherwise kept on purpose, including its quirks: CLF (four decimals) converts like a two-decimal currency, a zero-decimal currency still gets two decimals in `to_currency_base_unit`, and major to minor conversion truncates instead of rounding.

## What the S++ looks like

```spp
// get_surcharge_details_from_surcharge_output: the fixed amount or the rate applied to the base; the tax rate applies to it
atomic calculate surchargeAmount(Charge, Surcharge, SurchargeRate, SurchargeTax) {
    charge.surcharge = surcharge.isRate ? rate.amount : surcharge.fixedAmount;
    tax.base = charge.surcharge;
}

// Percentage::apply_and_ceil_result, in exact decimals
atomic calculate ceilPercentage(Pct) {
    pct.amount = (pct.base * #pct.text / 100).ceil;
}
```

The surcharge rate and the tax rate are two roles of one `Pct` type (`take Pct as SurchargeRate;`), so one check and one calculate validate and apply both. The scenario calls them per role: `checkPercentage(rate); ... checkApplicable(tax); ceilPercentage(tax);`.

Operation preconditions are S++ checks that reject with a business code; the user-facing message ("You cannot confirm this payment because it has status succeeded") is a text template on the APP side, and the comparison asserts it equals the original's message.

## How the comparison is built

1. `tools/build-oracle.sh` downloads the pinned source and builds `oracle/driver`, a Rust crate with path dependencies on the original `common_enums` and `common_utils` crates. It reads cases as JSON lines and calls the original functions. Three pieces whose crates are not built (the surcharge glue, `NetAmount` totals and the operation status lists) are copied verbatim into the driver and run over the original `MinorUnit` and `Percentage` types.
2. `tools/gen-cases.py` writes the seeded grid: every currency, ties at the rounding digit, the 32-bit and 64-bit bounds, percentage texts, surcharge combinations, and every status of every state machine. `tools/run-oracle.sh` writes `expected/grid.jsonl`. Both regenerate byte-identical.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/hs_cases.py` turns the grid into service requests and expected values; it only changes representation (amount texts as decimal plus scale, the message template, the surcharge rate and tax rate as two percentage participants).
4. `tools/difftest.py` runs every request through the generated scenarios with `tools/runner/SppJsonlRunner.java` and compares each field, including the rejection code.

The first drafts of the calculates came from a local code model trained on S++, working from one rule card per Rust function, with up to two repair rounds against the full grid. The lead model then rewrote the S++ for idiom and size (422 to 308 lines by the earlier physical-line count): one check for all operation status lists instead of two calculates and a check, the percentage rules shared by the rate and the tax roles instead of written twice, derived flags reused (`authorizationSuccess = success || ...`), and no fields, constants or calculates that only carried values between steps.

Where the S++ is still longer than it needs to be: S++ has no enum set test (`status in {A, B}`) or mapping expression yet, so status lists are written as `==` comparisons and the attempt-to-intent mapping as an if/else chain (35 lines).

## Run it

Last checked with the S++ Community CLI built from spp-basic main 8acf569 (current syntax: `decimal(p,s,mode)`, filters `[a == b]`, `+= 1`, `x.roundHalfUp(n)`, `Scenario name = calculate;`). The recorded test counts below are unchanged by that migration.

Requirements: Git, curl, Python 3.9 or newer, JDK 25, the S++ Community CLI jar, a Maven repository with H2 2.2.224, MyBatis 3.5.15, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17 and jackson-databind-nullable 0.2.6; for the oracle, a Rust toolchain (rustup, stable) and a C compiler (OpenSSL is built from source).

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/maven/repository        # default ~/.m2/repository

# S++ against the stored results of the original
tools/assemble.sh && tools/build-spp.sh && python3 tools/hs_cases.py grid
python3 tools/difftest.py

# Optional: rebuild the original's results (downloads Hyperswitch from GitHub and crates from crates.io)
tools/build-oracle.sh && python3 tools/gen-cases.py && tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl

# Optional: mutation check and line counts (tools/fetch-upstream.sh puts the source in .upstream/hyperswitch)
tools/mutants.sh
python3 tools/loc.py .upstream/hyperswitch < tools/loc-slice.txt
python3 tools/loc.py --spp spp/payments.spp
```

`HS_URL` selects another download location for the source.
