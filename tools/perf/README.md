# Per-demo throughput on PostgreSQL

One representative business scenario per demo, run single-JVM and single-caller against PostgreSQL 16, reported as
operations per second (throughput, not latency). Generated code only: the demo's S++ is read, never changed. No stress test.

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_DIR=/path/to/spp-basic            # built:  mvn -Pbasic install -DskipTests   (installs the SDK into M2)
export M2=$HOME/.m2/repository                 # holds the SDK and org.postgresql:postgresql
export PG_HOST=127.0.0.1 PG_PORT=5432 PG_USER=perf PG_PASSWORD=perf   # a role that may create databases
# or: export PG_DOCKER=<postgres container>  (administration through docker exec psql; with PG_HOST unset the run then connects to the
#     container's own address on Linux, skipping the docker port proxy; set PG_HOST=127.0.0.1 to force the published port)
tools/perf/run-demo-pg.sh list
tools/perf/run-demo-pg.sh carddemo
tools/perf/summarize.py                        # table over perf-results/*
```

Each run creates a fresh database `perf_<demo>`, builds the demo against `BASIC_DIR`, runs a warm-up phase (`WARM_SECS`, default 15, also
sizes the passes) and then `PASSES` (default 5) timed passes of about `PASS_SECS` (default 10) seconds. Results land in
`perf-results/<label>/<demo>.tsv` with a provenance header (toolchain commit, JVM, CPU, PostgreSQL version and
`synchronous_commit`). Run the demos one after another on a quiet host; pin the JVM with `PERF_CPUS` if the host is shared.

| demo | operation (one op =) | what the path touches |
| --- | --- | --- |
| bank-deposit | `depositCash`: one cash deposit (admission, fee, accrual, one quantum posting) | tables and quantum store |
| petstore | one order lifecycle: cart quantity, place, pay, ship, deliver (5 scenario calls) | tables and quantum store |
| carddemo | `postCardTransaction` (CBTRN02C) on one of 10,000 accounts, 8 positions | role tables and quantum store |
| exchange-core | one order entered and the books closed; every second order crosses and trades | order tables and quantum store |
| formance | `postTransaction`: one Numscript transaction of the recorded session grid | journal tables and quantum store |
| killbill, medusa, hyperswitch, solidus, fineract, eshop, ofbiz-bom | one scenario call on the next case of the demo's recorded case grid | no table: pure calculation (the PostgreSQL data source is configured but idle) |

Diagnostics (all off by default; the published numbers use none of them): a `LAT` line per pass gives p50/p99/max operation latency in microseconds and the pass start/end in epoch milliseconds. For exchange-core, `PERF_STMTS=1` prints the per-statement mean of the previous pass from `pg_stat_statements` (create the extension in `template1` first), `PERF_VACUUM=1` runs `VACUUM (ANALYZE)` before each pass outside the timer (this hides what autovacuum timing does to a real deployment: use it to tell database maintenance from other causes), and `PERF_DB_TUNE=dropidx,av,fill` applies, after the generated schema is created, experiments on top of the APP. The exchange-core APP now carries what these used to add (the compiler creates only the declared indexes; `storage:` sets fillfactor and the autovacuum/analyze thresholds of BOOK_ORDERS and, in the PHY, of the two quantum store tables), so a normal run needs none of them.

genapp is not covered: its persistence is hand-written H2-specific Java adapters (`runner/`, Db2 schema in `oracle/schema.sql`), there is no PHY to point at PostgreSQL.

How the database is chosen: the maven demos (bank-deposit, petstore) read their JDBC URL from the system properties their PHY already
declares. The other demos' `.phy` files hard-code an H2 URL; the script copies the source to a scratch folder, points the connection lines at PostgreSQL
and generates from the copy (same technique as spp-basic `scripts/perf/central-store`). The test fixtures of the maven demos are compiled from a scratch copy without
their `enableExampleFaults()` call (fault injection is not wanted in a throughput run). H2 is not on the run classpath of the generated-code demos.

Formance needs the pinned Go Numscript parser to read the recorded sessions: set `NS_ORACLE` to a built `oracle/ns-oracle` (Linux x86-64) or have Go
available for `demos/formance/tools/build-oracle.sh`.

Fixture work is outside the timed region: requests are built in `prepare`, and a timed operation only runs the generated service calls and the scenario-result check (no result JSON, no fixture parsing).

Published numbers must carry the hardware line of `demos/facts.json` (`performance_hardware`) and name the PostgreSQL settings.
