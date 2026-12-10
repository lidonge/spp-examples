# Kill Bill invoice generation on S++

[Kill Bill](https://github.com/killbill/killbill) is a widely used open-source subscription billing and payments platform written in Java (Apache-2.0). This directory holds one of its core business modules rewritten in S++: the generation of recurring and fixed-price invoice items for a subscription. The S++ version is checked against the original Java on 7,697 cases with 0 differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 391 code lines) | [`spp/billing.spp`](spp/billing.spp), APP declaration [`spp/billing.app`](spp/billing.app) |
| The same source in parts: declarations, 19 calculates, the scenario | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
| Case grid and the original program's results | [`cases/grid.tsv`](cases/grid.tsv), [`expected/grid.tsv`](expected/grid.tsv) |
| Oracle driver that runs the original Java | [`oracle/driver/Oracle.java`](oracle/driver/Oracle.java) |
| Comparison, mutation check and line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Java is not copied into this repository. `tools/fetch-upstream.sh` downloads it at the pinned commit `66ad03152702c821b36693c3c92d06f3947618ca` (master, 2026-12-04). Kill Bill is licensed under the Apache License 2.0, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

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

* **7,697 cases, 229,330 compared fields, 0 differences.** Each case runs the original generator classes and the generated S++ service on the same billing events and compares every proposed item: kind, start date, end date, rate and amount. There are no departures from the original and no classified differences. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** Eight one-line mutants were put into the S++ one at a time. Seven change between 70 and 2,096 cases. The eighth is equivalent on every input the module can produce. See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: 447 lines of Java become 391 lines of S++.** The S++ is 80 lines of declarations, 305 lines in 19 calculates and a 6-line scenario. The Java count covers only the methods translated and excludes the data types, which Kill Bill keeps in a separate API jar; their S++ counterparts are inside the 80 declaration lines. See [`evidence/loc.txt`](evidence/loc.txt).
* Behaviour of the original is kept on purpose, including two quirks: leading proration measures the billing period backwards from the next bill cycle date, and fixed-30-day proration compares only the month numbers of the start and end dates.
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

## What the S++ looks like

Dates are a built-in type with calendar operators, so the billing calendar is written directly:

```spp
atomic calculate prorateBeforeFirst(Proration, Interval) {
    Proration.nextCycleDay = Proration.toDay;
    Proration.previousCycleDay = Proration.toDay - Interval.periodMonths months - Interval.periodDays days;
    prorate;
}
```

`d + n months` clips the day of the month the way Joda-Time does, `d.monthStart` and `d.daysInMonth` align a date to the bill cycle day, and `(b - a) / 1 day` counts days. Proposed items are appended with an object literal (`InvoiceItem[] += {kind: ..., startDay: ..., amount: ...}`), and the decimal types state their scale and rounding (`BigDecimal(15,2,HALF_UP)`), so the currency rounding of the original is visible in the declaration.

## How the comparison is built

1. `tools/gen-cases.py` writes the seeded case grid: single subscriptions over every period, mode, start date and bill cycle day, plus cancellations, plan changes, trials with fixed prices and bill cycle day changes.
2. `tools/build-oracle.sh` downloads the pinned Kill Bill source and the API jars it needs, and compiles the generator classes straight from source with `javac`. No Kill Bill server and no database are involved. `oracle/driver/Oracle.java` feeds each case to the original `FixedAndRecurringInvoiceItemGenerator`, with the billing events, plan, phase and configuration supplied as `java.lang.reflect.Proxy` objects. `tools/run-oracle.sh` writes `expected/grid.tsv`.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/kb_cases.py` turns the grid into service requests and expected values; it only changes representation, for example dates as ISO text.
4. `tools/difftest.py` runs every request through the generated `generateInvoiceItems` scenario and compares each field with the original's result.

The first drafts of the 19 calculates came from a local code model trained on S++, working from one rule card per Java method. Drafts had to compile and pass the comparison before they were kept; the rest were corrected or rewritten by the lead model.

## Run it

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
python3 tools/loc.py .upstream/killbill < tools/loc-slice.txt
```

`KB_URL` and `MAVEN_MIRROR` select other download locations.
