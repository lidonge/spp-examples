# S++ performance and test data

Raw and summary data behind the public page <https://servpp.com/performance/>. Everything here was
produced by the S++ project and is published under the MIT licence of this repository, except where
a file says otherwise (`verification/genapp-programs.csv` is derived from the GENAPP comparison and is under the Eclipse Public License 2.0, see `NOTICE-third-party.md`). Third-party projects named below are credited in `NOTICE-third-party.md`.

Every performance number was measured on: **2x AMD EPYC 7571 (Zen 1, 2018, 2.2 GHz max), 128 threads,
128 GB RAM, JDK 25 (Temurin 25.0.5.1), Linux 6.8**. The numbers come from fully generated code
(S++ business code + APP configuration + compiler-generated services); there is no hand-written server
code. The "hand-written floor" files are measurement baselines, never product code.

The server was shared with other jobs while the benchmarks ran, so every result carries noise. The
files list every individual pass and run so you can see the spread.

What is **not** here: the benchmark workload itself (a generated order trace; only its SHA-256 is given),
the proprietary QService edition source, customer material and any private systems.

## performance/

| File | Content |
| --- | --- |
| `performance-summary.json` | Medians and ranges computed from the CSV files, with the selection rule for each path, the workload checksum and the pinning. Start here. |
| `opex-generated-raw-passes.csv` | Generated raw path, one thread, 23,266 commands. 6 runs x 10 passes. Rows with `segment=all` are the whole workload; other segments split it by command kind (cancel, no fill, one fill, ...). Columns: average, p50 and p99 microseconds per command, commands per second, bytes allocated per command, and the per-stage average. |
| `opex-hosted-direct-runs.csv` | Hosted direct path (same process, no network), 1 caller, one single-market book of 19,427 limit orders. One row per run (the test itself takes the median of 9 passes). |
| `opex-coordinator-passes.csv` | Signed-publish hosted push through the coordinator layer (encoding, envelope, dispatch, decoding, execution, reply, vote), 1 caller, 1 replica. 6 runs x 10 passes, with every stage in microseconds. |
| `opex-hand-written-coordinator-floor.csv` | Four passes of a hand-written single-thread program that does the same coordinator work, used only as a lower bound. |
| `extract-perf-csv.py` | Rebuilds the three raw-log CSV files from the benchmark logs (`python3 extract-perf-csv.py LOG_DIR OUT_DIR`). |

### How the summary is chosen

Each path was run in 6 independent JVMs, each with 8 warm-up passes. For the raw path the
5th-fastest of 10 measured passes (by wall time) is taken from each JVM, then the median of the six
rows is reported. For the coordinator path the 6th-fastest of 10 is taken. Hosted direct runs report
one row per JVM. Ranges are the minimum and maximum over the six JVMs. Pinning: `taskset -c 4-7,68-71`,
`-XX:ActiveProcessorCount=8` (raw, hosted) or 4 (coordinator); heap 1 GB (raw, hosted) or 768 MB
(coordinator).

### Reproduce

The benchmark harness lives in the QService repository, which is not part of the open-source release.
The commands are listed so the method can be audited; evaluators can ask us to run or witness them.

```sh
# generate the order-book services from the S++ source and compile the push class
bench.sh gen
# raw path, one thread
mvn -o -pl :core -am -Dtest='OpexV011PushedReplayTest#benchmarkGeneratedRawWithoutReplay' \
    -Dopex.v011.r4.passes=10 -Dopex.v011.r4.warmup=8 ...
# hosted direct path, one caller
mvn -o -pl :core -am -Dtest=OpexSingleMarketThroughputTest -Dv011z.threads=1 \
    -Dv011z.warmup=8 -Dv011z.passes=9 ...
# coordinator layer
R4_PUSH_LAYER=COORDINATOR R4_PUSH_PASSES=10 R4_PUSH_WARMUP=8 \
    taskset -c 4-7,68-71 scripts/verify-opex-v011-push.sh BASIC_CHECKOUT slice1/cases MAVEN_REPO r4.tsv
```

Measured on the main branches of spp-basic at `8125517` and QService at `fb08da6a` (raw and hosted
paths: spp-basic `3a90356`, QService `d5c0214c`), 2026-12-06 and 2026-12-07.
The business S++ and APP files were identical in every run and were not edited for speed.

## verification/

| File | Content |
| --- | --- |
| `carddemo-programs.csv` | AWS CardDemo (COBOL): per program, differential cases against the COBOL original (0 differences) and native `.spptest` results. |
| `genapp-programs.csv` | IBM CICS GENAPP: per program and per 8-step lifecycle, compared operations against the original (0 differences). |
| `opex-checkpoints.csv` | OPEX exchange translation, release 26.12: replay checkpoints per suite run (82 runs) against the pinned original, split into exact, classified departure and differ. Regenerated from the release logs with `tally.py --json` (OPEX2SPP tag `opex2spp-26.12`). |
| `opex-coverage-summary.json` | The one coverage figure we publish for OPEX (REST endpoints verified directly against the original), its denominator rule and the checkpoint total. |
| `oss-slices.csv` | Eleven open-source slices converted to S++: upstream, licence, pinned commit, scope, cases, compared fields and differences. |
| `oss/*-difftest-summary.txt` | The result line(s) printed by the difftest runner for each slice, unedited. |

CardDemo and GENAPP: the per-case reports (`*-difftest.json`), the `.spptest` suites and the commands to
re-run them are in the public examples repository under `demos/carddemo` and `demos/genapp` (see the
`README.md` in each). The COBOL side is run with GnuCOBOL (CardDemo) and Java produced by our
conversion toolkit (GENAPP; part of conversion projects, not published), and the original source is fetched from upstream.

OPEX: the translation workspace and its PostgreSQL oracle harness are not yet public. The 32 trading
scenarios and their stored traces are in `demos/opex-exchange/`. Classified departures are listed on the
page and in `opex-checkpoints.csv`.

OSS slices: the converted S++, the oracle drivers and the recorded evidence of each slice are in the public examples repository under `demos/` (`fineract`, `killbill`, `formance`, `eshop`, `ofbiz-bom`, `solidus`, `hyperswitch`, `cbox-tax`, `kamra-pms`, `loyaltyos`, `claimpilot`). The oracle in each slice runs the upstream project at the pinned commit, which is fetched, not stored; the result files here are the runner output.

### Terms

* **Case**: one input compared between the original system and the S++ conversion.
* **Field compared**: one named output value (a posting, a balance, a row column, an error code) compared.
* **Exact**: both sides agree, including defects of the original that the conversion reproduces on purpose.
* **Classified departure**: the S++ output differs from the original on purpose, each with a named reason (for example the original crashes, or loses information). Never silently counted as a pass.
* **Differ**: an unexplained difference. All published tables have 0.
