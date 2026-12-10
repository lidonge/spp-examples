# Apache Fineract loan schedules on S++

[Apache Fineract](https://github.com/apache/fineract) is a widely used open-source core banking and microfinance platform written in Java (Apache-2.0). This directory holds one of its core calculations rewritten in S++: the generation of a cumulative loan repayment schedule. The S++ version is checked against the original Java on 2,880 loans (33,408 schedule rows) with 0 differences.

| What | Where |
| --- | --- |
| S++ source, assembled (one file, 267 code lines) | [`spp/loan.spp`](spp/loan.spp), APP declaration [`spp/loan.app`](spp/loan.app) |
| The same source in parts: declarations, 8 calculates, the scenario | [`parts/`](parts/), [`frag/`](frag/) (`tools/assemble.sh` joins them) |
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

* **2,880 cases, 33,408 schedule rows, 167,040 compared fields, 0 differences.** Each case runs the original schedule generators and the generated S++ service on the same loan terms and compares the due date, principal, interest and balance of every instalment. There are no departures from the original and no classified differences. See [`evidence/difftest.txt`](evidence/difftest.txt).
* **The grid catches deliberate bugs.** Eight one-line mutants were put into the S++ one at a time. See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Size: 267 lines of S++ against about 2,800 lines of Java, but the scope is not the same.** The four generator classes of the original, with the abstract base class that holds the schedule loop, have 2,784 code lines; they also handle grace, recalculation, charges and the other features that are out of scope here, so this is not a like-for-like ratio and none is claimed. The three small classes that hold the interest and instalment arithmetic and the day-count calculator (`CumulativeDecliningBalanceInterestLoanScheduleGenerator`, `CumulativeFlatInterestLoanScheduleGenerator`, `DefaultPaymentPeriodsInOneYearCalculator`) have 207 code lines, fewer than the 267 of S++, which also contains the due-date and schedule loop. See [`evidence/loc.txt`](evidence/loc.txt).
* The comparison covers the synthetic grid. It is evidence, not a proof of equivalence.

The grid is the full product of three principals, four rates (0 to 24 percent), five numbers of repayments (1 to 36), monthly and 2-weekly repayments, both amortizations, both interest methods, both calculation periods and three day-count conventions.

## Differences in how it is written

* **Significant-digit rounding.** Fineract computes with a `MathContext` of 19 significant digits, which rounds quotients and products to a number of decimals that depends on their size. An S++ decimal has a fixed scale, so `roundSignificant19` rounds by magnitude branches, with a typed local for each scale. All rate, interest and flat computations call it. Without it exact ties differ (6 cases, for example 666.64 / 208 = 3.205). A language-level significant-digit rounding would remove this calculate.
* **No floating point.** S++ has no double. The instalment formula is written as a loop of multiplications in decimal.
* **Dates are a built-in type.** Due dates are `disbursement + n months` or `+ n days`, the leap-year split uses `.dayOfYear` and `.isLeapYear`, and day counts are `(b - a) / 1 day`.
* The schedule rows are pre-allocated by the caller, one per repayment.

```spp
atomic calculate generateDueDates(LoanTerms, ScheduleRow[]) {
    int k = 0;
    for (ScheduleRow row : ScheduleRow[]) {
        k = k + 1;
        row.number = k;
        if (LoanTerms.freq == PeriodFreq.WEEKS) {
            row.startDay = LoanTerms.disbursementDate + (DAYS_PER_WEEK * LoanTerms.repaymentEvery * (k - 1)) days;
            row.dueDay = LoanTerms.disbursementDate + (DAYS_PER_WEEK * LoanTerms.repaymentEvery * k) days;
        } else {
            row.startDay = LoanTerms.disbursementDate + (LoanTerms.repaymentEvery * (k - 1)) months;
            row.dueDay = LoanTerms.disbursementDate + (LoanTerms.repaymentEvery * k) months;
        }
    }
}
```

## How the comparison is built

1. `tools/gen-cases.py > cases/grid.tsv` writes the case grid (a product of the parameters above, no randomness).
2. `tools/build-oracle.sh` downloads the pinned source, resolves its external jars with Gradle, and compiles the closure of the generator classes straight from source with `javac` (Lombok and MapStruct run). No Fineract server, database or Gradle build of the Fineract modules is involved. `oracle/driver/Oracle.java` calls the original `CumulativeDecliningBalanceInterestLoanScheduleGenerator` and `CumulativeFlatInterestLoanScheduleGenerator` with Mockito stubs for the repository, and prints the schedule rows. `tools/run-oracle.sh` writes `expected/grid.tsv`; regenerating it gives a byte-identical file.
3. `tools/build-spp.sh` generates Java from `spp/` with the S++ Community CLI and compiles it. `tools/fineract_cases.py` turns the grid into service requests and expected values (dates as ISO text, one pre-allocated row per repayment).
4. `tools/difftest.py` runs every request through the generated `generateSchedule` scenario and compares each field.

The first drafts of the calculates came from a local code model trained on S++, working from one rule card per Java method; none was accepted as drafted, 5 were edited and 4 were rewritten by the lead model. The S++ was later cleaned to pass the current generator lint: the long period-rate calculate is split in two (`deriveDailyRates`) and the repeated literals 100, 365 and 7 are named constants; the 2,880-case comparison was unchanged.

## Run it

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
