# Apache Fineract loan schedules on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Apache Fineract, Java, Apache-2.0. 385 lines in scope (layout-neutral). |
| S++ lines | 113 effective lines: 30 declarations, 83 logic. S++ is 0.29 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 2,880 loans, 33,408 schedule rows, 169,920 compared fields, 0 differences against the original Java. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Concise: 0.29 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[Apache Fineract](https://github.com/apache/fineract) is a widely used open-source core banking and microfinance platform written in Java (Apache-2.0). This directory holds one of its core calculations rewritten in S++: the generation of a cumulative loan repayment schedule. The S++ version is checked against the original Java on 2,880 loans (33,408 schedule rows) with 0 differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 113 code lines) | [`spp/loan.spp`](spp/loan.spp), APP declaration [`spp/loan.app`](spp/loan.app) |
| The same source in parts: declarations, 2 prefab functions, 3 calculates, the scenario | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
| Case grid and the original code's results | [`cases/grid.tsv`](cases/grid.tsv), [`expected/grid.tsv`](expected/grid.tsv) |
| Oracle driver that runs the original Java generators | [`oracle/driver/Oracle.java`](oracle/driver/Oracle.java) |
| Comparison, mutation check and line counts | [`evidence/`](evidence/) |
| Scripts | [`tools/`](tools/) |

The original Java is not copied into this repository. `tools/fetch-upstream.sh` downloads it at the pinned commit `cb93c4082cc1f3fb1100d0ab5e202fe168666de3` (master, 2026-12-06). Fineract is licensed under the Apache License 2.0, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## What the slice does

Given loan terms (principal, annual rate, number of repayments, repayment frequency, amortization, interest method, interest calculation period, day-count conventions, disbursement date), it produces the repayment schedule: due dates, and principal, interest and balance of every instalment.

* declining balance and flat interest; equal instalments and equal principal;
* monthly and weekly repayments;
* interest per repayment period or per day;
* 30/360, 365 and actual day counts, including the split of a period over a leap year and a common year;
* the last instalment closes the loan (rounding remainders).

Out of scope: grace periods, interest recalculation, term variations, multiple disbursements, charges, holidays and repayment allocation.

## Results

* **2,880 cases, 33,408 schedule rows, 169,920 compared fields, 0 differences.** Each case runs the original schedule generators and the generated S++ service on the same loan terms and compares the number, due date, principal, interest and balance of every instalment, and checks that no row follows the last one. There are no departures from the original and no classified differences. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** Twelve one-line mutants were put into the S++ one at a time, and every one was caught. See [`evidence/mutants.txt`](evidence/mutants.txt).

  | Mutant | Differing cases |
  | --- | --- |
  | rounding to 18 significant digits instead of 19 | 3 |
  | leap-year days at 1/365 | 98 |
  | leap-year split by the year a part starts in | 42 |
  | weekly due dates 6 days apart | 1,440 |
  | monthly due dates chained from the previous date (no month-end anchor) | 61 |
  | 31-day months for daily interest | 90 |
  | last instalment one period early | 2,315 |
  | daily interest with a 360-day year at 365 | 360 |
  | flat interest for one period more | 1,080 |
  | EMI grown over one period more | 432 |
  | zero-rate EMI over one repayment more | 144 |
  | declining interest on the original principal | 864 |

  The guard that caps a principal larger than the remaining balance (Fineract's overpayment adjustment) is kept but never triggers on this grid, so no mutant targets it.
* **Size: 113 lines of S++ against 385 lines of Java, counted by the same layout-neutral rule.** `tools/loc-slice.txt` lists, method by method, the Java line ranges the S++ translates: the schedule loop, the interest and principal of a period, the rate, EMI, flat-interest and last-instalment methods of `LoanApplicationTerms`, the due-date generator and the month-end clamp. Branches that are out of scope (grace, recalculation, charges, holidays and the rest) are not counted. Logic: 83 S++ lines against 341 Java lines (0.24); declarations: 30 against 44 (0.68); total 0.29. The 19-significant-digit rounding that Java gets from `java.math.MathContext` is spelled out in S++ as two prefab functions and is not counted on the Java side. Counting rule (since 2026-12-10, layout-neutral, identical on both sides and in every language): blank lines, comment lines, imports and lines that hold only delimiters (`{`, `}`, `)`, `];`, `});`, Ruby `end`) are not counted, and a statement or declaration wrapped over several lines counts as one line, so line breaks and brace placement do not change the numbers. The rule is written at the top of [`tools/loc.py`](tools/loc.py). See [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

The grid is the full product of three principals, four rates (0 to 24 percent), five numbers of repayments (1 to 36), monthly and 2-weekly repayments, both amortizations, both interest methods, both calculation periods and three day-count conventions.

## Differences in how it is written

* **Significant-digit rounding.** Fineract computes with a `MathContext` of 19 significant digits. S++ has no such context, so `mul19(a, b)` and `div19(a, b)` (prefab functions in [`frag/mathContext19.spp`](frag/mathContext19.spp)) round a product or quotient to 19 significant digits. Without them exact ties differ (for example 666.64 / 208 = 3.205). A prefab result first goes into a local, so a rounded value assigned to a field takes two lines.
* **No floating point.** S++ has no double. The EMI is the `pmt` formula in decimal, `(1 + r) ^ n`.
* **Dates are a built-in type.** Due dates are `disbursement + n months` (which keeps the anchor day, clamped to the month end) or `+ 7n days`; the leap-year split walks the period year by year with `.yearEnd` and `.isLeapYear`, and day counts are `(b - a) / 1 day`.
* The service appends the schedule rows (`scheduleRows += {...}`); the caller passes an empty list.

```spp
atomic calculate generateDueDates(LoanTerms, ScheduleRow[]) {
    Date startDay = loanTerms.disbursementDate;
    for (int k = 1; k <= loanTerms.numberOfRepayments; k += 1) {
        Date dueDay = loanTerms.disbursementDate + (k * loanTerms.repaymentEvery) months;
        if (loanTerms.freq == PeriodFreq.WEEKS) {
            dueDay = loanTerms.disbursementDate + (7 * k * loanTerms.repaymentEvery) days;
        }
        scheduleRows += {number: k, startDay: startDay, dueDay: dueDay};
        startDay = dueDay;
    }
}
```

## How the comparison is built

1. `tools/gen-cases.py > cases/grid.tsv` writes the case grid (a product of the parameters above, no randomness).
2. `tools/build-oracle.sh` downloads the pinned source, resolves its external jars with Gradle, and compiles the closure of the generator classes straight from source with `javac` (Lombok and MapStruct run). No Fineract server, database or Gradle build of the Fineract modules is involved. `oracle/driver/Oracle.java` calls the original `CumulativeDecliningBalanceInterestLoanScheduleGenerator` and `CumulativeFlatInterestLoanScheduleGenerator` with Mockito stubs for the repository, and prints the schedule rows. `tools/run-oracle.sh` writes `expected/grid.tsv`; regenerating it gives a byte-identical file.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/fineract_cases.py` turns the grid into service requests and expected values (dates as ISO text; the schedule list starts empty, and one expected entry past the last row checks that no extra row is generated).
4. `tools/difftest.py` runs every request through the generated `generateSchedule` scenario and compares each field.

The first drafts of the calculates came from a local code model trained on S++, working from one rule card per Java method; none was accepted as drafted, 5 were edited and 4 were rewritten by the lead model. The S++ was later cleaned to pass the current generator lint: the long period-rate calculate was split in two and repeated literals were named. It was then rewritten for conciseness (267 to 137 lines): the scratch rounding role and its three-line calls became two prefab functions, the 8 calculates became 3, the pre-allocated rows and their manual counter became appended rows, and the leap-year split follows Fineract's year-by-year walk; the 2,880-case comparison stayed at 0 differences.

## Run it

Last checked with the S++ Community CLI built from spp-basic main 8acf569 (current syntax: `decimal(p,s,mode)`, filters `[a == b]`, `+= 1`, `x.roundHalfUp(n)`, `Scenario name = calculate;`). The recorded test counts below are unchanged by that migration.

Requirements: Git, curl, unzip, Python 3.9 or newer, JDK 25, the S++ Community CLI jar, and a Maven repository with H2 2.2.224, MyBatis 3.5.15, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17 and jackson-databind-nullable 0.2.6.

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/maven/repository        # default ~/.m2/repository

# S++ against the stored results of the original
tools/assemble.sh && tools/build-spp.sh && python3 tools/fineract_cases.py grid
python3 tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl

# Optional: rebuild the original's results (downloads Fineract, Gradle 9.9.0 and its dependencies)
tools/build-oracle.sh && tools/run-oracle.sh cases/grid.tsv expected/grid.tsv

# Optional: mutation check and line counts
tools/mutants.sh
python3 tools/loc.py .upstream/fineract < tools/loc-slice.txt
python3 tools/loc.py --spp spp/loan.spp
```

`GRADLE_URL`, `MAVEN_PUBLIC_URL`, `GRADLE_PLUGIN_URL` and `FINERACT_URL` select other download locations (mirrors); `FINERACT_WORK` moves the dependency cache (default `.scratch/oracle-work`).
