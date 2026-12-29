# S++ performance and test data

Comparison summaries and GC settings behind the public page <https://servpp.com/performance/>. Everything here was

produced by the S++ project and is published under the MIT licence of this repository, except where
a file says otherwise (`verification/genapp-programs.csv` is derived from the GENAPP comparison and is under the Eclipse Public License 2.0, see `NOTICE-third-party.md`). Third-party projects named below are credited in `NOTICE-third-party.md`.

Single-market matching used AWS c8a.2xlarge, AMD EPYC 9R45, 8 vCPUs, Temurin JDK 25 on Linux. Independent markets and the separate in-memory transfer microbenchmark used AWS c8a.8xlarge, AMD EPYC 9R45, 32 vCPUs, Temurin JDK 25 on Linux. The historical remote experiment used a custom TCP harness on AWS c8a.4xlarge and c8a.8xlarge servers with AMD EPYC 9R45, 16 or 32 vCPUs, Temurin JDK 25, a 20 GB heap and a separate c6a.4xlarge client host. See the performance page for the workloads and `gc-deployment-advice.md` for JVM settings.

What is **not** here: the benchmark workload itself (a generated order trace),
the proprietary QService edition source, customer material and any private systems.

## verification/

| File | Content |
| --- | --- |
| `carddemo-programs.csv` | AWS CardDemo (COBOL): per program, differential cases against the COBOL original (0 differences) and native `.spptest` results. |
| `genapp-programs.csv` | IBM CICS GENAPP: per program and per 8-step lifecycle, compared operations against the original (0 differences). |
| `opex-checkpoints.csv` | S++ Exchange translation, release 26.12: replay checkpoints per suite run (82 runs) against the pinned original, split into exact, classified departure and differ. Regenerated from the release logs with `tally.py --json` (OPEX2SPP tag `opex2spp-26.12`). |
| `opex-coverage-summary.json` | The one coverage figure we publish for S++ Exchange (REST endpoints verified directly against the original), its denominator rule and the checkpoint total. |
| `oss-slices.csv` | Eleven open-source slices converted to S++: upstream, licence, pinned commit, scope, cases, compared fields and differences. |
| `oss/*-difftest-summary.txt` | Recorded comparison results for each slice, including classified departures where applicable. |

CardDemo and GENAPP: the per-case reports (`*-difftest.json`), the `.spptest` suites and the commands to
re-run them are in the public examples repository under `demos/carddemo` and `demos/genapp` (see the
`README.md` in each). The COBOL side is run with GnuCOBOL (CardDemo) and Java produced by our
conversion toolkit (GENAPP; part of conversion projects, not published), and the original source is fetched from upstream.

S++ Exchange: the translation workspace and its PostgreSQL oracle harness are not yet public. The 32 trading
scenarios and their stored traces are in `demos/opex-exchange/`. Classified departures are listed on the
page and in `opex-checkpoints.csv`.

OSS slices: the converted S++, the oracle drivers and the recorded evidence of each slice are in the public examples repository under `demos/` (`fineract`, `killbill`, `formance`, `eshop`, `ofbiz-bom`, `solidus`, `hyperswitch`, `cbox-tax`, `kamra-pms`, `loyaltyos`, `claimpilot`). The oracle in each slice runs the upstream project at the pinned commit, which is fetched, not stored; the files here summarize the recorded comparisons.

### Terms

* **Comparison unit**: one input compared between the original system and the S++ conversion. For eShop the unit is a step within a sequence.
* **Field compared**: one named output value (a posting, a balance, a row column, an error code) compared.
* **Exact**: both sides agree, including defects of the original that the conversion reproduces on purpose.
* **Classified departure**: the S++ output differs from the original on purpose, each with a named reason (for example the original crashes, or loses information). Never silently counted as a pass.
* **Differ**: an unexplained difference. All published tables have 0.
