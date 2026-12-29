# CardDemo on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | AWS CardDemo (aws-samples), COBOL (CICS, Db2, IMS), Apache-2.0. 30,175 lines in scope (physical lines). |
| S++ lines | 3,820 physical lines. At b63a5bc, 41 S++ files. Counts exclude adapters and deployment files. |
| Equivalence | CardDemo matched the archived COBOL results on 3,558 generated cases across 44 programs. Of those cases, 3,467 have complete native projections, 13 have partial projections and 78 have none. The separately counted native suite passed 4,404 tests. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Supported operations can use QService hosted push groups. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Conserved value is guaranteed by the language: a quantum transfer cannot create or lose value. |

<!-- facts:end -->

[AWS CardDemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo) is a public COBOL/CICS credit-card sample (Apache-2.0). This directory holds its business rules rewritten in S++, the differential tests that compare them with the original COBOL, and a small web app so you can operate the S++ version yourself.

| What | Where |
| --- | --- |
| S++ source (41 `.spp` files, shared APP and PHY) | [`spp/`](spp/) |
| Business-rule specifications (one card per program) | [`specs/`](specs/) |
| Live demo app (static page + small Java server over the generated services) | [`web/`](web/) |
| Differential test evidence (3,558 cases, 0 differences) | [`evidence/`](evidence/) |
| Native S++ functional tests (146 `.spptest` files, 4,404 tests, all pass) | [`tests/`](tests/) |
| GnuCOBOL oracle harness (compiler shims, entry patches, fixtures, comparison drivers) | [`oracle/`](oracle/), [`tools/`](tools/) |
| Report on method, scope and results | [`REPORT.md`](REPORT.md) |
| One-page narrative with before/after snippets | [`DEMO.md`](DEMO.md) |

The original COBOL is not copied into this repository. It is fetched from the upstream project at the pinned commit `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e`. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE) (Apache-2.0) for attribution.

## Results

**Summary:** 44 programs are converted. The original inventory contains 30,175 lines of COBOL, plus 10,467 lines in the 59 copybooks the programs use (system copybooks such as DFHAID, SQLCA and the MQ copybooks are not in the upstream repository and are not counted). At b63a5bc the S++ directory contains 41 files with 3,820 physical lines, blank lines and comments included; adapters and deployment files are excluded.

* 44 programs are translated, each with a difftest suite: 12 core batch programs, the online flows (including four Db2 programs), the IMS authorization flows (COPAUA0C, COPAUS0C, COPAUS1C) and the IMS batch utilities (PAUDBUNL, DBUNLDGS, PAUDBLOD, CBPAUP0C). The line counts above and in `REPORT.md` cover all 44, per program.
* **3,558 differential cases, 0 differences.** Each case runs the original COBOL program under GnuCOBOL 3.1.2 (IBM dialect, Berkeley DB indexed files; OCESQL and PostgreSQL for the Db2 programs) and the generated S++ service on the same synthetic input, and compares response records, file after-images, COMMAREA bytes, exit status and abend class. Per-case SHA-256 digests are in `evidence/*-difftest.json`.
* **4,404 native `.spptest` tests pass** (0 failures, 0 skips, 146 files). The suites are exported from the archived differential runs and executed by the stock Basic `spp test --functional` command. Expected values that go beyond the business outputs (intermediate typed facts) are S++ snapshots; they are gated by the archived oracle fingerprints of the enclosing business output. See [`evidence/spptest.md`](evidence/spptest.md).
* S++ is much shorter than the COBOL it replaces for the same behaviour, see the table in [`REPORT.md`](REPORT.md). Source defects are preserved on purpose (for example the end-of-file re-count in the daily transaction report) and documented per program.

## How the live demo is built

The demo runs the S++ services only. There is no COBOL runtime in it.

1. The Basic CLI generates Java from `spp/` (`generate --source spp --environment testing`).
2. `web/java/Ops.java` plays the role of the CICS terminal and the keyed files around the services: it validates field *shape* (numeric, width, date format), prepares the facts a scenario needs and applies the results to the visitor's data. Every business decision (validation order, outcome, identifiers, amounts, paging, quantum transfer) is taken by the generated S++ scenarios, whose request and response are shown next to each operation. The same split is used by the differential harness in `tools/` (Python adapters around the same scenarios).
3. Each visitor gets a private in-memory copy of the synthetic seed data; it is loaded into an embedded H2 database for each call and read back, so the "rows changed" panel is a real before/after of the tables.
4. `web/DemoServer` serves the static page and a JSON API on `127.0.0.1` only, under a configurable base path (default `/demo/carddemo`), and is meant to sit behind a reverse proxy. Limits: 4 KB request bodies, 200 characters per field, 30 requests burst and 5 per second per client address, 2,000 operations and 30 minutes idle per session, 300 sessions, all sessions cleared every 6 hours. Requests never touch the file system: static files, source listings and the build-time source allowlist come from classpath resources.

Build (needs Git, Python 3.9 or newer, JDK 25, a Basic CLI jar that supports APP range queries, its dependency cache and a checkout of the pinned upstream):

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/dependency-cache        # h2, mybatis, jakarta, swagger-annotations, jackson-databind-nullable
export UPSTREAM_DIR=/path/to/aws-mainframe-modernization-carddemo   # at the pinned commit
web/build-demo.sh out/carddemo
PORT=18101 DEMO_BASE=/demo/carddemo out/carddemo/start.sh
```

Open `http://127.0.0.1:18101/demo/carddemo/`. Demo users: `USER0001` / `PASSWORD` (regular), `ADMIN001` / `PASSWORD` (administrator). Seed accounts are `00000000001` to `00000000005`, cards `4000000000001000` to `4000000000001007`. Keys must be entered at full width, as on the 3270 screens.

The Source tab shows the complete COBOL and S++ files for each operation. It opens the COBOL pane at the first highlighted business range. S++ declaration links jump to the corresponding COBOL paragraphs. COPY and SQL INCLUDE open a listing, literal calls to packaged programs open their program listings, and PERFORM jumps to the paragraph in its defining source.

The build reads the pinned Git objects and packages the ten COBOL programs, their published literal callees, referenced copybooks and SQL includes, and the upstream `LICENSE` and `NOTICE`. The additional line count includes every occurrence of a packaged include. The CICS system copybooks `DFHAID` and `DFHBMSCA` and the Db2 system include `SQLCA` have explanation pages because the upstream repository does not ship their sources.

## Reproducing the differential results

Needs Linux x86-64, Python 3, Git, JDK 25, GnuCOBOL with the Berkeley DB backend, and a Basic CLI that supports source transaction bounds.

```bash
export JAVA_HOME=/path/to/jdk-25
export CARDEMO_SDK_M2=/path/to/sdk-maven-cache
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar

tools/setup-oracle.sh                      # clones the pinned upstream, builds the GnuCOBOL oracle
tools/build-spp.sh                         # generates and compiles the S++ candidate
mkdir -p .pilot-scratch/results
for program in CBTRN02C CBACT04C COSGN00C COBIL00C COTRN02C; do   # any program listed in tests/programs.json
    python3 tools/difftest.py "$program" ".pilot-scratch/results/$program.json" || exit
done
```

`--case NAME` replays a single case. The Db2 programs (COTRTLIC, COTRTUPC, COPAUS2C) need Open COBOL ESQL 1.4.0 and PostgreSQL 14; see `tools/probe-db2.sh` and `tools/difftest-db2.sh`. The native suites run with `tools/run-spptest.sh tests/spptest` (see [`tests/README.md`](tests/README.md)). `.pilot-scratch/` is a disposable work directory.

## Limits, stated honestly

* The differential result covers the synthetic fixtures in `tools/cases.py` and the behaviours listed in the report. It is evidence, not a proof of equivalence, and z/OS-specific behaviour (BDW/RDW records, real CICS, IMS) is out of scope.
* The IMS programs run against a small in-repo DL/I call shim (`oracle/CBLTDLI.c` and the Java runtime in `oracle/java`), not a real IMS runtime.
* The live demo covers sign-on, account view, card list/view/update, transaction list/view/add, bill payment and transaction-type browse. Report submission, user administration and the batch jobs are covered by the differential and `.spptest` suites but have no page.
* The S++ toolchain (Basic CLI) is not part of this repository.
