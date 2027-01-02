# IBM GENAPP on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | IBM CICS General Insurance Application (GENAPP), COBOL (CICS, Db2, VSAM), EPL-2.0. 8,982 lines in scope (physical lines). |
| S++ lines | 781 physical lines. At b63a5bc, 33 S++ files. Counts exclude adapters and deployment files. Includes 70 shared lines. |
| Equivalence | 31 programs, 714 cases and four 8-step lifecycles. 746 operations compared with a Java translation of the COBOL in a simulated CICS/Db2 environment; 0 differences on these fixtures. 842 native S++ tests pass. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Business rules written once in S++. |

<!-- facts:end -->

[IBM CICS GENAPP](https://github.com/cicsdev/cics-genapp) is a public COBOL/CICS/Db2 insurance sample (EPL-2.0). This directory holds the business rules of 31 of its programs rewritten in S++, the results of comparisons with a Java translation of the COBOL in a simulated CICS/Db2 environment, and a small web app so you can operate the S++ version yourself.

| What | Where |
| --- | --- |
| S++ source (31 program files plus shared `entry.spp`, `store.spp`, one APP declaration) | [`spp/`](spp/) |
| Business-rule specification cards (one per program) | [`specs/`](specs/) |
| Front-end message resources and queue/counter configuration (APP side) | [`app/`](app/) |
| Differential results (714 cases and four 8-step lifecycles, 746 operations, 0 differences) | [`evidence/`](evidence/) |
| Native S++ functional tests (34 `.spptest` files, 842 tests, all pass) | [`tests/`](tests/) |
| Java adapters and harness that bind the services to the fixed COMMAREA, H2 and simulated VSAM | [`runner/`](runner/) |
| H2 schema derived from the upstream Db2 JCL | [`oracle/schema.sql`](oracle/schema.sql) |
| Live demo app (static page and small Java server over the generated services) | [`web/`](web/) |

The original COBOL is not copied into this repository. The demo build packages it from the upstream project at the pinned commit `f6f3f4b2580d31b7d8dcc31ce3e3676f4cceaaaa`. GENAPP is licensed under the Eclipse Public License 2.0, and so is this translation. See [`NOTICE`](NOTICE) and [`LICENSE`](LICENSE).

## Results

**Summary:** 31 COBOL programs (8,982 physical lines in the pinned tree: 500 CICS commands and 56 SQL statements) became 33 S++ files (31 programs plus the shared `entry.spp` and `store.spp`). At b63a5bc those files contain 781 physical lines, including 70 shared lines; adapters and deployment files are excluded. The Source tab and the Conversion summary tab of the demo compute the split per program from the packaged files.

* **746 operations compared with a Java translation of the COBOL in a simulated CICS/Db2 environment; 0 differences on these fixtures.** The fixtures cover 714 independent cases plus four 8-step lifecycles (motor, endowment, house, commercial). For each operation, the Java translation and the generated S++ service receive the same synthetic input. The comparison covers the complete COMMAREA, the abend code and the contents of the business tables and VSAM mirror tables. The result files are in `evidence/`.
* Source behaviour is preserved on purpose, for example stale-revision handling in the motor update and empty front-end messages after some failed adds. They are documented in the evidence.
* **842 native `.spptest` tests pass** (0 failures, 0 skips, 34 files). They are exported from the archived differential runs, gated by the archived fingerprints, and executed by the stock Basic `spp test --functional` command. See [`evidence/spptest.md`](evidence/spptest.md).
* The comparison covers the synthetic fixtures. It is evidence, not a proof of equivalence. CICS screens, EBCDIC bytes, production Db2 locking and performance are out of scope.
* The COBOL-to-Java oracle toolchain and the case generator are not part of this repository.

## What the live demo covers

Customer: add, inquire, update (GENAPP has no customer delete). Motor, endowment and house policies: add, inquire, update, delete. Commercial policies: add, inquire, delete (the commercial menu has no update in the conversion). Each operation runs the headless front end (`LGTESTC1`, `LGTESTP1` to `LGTESTP4`), which calls the converted business, Db2 and VSAM programs.

The Source tab shows the original COBOL beside the S++ for every program involved in the operation. The other tabs show the S++ scenario requests and responses of the last operation, the database rows it changed and your current data, and the conversion summary (COBOL lines against S++ business lines, APP/PHY separately).

## How the live demo is built

The demo runs the S++ services only. There is no COBOL runtime in it.

1. The Basic CLI generates Java from `spp/` (`generate --source spp --environment testing`).
2. `web/java/Ops.java` plays the role of the CICS terminal. It checks field shape (width, digits), fills the menu map of the headless front end and runs it. `runner/DemoBridge.java` and the other classes in `runner/` bind the generated services to the fixed COMMAREA and H2. Every business decision (menu action, entry checks, return code, message, rollback) is taken by the generated S++ scenarios, whose request and response are shown with each operation.
3. Each visitor gets a private in-memory H2 database with two synthetic customers, created by the real customer-add transaction. The "rows changed" panel is a real before/after of the tables.
4. `web/java/DemoServer.java` serves the static page and a JSON API on `127.0.0.1` only, under a configurable base path (default `/demo/genapp`), and is meant to sit behind a reverse proxy. Limits: 4 KB request bodies, 200 characters per field, 30 requests burst and 5 per second per client address, 2,000 operations and 30 minutes idle per session, 300 sessions, all sessions cleared every 6 hours. Requests never touch the file system: static files and source listings come from classpath resources.

`runner/` is a copy of the pilot harness with three small changes for the web demo: `CandidateRunner.run` and its scenario runner are package-visible, and `ScenarioRunner` records each scenario call for the request/response tab.

Build (needs Git, Python 3.9 or newer, JDK 25, a Basic CLI jar, its dependency cache and a checkout of the pinned upstream):

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/dependency-cache        # h2, mybatis, jakarta, swagger-annotations, jackson-databind-nullable
export UPSTREAM_DIR=/path/to/cics-genapp       # contains the pinned commit
web/build-demo.sh out/genapp
PORT=18103 DEMO_BASE=/demo/genapp out/genapp/start.sh
```

Open `http://127.0.0.1:18103/demo/genapp/`. Sample customers are `0001000001` and `0001000002`. Dates are `yyyy-mm-dd`. A policy needs an existing customer number; keys returned by an add are filled into the next form.

## Limits, stated honestly

* The result covers the synthetic fixtures and the behaviours listed in `evidence/`. Real CICS terminals, production Db2 and z/OS specifics are out of scope.
* The demo covers the customer menu and the four policy menus. The batch-style utility programs (statistics, set-up, diagnostic queue, statistics refresh) and the VSAM lookup programs are converted and compared but have no page.
* The S++ toolchain (Basic CLI) and the COBOL-to-Java oracle toolchain are not part of this repository.
