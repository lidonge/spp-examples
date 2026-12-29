# ASC Lab insurance POC (pricing, policy termination, policy account) on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | asc-lab/micronaut-microservices-poc, Java, Apache-2.0. 205 lines in scope (layout-neutral). |
| S++ lines | 82 effective lines: 17 declarations, 65 logic. S++ is 0.40 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 6,000 cases in four units, 0 unexplained differences against the original Java (120 pricing cases classified: the original crashes). |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.40 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[asc-lab/micronaut-microservices-poc](https://github.com/asc-lab/micronaut-microservices-poc) is an open-source sales and policy administration system for travel, house, farm and car insurance, written in Java (Apache-2.0). This directory holds the business rules of three of its services rewritten in S++: tariff pricing, policy termination with pro-rata price correction, the policy account balance and the offer expiry test. The S++ version is checked against the unmodified Java domain classes on 6,000 cases with 0 differences.

| What | Where |
| --- | --- |
| S++ source (one file) | [`spp/insurance.spp`](spp/insurance.spp), APP declaration [`spp/insurance.app`](spp/insurance.app) |
| Rule card | [`specs/insurance.md`](specs/insurance.md) |
| Case grid generator | [`oracle/cases.py`](oracle/cases.py) |
| Oracle: feeds the cases to the unmodified Java domain classes | [`oracle/OracleMain.java`](oracle/OracleMain.java), [`oracle/PricingOracle.java`](oracle/PricingOracle.java), [`oracle/PolicyOracle.java`](oracle/PolicyOracle.java), [`oracle/PaymentOracle.java`](oracle/PaymentOracle.java) |
| Comparison, mutation check, line counts | [`evidence/`](evidence/) |
| Minimal repros of two compiler gaps | [`repro/`](repro/) |
| Scripts | [`tools/`](tools/) |

The original Java is not copied into this repository. `tools/fetch-upstream.sh` fetches the project at the pinned commit `9871a2e482f6ff8a358b8f3c6caa460374e76c36` (2021-04-19) and checks its licence file; `tools/build-oracle.sh` compiles the compared domain classes with Lombok, MVEL 2.4.0 and the JPA annotation jar from Maven Central (the oracle runs on JDK 17 because MVEL 2.4.0 needs `java.lang.Compiler`, removed in JDK 21). The project is licensed under the Apache License 2.0, and so is this translation; see [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## Scope

| Unit | Upstream | S++ scenario |
|---|---|---|
| Price | pricing-service `Tariff.calculatePrice` with `DemoTariffsFactory` (TRI, HSI, FAI, CAR): base price rules, percent markups, total | `quotePremium` |
| Terminate | policy-service `Policy.terminate`, `PolicyVersionCollection.addTerminalVersion`, `CoverCollection.correct`, `DateRange` | `terminatePolicy` |
| Balance | payment-service `PolicyAccount.balanceAt` with the three entry types | `balanceOn` |
| Expired | policy-service `Offer.isExpired` | `offerExpiry` |

Out of scope: the MVEL formula engine (the four demo tariffs are compiled), persistence, Kafka and HTTP, offer and policy creation, bank statement CSV import, agent and product services.

## S++
Base prices per product, an ordered list of markup factors, one rounding loop, and version chaining with a 20-digit factor for the pro-rata correction. There are no quantum positions: the original has none (termination recomputes prices, the account balance is a derived sum), so none were invented.

## Results

| Unit | Cases | Observations | Compared fields | Differences |
|---|---:|---:|---:|---:|
| Price (`quotePremium`) | 1,500 | 1,500 (1,380 compared) | 4,365 | 0 |
| Terminate (`terminatePolicy`) | 1,500 | 3,803 steps (2,686 accepted, 1,117 refused) | 84,995 | 0 |
| Balance (`balanceOn`) | 1,500 | 3,710 balances | 3,710 | 0 |
| Expired (`offerExpiry`) | 1,500 | 1,500 | 1,500 | 0 |
| Total | 6,000 | | 94,570 | 0 |

* **0 differences** ([`evidence/difftest.txt`](evidence/difftest.txt)). Prices are compared as decimal values (the original keeps the MVEL scale, e.g. 219.00, S++ 219). Termination is replayed step by step: each accepted step's version list is the next request. Dates are ISO dates on both sides.
* **Classified departures: 120 of 1,500 price cases are not compared.** The original throws `NullPointerException` when a markup applies while some selected cover has no base price (`PercentMarkupRule.apply` multiplies a null price). S++ answers those (unpriced covers stay unpriced). Covers without a rule and without an applicable markup are compared (price absent on both sides).
* **The grid catches deliberate bugs.** 34 hand mutants of the S++ (base-price constants and rates of every product and cover, markup conditions, the markup rounding mode, the total, the termination bounds, last-version choice, day counts and denominator, factor scale, price rounding, validity start, version number, the balance date and sign rules, the 30-day offer window and its boundary) are listed in [`evidence/mutants.txt`](evidence/mutants.txt): all are caught, two by an S++ crash, the rest by differing results.
* **Size: 205 lines of Java become 82 lines of S++ (0.40 times), counted by one layout-neutral rule on both sides.** Logic: 155 against 65 (0.42); the Java side is the tariff, rule, calculation, version, cover, date-range, offer and account methods the scenarios replace. Declarations: 50 against 17 (0.34); the Java side is the fields of those classes (persistence ids excluded). Counting rule (identical on both sides): blank lines, comment lines, imports and lines that hold only delimiters are not counted, and a statement wrapped over several lines counts once; see [`tools/loc.py`](tools/loc.py), [`tools/loc-slice.txt`](tools/loc-slice.txt) and [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers a synthetic grid. It is evidence, not a proof of equivalence.

## What the S++ looks like

Termination copies the last version, moves the end of the cover period and re-prices every line with the pro-rata factor:

```spp
Version next = last.copy;
next.number += 1;
next.coverTo = termination.at;
next.validFrom = termination.at + 1 day;
for (Line line : next.lines) { line.price = (line.price * factor).roundHalfUp(2); }
next.total = next.lines.price.sum;
termination.versions += next;
```

## Compiler gaps (minimal repro in [`repro/`](repro/), `tools/repro.sh`)
Both reproduce with the S++ Basic compiler built from `main` on 2026-12-12; the S++ source carries no workaround, the harness does.
1. A `for` over an array field the request leaves out throws NullPointerException (an unset array should be empty). The harness sends `markups: []`.
2. `x += y` on an unset decimal field throws NullPointerException, although the cheat sheet says an unset number reads 0 (found in the Tania slice, same repro).

## Run

Needs the S++ Basic command line (`BASIC_CLI_JAR`), a Maven repository with the generated-code dependencies (`SDK_M2`), JDK 25 for S++ and JDK 17 for the oracle, and network access to GitHub and Maven Central:

    tools/fetch-upstream.sh && tools/build-oracle.sh && tools/build-spp.sh && tools/difftest.py && tools/mutate.py
    python3 tools/loc.py .scratch/src < tools/loc-slice.txt && python3 tools/loc.py --spp spp/insurance.spp
