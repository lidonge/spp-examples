# Appendix H — Emit Targets, APP Keys and Implementation Bindings (Release 26.12 "Altair")

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

This appendix collects the technical choices that change how a domain runs without changing what it means. Business SPP never changes for them. They are made in three places: the build target on the command line, APP keys and bindings, and PHY facilities. One rule governs all of them: **the compiler has no hidden switches**. It applies no optimisation that APP did not select. If you leave a key out, the generated output is byte-identical to the output of a source that never mentioned the key.

## H1 Choosing an Emit Target

The compiler reads one business source and emits one of three things (Chapter 22). The choice follows what you need to own afterwards.

|You need|Choose|Command|
|---|---|---|
|The full S++ runtime: several domains in one application, role performers, hosted services, the native test runner, every APP feature|Native (S++ Community)|`mvn` build of the generated sources, or `spp build` without `--target`|
|A standalone Java project that maintainers can extend in Spring and MyBatis, with no S++ runtime library|`spring-mybatis`|`spp build --target spring-mybatis --source src/main/spp --out target/spring-app --group-id com.example --package com.example.shop`|
|A standalone Node 22 project on PostgreSQL 16, with no S++ runtime|`ts-nest`|`spp build --target ts-nest --source src/main/spp --tests src/test/spp --out target/nest`|
|Several processes, distributed transactions or QService|S++ Enterprise (any target)|PHY chooses the technology; asking a target for it without Enterprise fails with `SPRING_TARGET_ENTERPRISE_REQUIRED` or `TS_TARGET_ENTERPRISE_REQUIRED`|

Rules that hold for every target:

- The target lowers each construct independently (a `check`, a `calculate`, a role projection, a date or decimal operation). It never reinterprets the business meaning.
- A construct a target cannot yet express is a build error that names it. A half-translated project is never published.
- In S++ Community, Spring and TypeScript run in one process with LOCAL transactions on one database; S++ Enterprise adds SAGA with the unified QService store for Spring (see H9). A quantum update becomes one local database transaction: rows are locked in a fixed order, the final balance of each position is checked against its bounds, and the writes and the transfer journal are committed together.
- Spring and TypeScript lower only transfers, `if`, `each`, `pick`, blocks and a top-level `check(...)` inside a quantum update. A quantum update that also assigns facts, creates participants, or appends to collections (as an order-matching engine does) is reported by the compiler as `QUANTUM_UPDATE_STATEMENT` (a migration warning by default); these two targets cannot lower it and stop the build with an error that names the statement and the quantum update. Compute those facts in a calculate before or after the update, or use the native target.
- On Spring and TypeScript a foreign key to a composite key gets one column per key part; a quantum leg on a composite-key row names every key part, and the transfer journal uses the same row name as the native runtime; several PHY repositories are accepted when they share the one JDBC datasource; a stored scalar array is one JSON `TEXT` column.
- A target translates the `.spptest` files, so the same cases run against each backend and compare HTTP status, reply, rejection and database state. The Nest target runs its Vitest suite with four workers so that PostgreSQL schema locks are not exhausted.
- An APP query may use a performer fact or a reference path as its key (`owner.email == search.email`): native, Spring and TypeScript support a local foreign key or a mapped performer key (equality and `in`); an external or independent performer path is supported by the native runtime only, and TypeScript reports `TS_TARGET_UNSUPPORTED` for it. A transfer in a branch that is skipped needs no identity of its players on any target, and on Spring a composite key that is not complete names no row until its transfer executes. Role players with a composite key work on every target, TypeScript included.
- Spring: a MyBatis query mapper named in APP must be under the `--source` directory.
- OpenAPI: `@parameter(tag=...)` regroups operations; derived request bodies are grouped per participant, and `@payload` keeps a flat mapping (Chapter 22). A scenario may be listed in several `@parameter`/`@payload` blocks, one operation per block (`<scenario>_2`, ...); two blocks with the same method and path are a compile error. Spring and Nest need an explicit `path` and `@payload` request on each further block, and accept explicit routes to scenarios with collection participants (Chapter 22).
- Rules change in the S++ source, never in generated files.

Build the compiler on JDK 25. The Spring target emits Java 21 bytecode by default.

## H2 Where a Technical Choice Lives

|Choice|Layer|Form|
|---|---|---|
|How a collection or row store is implemented|APP|`bind Owner.field implementation "class" { key: "value"; };`|
|How a decimal is stored|APP|`decimal Type.field as long(P,S);`|
|Hosted (QService) optimisation|APP|`hosted.<name> = <value>;`|
|Concurrency control of a table|APP|`concurrency: snapshot;` inside the table|
|PostgreSQL storage parameters of a table|APP|`storage: fillfactor=70, autovacuum_vacuum_threshold=200;` inside the table|
|Which indexes a table has|APP|`index name(a, b);` : exactly the declared indexes, none derived|
|Which environment is built|Command line or property|`--environment name`, or `-Dspp.environment=name`|
|Pooling and statement caches of a JDBC resource|PHY|`config connectionPool = "true";` and similar keys on the backend or repository|

A new optimisation is added as a documented key or an `implementation` binding, never as a switch inside the compiler.

## H3 Implementation Bindings for Collections and Rows

Every collection declared in SPP, such as `BookQueue[] bids ordered by price unique;`, has a default implementation (an ordered FIFO ring). APP can bind it to another class. The results must be identical for valid input.

```spp
domain exchange;
Entity MarketAccount short market {
    String(16) symbol;
    quantum decimal(32,14) cash;
    BookQueue[] bids ordered by price unique;
    BookQueue[] asks ordered by price unique;
    QueueItem[] fresh;
}
Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
    retire when items.length == 0;
}
Role QueueItem {
    long acceptNo;
    quantum decimal(18,10) qty;
}
Entity Position { String code; quantum decimal(32,14) balance; }
```

```app
domain exchange;
decimal Position.balance as long(19,10);
bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind MarketAccount.asks implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind BookQueue.items    implementation "spp.lib.MonotonicFifoRing" { capacity: "64"; };
bind MarketAccount.fresh : ring;
bind Position rows implementation "spp.lib.LongColumnStore" { columns: "balance"; capacity: "4096"; };
```

- `implementation` names a class with a public no-argument constructor that implements `spp.lib.SppCollection<E>`. The block `{ key: "value"; }` goes to the class uninterpreted.
- `bind MarketAccount.fresh : ring;` selects the default ring without generating a collection interface.
- A collection bound with `implementation` gets a generated Java interface named `<Owner><Field>Collection` that carries the binding. A hand-written class may implement it.
- The system library `spp.lib` holds `MonotonicFifoRing` (the order key only grows, every insert is an append, a lower key fails with `SPP_COLLECTION_NOT_MONOTONIC`), `SteppedOrderedMap` (a unique decimal key on a grid is addressed directly, any other key goes to a sorted fallback, so it is correct for any keys) and `LongColumnStore` (fixed-capacity 64-bit fields with reusable row positions).
- A ladder (`SteppedOrderedMap`) holding queues (`MonotonicFifoRing`) lets the hosted lane store the book as per-level rings of record words. Size the heap for each executor’s active levels and queue capacities. Each replica has its own rings. The ladder’s `slots` sets the initial price directory and the queue’s `capacity` sets the initial slots per level ring. The compiler chooses by capability, never by class name or business field name. All bound ladders share `step`, `low` and `slots`; the queue takes `capacity` and the layout hints `layoutCold`, `layoutColdArrays`, `layoutOrderIndex`, `layoutOrderIndexCapacity` and `layoutRingGrowth`.
- `bind Type rows implementation ...` binds the row store of a participant. Each column must be a scalar quantum decimal with explicit 64-bit storage. A full store fails with `PUSH_ROW_COLUMNS_FULL`.
- [Appendix I](i-sinking-and-implementation.md) shows how to write your own collection or row-store class, test it against the default and bind it, with S++ Exchange as the worked example.

## H4 Decimal Storage

`decimal Type.field, Type.other as long(P,S);` stores each named field in one 64-bit word at scale `S` (`P` at most 18, or 19 for the full signed range). Moves between two such fields use one word update per side. Omitted, the field keeps its declared representation. The default for all decimals of a domain can be declared with `decimal default (32,14) as long128;`, with narrower overrides such as `decimal (18,10) as long;`. The 64-bit declaration is the base for columnar rows and static-book slots.

## H5 Hosted Keys

On QService main after 26.12.1, check `error.code` even when the hosted push response has HTTP status 200. If it carries `IDEMPOTENCY_IN_DOUBT`, resend with the same request key. If it carries `HOSTED_STALE_GENERATION`, resend that same key to the new primary. The envelope includes the original `key`.

A hosted setting is one line in APP: `hosted.` followed by a dotted name, `=`, a value and `;`. An unknown key under the prefix is a generation error. The supported keys are:

|Key|Values (default first)|Effect|
|---|---|---|
|`hosted.reports`|`rows`, `tuples`|Report rows are written as fixed tuples in per-round buffers|
|`hosted.reports.async`|`false`, `true`|A report thread encodes replies from committed outputs|
|`hosted.lanes.fused`|`false`, `true`|The round reads only the lane participants it needs|
|`hosted.calls.typed`|`true`, `false`|Typed lane entry per service|
|`hosted.entry.cells`|`Type.field, ...` (empty)|Folded per-caller cells for clearing fields|
|`hosted.matcher.idle`|`spinThenPark`, `spin`|Matcher thread idling; scheduling only|
|`hosted.rollback`|`journal`, `reverse`|Rollback by reverse transfer on the typed matching path|
|`hosted.reconcile.fresh`|`array`, `single`|One hidden slot instead of the unordered fresh array|
|`hosted.atomic.typedTransfers`|`false`, `true`|Typed code for 64-bit quantum moves on the matching thread|
|`hosted.atomic.coalesceCredits`|`false`, `true`|Sums the deferred credits of one command per row and field; needs `typedTransfers`|

Since hosted interface version 2 the space holds every quantum value, and each quantum move is one transfer by ordinal. `hosted.atomic.typedTransfers`, `hosted.atomic.coalesceCredits`, `hosted.entry.cells`, the quantum half of `hosted.rollback = reverse`, quantum columns of a row binding and static-book slot words for quantum fields are still read and their preconditions checked, but they no longer change quantum code: each one that is set warns `PUSH_APP_KEY_NO_EFFECT` at generation. Remeasure any tuning that depended on them.

Each key has preconditions (for example, lanes need the typed static book) and a semantic guarantee: the same results, replies and committed state as without the key. Some keys measured no gain on the measured hardware and are kept off by default. The former `hosted.book.*` and `hosted.rows.*` keys no longer exist; the geometry now comes from the bindings in H3 and an explicit old key is a compile error.

Hosted pushdown is a QService (S++ Enterprise) feature. S++ Community runs the same services through its general translation with the same semantics.

### Placing the matcher and its ingress lanes

Lanes (`hosted.lanes.capacity`) and the matcher are threads, and where the operating system runs them matters on machines whose last-level cache (L3) is split into groups of cores. AMD EPYC and Ryzen server parts are the common case. On the Zen 5 server parts we tested, one L3 group has 8 cores.

- **Keep the matcher thread and its ingress lanes in one L3 group.** An order that a lane wrote is read by the matcher straight from the shared cache. When a lane runs in another group, every order crosses between caches and the matcher's cost per order rises.
- **Do not add lanes beyond what the group holds.** One lane already accepts orders much faster than one matcher can finish them, so a handful of lanes is enough: about 6 on a Zen 5 group of 8 cores, which leaves room for the matcher, the report thread and the log hand-off thread. More lanes raise how fast orders are accepted but not how many are completed, and once a lane no longer fits in the matcher's group, completed throughput falls.
- **Pin the process to one group.** Restrict the QService process to the cores of one L3 group (for example with `taskset -c` or a systemd `CPUAffinity=` setting, or by sizing a container to that group). Check the group layout with `lscpu -e=CPU,CORE,CACHE` or `lstopo`.
- **Machines with one L3 for all cores** (a single shared last-level cache) have no other group to fall into, so this rule does not apply; measure before choosing the lane count.

Configure `hosted.lanes.capacity` (the per-lane capacity, with zero disabling lanes) and `hosted.lanes.round` (whether a round processes typed lane records in place) in the QService deployment. CPU placement changes scheduling. The S++ rules and the committed results stay the same.

## H6 Table and Scenario Keys

```app
tables entities {
    table CARD_ACCOUNT_MASTER(CardAccountUpdateRow) {
        concurrency: snapshot;
        primarykey(CardAccountUpdateRow.id);
    }
}
```

By default every APP-mapped table carries a version column `spp_version` and a write is one versioned `UPDATE`; zero rows gives `PERSISTENCE_VERSION_CONFLICT`. `concurrency: snapshot` compares a snapshot image of the row instead, so a write by another system that does not touch a version column is still detected. Use it only for tables that other systems also write; it costs four more statements per written row. Spring keeps its revision column and TypeScript uses `spp_version` (or PostgreSQL's `xmin` for snapshot tables).

Optimistic retry is set in APP: `@optimisticRetry(retries="3") { }` gives the number of replays after the initial attempt (three by default, zero disables replay). A step is replayed after `PERSISTENCE_VERSION_CONFLICT`, and a step that ends at a quantum transfer also after that transfer's `QUANTUM_BOUND_REJECTED`. `@rejectionStatus(PERSISTENCE_VERSION_CONFLICT="409") { }` maps the technical error returned when the budget is used up. This works on the native, Spring MyBatis and TypeScript Nest targets.

There is no scenario-path key. The compiler generates the code path of every scenario and every declared LOCAL transaction directly from the SPP source, with APP and PHY as inputs. No generic body, reflection or proxy path exists at run time to fall back on, and no switch brings one back. Changing APP changes the generated code, so regenerate after a change. A transaction form the compiler cannot generate is a generation error (`NGR_TRANSACTION_FORM_UNSUPPORTED`), not a slower path. The retired `scenarioPath` key is no longer read.

### Indexes and storage parameters

The compiler creates exactly the indexes the APP declares, plus the primary key and the unique indexes you declare. It never adds an index per column of a composite index: `index bookPrice(Order.side, Order.live, Order.price);` is one three-column index. An anonymous `index(Order.price);` is one index named from its columns. If a query needs an index, declare it; a column that is not the leading column of any declared index is not indexed.

`storage:` sets PostgreSQL table storage parameters; the compiler emits one `ALTER TABLE ... SET (...)` after the table is created. Other databases ignore the key, and the compiler notes this (`APP_TABLE_STORAGE_POSTGRES_ONLY`).

```app
tables entities {
    table BOOK_ORDERS(Order) {
        primarykey(Order.seq);
        index bookPrice(Order.side, Order.live, Order.price);
        storage: fillfactor=70, autovacuum_vacuum_scale_factor=0, autovacuum_vacuum_threshold=200,
            autovacuum_analyze_scale_factor=0, autovacuum_analyze_threshold=200;
    }
}
```

|Parameter|Value|
|---|---|
|`fillfactor`|integer 10 to 100 (leave room on a page so that updates stay on it)|
|`autovacuum_enabled`|`true` or `false`|
|`autovacuum_vacuum_threshold`, `autovacuum_analyze_threshold`|integer, 0 or more|
|`autovacuum_vacuum_insert_threshold`|integer, -1 or more|
|`autovacuum_vacuum_scale_factor`, `autovacuum_vacuum_insert_scale_factor`, `autovacuum_analyze_scale_factor`|decimal, 0 to 100|
|`autovacuum_vacuum_cost_delay`|decimal, -1 to 100|
|`autovacuum_vacuum_cost_limit`|integer, -1 to 10000|

Any other name, a value outside its range, or a second `storage:` in one table is a compile error (`APP_TABLE_STORAGE_UNKNOWN`, `APP_TABLE_STORAGE_VALUE`, `APP_TABLE_STORAGE_DUPLICATE`). A table that is updated at a high rate (an order book, a quantum value table) benefits from a lower `fillfactor` and from autovacuum and autoanalyze thresholds that do not grow with the table: with the default scale factors a small, hot table is vacuumed and analysed late, and the planner works from stale statistics in the meantime.

The quantum store tables are named in the PHY, so their parameters are PHY keys of the `quantumStore` block, with the same names and checks: `config journalTableStorage = "autovacuum_vacuum_scale_factor=0,autovacuum_vacuum_threshold=200";` and `config valueTableStorage = "fillfactor=70,autovacuum_vacuum_threshold=200";` (a comma-separated `name=value` list; PostgreSQL only; an invalid entry is the compile error `PHY_QUANTUM_STORAGE_INVALID`).

## H7 Compiler Properties

The compiler reads a `spp.*` system property only if it is listed here.

|Property|Effect|
|---|---|
|`spp.environment`|Selects the deployment environment of APP `environment` blocks (default `develop`); also the option `--environment`|
|`spp.rule.<rule>=warning`|Turns a named migration rule error into a warning|
|`spp.lint.<key>`|Sets a numeric lint threshold of the review lint|
|`spp.lint.strict`|`true` makes lint findings errors|
|`spp.migrate.allLiterals`|The `spp-migrate` tool rewrites every literal, not only the ambiguous ones|

Optimisations are never selected by a property. A guard test fails the build if the compiler reads an unlisted property.

## H8 Community and Enterprise

|Capability|S++ Community|S++ Enterprise|
|---|---|---|
|Compiler, language, all three emit targets|Yes, unrestricted|Same compiler|
|Process model|One process, LOCAL transactions, one database|Several processes and databases|
|Distributed transactions (Seata AT and TCC, DTM TCC, Saga)|Not offered|Open-source engines with generated fences and compensation|
|QService (memory mode or Disk edition, with space coordinator and hosted pushdown)|Not included|Yes|
|Hosted `hosted.*` keys and lane entry|The services run through general translation, same semantics|Yes|

The compiler is never crippled in Community: limits apply only to the distributed and high-performance modules.

## H9 Changes in 27.01

- Stored collection members: the key is unique per array and owner (column `SPP_OWNER`). A member in two arrays needs a global key (`SHARED_MEMBER_GLOBAL_KEY_REQUIRED`). The default member table layout changed, so production data needs a migration.
- Read cache: quantum values are never cached. Native invalidates by table epoch; Spring evicts by written primary key and drops the whole table for an unknown key. A per-process cache can hide rows inserted by another process.
- Nest supports local foreign keys and mapped performer keys (equality and `in`) and composite player keys; external or independent performer paths report `TS_TARGET_UNSUPPORTED`.
- Prefab functions are compiled into typed methods of the generated `<Domain>Prefabs` class; nothing is deployed to a store.
- S++ Enterprise adds SAGA with the unified QService store for Spring (`transactions { mode: SAGA; } quantum { system: UNIFIED_SERVICE; }`), with one application instance per domain for resident collections.

---

[Appendix Contents](README.md) · [Full Book Contents](../README.md) · [Previous](g-language-reference-2612.md) · [Next](i-sinking-and-implementation.md)
