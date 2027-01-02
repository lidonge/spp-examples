# Kill Bill invoice generation on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Kill Bill, Java, Apache-2.0. 360 lines in scope (layout-neutral). |
| S++ lines | 148 effective lines: 46 declarations, 102 logic. S++ is 0.41 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 7,697 cases, 192,241 compared fields, 0 differences against the original Java. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.41 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Kill Bill](https://github.com/killbill/killbill) is a widely used open-source subscription billing and payments platform written in Java (Apache-2.0). This directory holds one of its core business modules rewritten in S++: the generation of recurring and fixed-price invoice items for a subscription. The S++ version is checked against the original Java on 7,697 cases with 0 differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 148 code lines) | [`spp/billing.spp`](spp/billing.spp), APP declaration [`spp/billing.app`](spp/billing.app) |
| The same source in parts: declarations, 7 calculates, the scenario | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
| Case grid and the original program's results | [`cases/grid.tsv`](cases/grid.tsv), [`expected/grid.tsv`](expected/grid.tsv) |
| Oracle driver that runs the original Java | [`oracle/driver/Oracle.java`](oracle/driver/Oracle.java) |
| Comparison, mutation check and line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Java is not copied into this repository. `tools/fetch-upstream.sh` downloads it at the pinned commit `66ad03152702c821b36693c3c92d06f3947618ca` (master, 2026-12-04). For the line count it also downloads the killbill-api 0.55.1 sources, where Kill Bill declares the billing data types (billing periods, plans, invoice items). Kill Bill is licensed under the Apache License 2.0, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## What the module does

Given a subscription's billing events (create, plan change, phase change, cancel, bill cycle day change) and a target date, Kill Bill proposes the invoice items that are due. The slice covers:

* in-advance and in-arrear billing, including the greedy in-arrear mode;
* nine billing periods, from daily to annual;
* leading and trailing proration, by real days or by fixed 30-day months;
* bill cycle day alignment, with clipping at the end of short months;
* plan changes, cancellations and bill cycle day changes in the middle of a period;
* trial phases with a fixed price followed by an evergreen recurring price;
* currency scale (2 decimals, or 0 for JPY) and quantity.

The Java it replaces is `FixedAndRecurringInvoiceItemGenerator` (recurring and fixed passes, item data generation), `BillingIntervalDetail`, the proration and period functions of `InvoiceDateUtils`, and `BillCycleDayCalculator.alignProposedBillCycleDate`. Out of scope: persistence, repair of items already invoiced (`AccountItemTree`), usage billing, payments, tags, plugins, notification dates and safety bounds.

## Results

* **7,697 cases, 192,241 compared fields, 0 differences.** Each case runs the original generator classes and the generated S++ service on the same billing events and compares every proposed item: kind, start date, end date (null when the item has no end), amount, and the rate of recurring items; a check after the last item makes sure no extra item is proposed. There are no departures from the original and no classified differences. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** 16 one-line mutants were put into the S++ one at a time, each a plausible billing bug (proration, bill cycle day alignment, in-advance and in-arrear end dates, greedy mode, rounding, fixed items). Every one is caught: each changes between 2 and 3,848 cases. See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: the S++ is less than half the Java in logic and in total.** Counted by one layout-neutral rule for both sides ([`tools/loc.py`](tools/loc.py), code lines only, split into data declarations and logic): the Java this slice translates is 77 declaration lines and 283 logic lines (360), including the data types it uses from the killbill-api jar; the S++ is 46 declaration lines and 102 logic lines in 7 calculates and a scenario (148). Logic 0.36, declarations 0.60, total 0.41 of the Java. Counting rule (since 2026-12-10, layout-neutral, identical on both sides and in every language): blank lines, comment lines, imports and lines that hold only delimiters (`{`, `}`, `)`, `];`, `});`, Ruby `end`) are not counted, and a statement or declaration wrapped over several lines counts as one line, so line breaks and brace placement do not change the numbers. The rule is written at the top of [`tools/loc.py`](tools/loc.py). See [`evidence/loc.txt`](evidence/loc.txt).
* Behaviour of the original is kept on purpose, including two quirks: leading proration measures the billing period backwards from the next bill cycle date, and fixed-30-day proration compares only the month numbers of the start and end dates.
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

## What the S++ looks like

Dates are a built-in type with calendar operators, so the billing calendar is written directly. This is Kill Bill's `alignProposedBillCycleDate` applied to the next period:

```spp
atomic calculate advance(Interval) {
    interval.cycle = interval.cycle + interval.months months + interval.days days;
    if (interval.months > 0) {
        interval.cycle = interval.cycle.monthStart + (min(interval.billCycleDay, interval.cycle.daysInMonth) - 1) days;
    }
}
```

`d + n months` clips the day of the month the way Joda-Time does, `d.monthStart` and `d.daysInMonth` align a date to the bill cycle day, and `(b - a) / 1 day` counts days. A missing end date is simply `null`. Proposed items are appended with an object literal (`invoiceItems += {kind: ..., startDay: ..., amount: roundHalfUp(ratio * rate, billingContext.currencyScale)}`), and the decimal types state their scale and rounding (`BigDecimal(30,9,HALF_UP)` for the proration share), so the currency rounding of the original is visible in the code.

The S++ walks the bill cycle dates forward instead of recomputing each one from the first and counting whole periods with `Months.monthsBetween`: every date in the walk is aligned to the bill cycle day, so the walk and Kill Bill's arithmetic give the same dates and the same number of whole periods (the comparison confirms it on every case).

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded case grid: single subscriptions over every period, mode, start date and bill cycle day, plus cancellations, plan changes, trials with fixed prices and bill cycle day changes.
2. `tools/build-oracle.sh` downloads the pinned Kill Bill source and the API jars it needs, and compiles the generator classes straight from source with `javac`. No Kill Bill server and no database are involved. `oracle/driver/Oracle.java` feeds each case to the original `FixedAndRecurringInvoiceItemGenerator`, with the billing events, plan, phase and configuration supplied as `java.lang.reflect.Proxy` objects. `tools/run-oracle.sh` writes `expected/grid.tsv`.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/kb_cases.py` turns the grid into service requests and expected values; it only changes representation: dates as ISO text, a missing end date as null and a price the phase does not have as `hasRecurring` / `hasFixed` false (an unset number reads 0 in S++, so a price that may be absent carries a presence flag; the difftest runner zero-fills unset numbers as the platform does).
4. `tools/difftest.py` runs every request through the generated `generateInvoiceItems` scenario and compares each field with the original's result.

The first version (19 calculates, 391 lines) was drafted by a local code model trained on S++, working from one rule card per Java method, and corrected by the lead model. It was then rewritten for conciseness by the lead model into the present 7 calculates (190 lines), with the same comparison and a larger mutant set as the gate.

## Run it

Last checked with the S++ Community CLI built from spp-basic main 8acf569 (current syntax: `decimal(p,s,mode)`, filters `[a == b]`, `+= 1`, `x.roundHalfUp(n)`, `Scenario name = calculate;`). The recorded test counts below are unchanged by that migration.

Requirements: Git, curl, Python 3.9 or newer, JDK 25, the S++ Community CLI jar, and a Maven repository with H2 2.2.224, MyBatis 3.5.15, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17 and jackson-databind-nullable 0.2.6.

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/maven/repository        # default ~/.m2/repository

# S++ against the stored results of the original
tools/assemble.sh && tools/build-spp.sh && python3 tools/kb_cases.py grid
python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl

# Optional: rebuild the original's results (downloads Kill Bill and its API jars from GitHub and Maven Central)
tools/build-oracle.sh && tools/run-oracle.sh cases/grid.tsv expected/grid.tsv

# Optional: mutation check and line counts (tools/fetch-upstream.sh first)
tools/mutants.sh
python3 tools/loc.py .upstream < tools/loc-slice.txt && python3 tools/loc.py --spp spp/billing.spp
```

`KB_URL` and `MAVEN_MIRROR` select other download locations.
