# Chapter 22 — Generation, Physical Resources and Runtime Configuration

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Declarative models must become executable code, interfaces, repositories and resource access. Generation performs this conversion and checks model-implementation contracts. Reading output reveals declarations' effects.

## From Models to Runtime Artifacts

The compiler combines models, calls, role relationships and transaction boundaries with APP/PHY to generate Java models, services, mappings, OpenAPI, DDL and runtime catalogs. Chapter 12 explains the review benefits of deterministic generation.

Maintain rules in source directories and configuration, not generated Java in target: direct edits may be overwritten by the next build.

## Generation and Startup Checks

Generation detects undefined facts, ambiguous binding, illegal calls, unsupported propagation and contradictory resources. Startup checks actual override parameters, environments, identities, provider contracts and readiness.

Resolution does not depend on file names. All domains are validated before any is generated, and APP files are compiled in two passes (tables first), so a provider may sort before or after its consumers, two domains may play each other's roles, and one domain's tables and scope may be split over several APP files. A table or service declared twice is reported with both declaring files.

Static checks do not prove current remote settlement capability, and startup does not replace concurrency or fault tests. Each supplies different evidence.

## Build and Local Demonstration

Run at repository root with the documented JDK 25, Maven and dependencies:

```bash
mvn -pl :petstore-demo -am package -DskipTests -Dspp.environment=develop
SPP_PETSTORE_JDBC_URL='jdbc:h2:file:/tmp/spp-book-petstore' \
  ./demos/petstore/run-demo.sh web
```

The web demo defaults to 8086. This uses an independent experimental database; reusing the path retains old data. Appendix E provides variables and multiprocess commands.

## Interface Declarations in APP and PHY

Interface technology never appears in SPP. A scenario is business behavior; its HTTP method, path, query parameters, wire names and the HTTP status of a business rejection are deployment choices declared in APP:

```app
@parameter(path="{id}/Deposit/Initiate", method="POST")
@payload(request  = "order.facilityId=path.id, order.amount=body.Deposit.Amount",
         response = "Reference=deposit.depositId, Deposit.Amount=deposit.amount")
{ initiateDeposit; }

@rejectionStatus(FACILITY_NOT_FOUND="404", FACILITY_NOT_ACTIVE="409", fallback="400") { }
```

`@parameter` selects the method (GET, POST, PUT, PATCH or DELETE; PUT without it), `@payload` maps path, query and body names to participant fields and back, and `@rejectionStatus` maps the rejection codes of a domain to statuses, with technical failures always 500. Names are checked at compile time. The generated OpenAPI carries the declared methods, query parameters and statuses, and a runtime dispatcher serves them. For the other direction, a PHY `remote` declaration with `adapter openApiClient` calls another REST service while the remote atomic stays unchanged in SPP and APP; business outcomes such as an absent party are mapped from status codes. Money travels as a plain decimal with its scale preserved (120.00 stays 120.00) in requests, responses and path or query values.

## Hosted Pushdown into QService

Some quantum services read and change a structure that lives with the balances, such as an order book. APP can declare them a push group so that they execute inside QService (an S++ Enterprise module) next to the data. From the S++ Exchange (rebuilt from the open-source OPEX exchange) case:

```app
push group OrderBook services recordBuy, recordSell, reconcile, cancelOrder;
check pushdown strict;
group value OrderBook Market on MarketAccount.symbol;
schedule reconcile(config, market, report) after recordBuy, recordSell;
```

Services that share a non-quantum structure move together; the compiler warns when a group is incomplete and `check pushdown strict` makes that an error. The scenario sends parameters in one command and receives the report or ticket in the reply; configuration, logs and history stay in the application. `schedule` declares that a reconcile round follows each entry; S++ source itself contains no endless loop.

The publish build reads the checked S++ bodies and generates the group's Java methods. The hosted loader verifies the signed archive, links the group and runs signed smoke vectors before registering it. No server code is written by hand for the group, and without QService the same services run through S++ Community's general translation with the same semantics, though without the same efficiency. Chapter 38 reports the parity checks and measurements.

## One Source, Several Runtimes

The business source stays the same when the runtime changes. The compiler takes the same SPP, APP and PHY and emits one of three things.

|Target|Command|Emitted project|
|---|---|---|
|Native S++ Community runtime|The Maven build above|The generated Java application of this book's demos|
|Spring Boot and MyBatis|`spp build --target spring-mybatis`|A standalone Spring Boot 3.5, MyBatis, Java 21 project: controllers, services, mapper XML, schema, OpenAPI and JUnit tests translated from the `.spptest` files|
|TypeScript on NestJS and Kysely|`spp build --target ts-nest`|A standalone Node 22 project: Nest controllers and services, typed Kysely repositories, PostgreSQL schema and Vitest tests|

**Choosing a target.** Take the native runtime when the application needs several domains in one process, role performers, hosted services or the native test runner. Take `spring-mybatis` when the maintainers will own a plain Spring Boot and MyBatis project, and `ts-nest` when they will own a Node 22 and PostgreSQL project; both emit ordinary code that needs no S++ runtime library. Anything distributed is S++ Enterprise whatever the target. Technical settings that are not business rules, such as implementation bindings, 64-bit decimal storage, hosted keys and the concurrency mode of a table, are APP declarations and never compiler switches; [Appendix H](../appendices/h-app-keys-and-targets.md) lists them with the commands.

The message is that **S++ is the source and Spring or Nest is a target**. The emitted project is ordinary code in a widely used stack, and it needs no S++ runtime library. Leaving S++ is therefore always possible; that is a statement of trust, not a recommendation. Rules still change in the S++ source, never in generated files.

Every `check`, `calculate`, `query`, `update`, quantum update, role projection, enum, date and decimal operation is lowered independently for each target, so the target never reinterprets the business meaning. A construct a target cannot yet express is a build error that names it; the build never publishes a half-translated project. A quantum update becomes one local database transaction: rows are locked in a fixed table and key order, the legs are staged, each position's final balance is checked against its declared bounds, and only then are the writes and the transfer journal committed. A bound violation rolls back and returns the same business rejection as the native runtime.

### Community runs in one process; Enterprise distributes

S++ Community emits and runs a single process with LOCAL transactions on one database. Distribution is S++ Enterprise. Asking a target for a distributed deployment without it fails with a diagnostic (`SPRING_TARGET_ENTERPRISE_REQUIRED` or `TS_TARGET_ENTERPRISE_REQUIRED`) and never falls back silently. The compiler reads the unchanged business source; PHY chooses the technology, and an Enterprise module emits the deployment, wiring and migrations.

Two decisions are kept apart, and the book's two coordinators map onto them.

- The **transaction coordinator** decides whether a source transaction completes or compensates across its participants. Enterprise uses established open-source engines (Seata, DTM) rather than a home-made one, and the generated code carries the fences and the compensation that such engines require: reserved columns and Try, Confirm and Cancel for TCC, undo images for ordinary rows with Seata AT, saga steps with their inverses.
- The **space coordinator** decides the outcome of one quantum group across the replicated spaces of QService. It stays in Java. The generated TypeScript client contains no voting or correction logic: it encodes a command, sends it with a stable idempotency key, receives the receipt and subscribes to pushes.

|Deployment|Spring Boot + MyBatis|NestJS + Kysely|
|---|---|---|
|LOCAL (S++ Community)|Supported source shapes|Supported source shapes|
|Seata TCC and AT; DTM TCC (S++ Enterprise)|Implemented for the Petstore slice; reverse-transfer TCC planned|Seata has no Node client and is not offered; DTM is in development|
|QService, topology T2 (S++ Enterprise)|Planned generated wiring|Planned generated wiring: a Java space-coordinator sidecar on the application host plus the thin TypeScript client|
|Central quantum store, SAGA, Temporal|Planned|Planned|

Topology T2 has three process roles: the application, the Java space-coordinator sidecar and the independent space servers. The two hops are mutually authenticated TLS 1.3. Durability comes from replicated in-memory spaces, not from a disk write per transaction, so the spaces belong in independent failure domains. A focused proof ran the Petstore payment and refund through a Java client and through a generated-style TypeScript client against the same sidecar and two space servers. Both clients, each with an identically seeded wallet, saw the same steps:

|Step|Receipt|Wallet (cents)|Merchant (cents)|
|---|---|---:|---:|
|Pay 3.75 from a 10.00 wallet|SUCCESS|625|1375|
|Resend the identical payment|SUCCESS, original receipt|625|1375|
|Try to pay 99.00|BUSINESS_FAILED (bound rejected)|625|1375|
|Refund with a new reversal key|SUCCESS|1000|1000|

This proof covers one journey over the existing Java boundary. It is not generated wiring, a full application or a physical-host failure test, and it carries no performance claim.

### Parity

Each target runs the same business cases as the native runtime. The cases translate the `.spptest` assertions and the Java acceptance cases, compare HTTP status, reply, business rejection and the stored database state after each case, and run on H2 and on PostgreSQL 16.14. Counts from the Basic main at `816d0569` (release 26.12 "Altair"):

|Demo|Cases|Native (H2)|Spring (H2)|Spring (PostgreSQL 16.14)|
|---|---:|---:|---:|---:|
|Petstore (several domains)|68|68|68|68|
|Bank Deposit|90|90|90|90|
|Invoicing|12|not listed|12|12|
|Wallet ledger|11|not listed|11|11|
|Booking|9|not listed|9|9|

The NestJS target is newer: the acceptance gate defined for it is the same Invoicing and Wallet ledger cases on PostgreSQL 16, and the book gives no TypeScript count for those cases until that run is published; the credit card case below is the only TypeScript count reported. The Spring parity run covers one database per application; multiple databases, network failures and the distributed modes above are outside it.

> **Case: an open credit card platform.** [`spp-credit-card`](https://github.com/lidonge/spp-credit-card) is an issuer-side credit card platform written in S++ under the Apache-2.0 licence and mapped to the BIAN 14.0 service landscape. Its sixteen domain packages hold 111 scenarios, and the S++ sources are the requirements: no separate rule catalogue exists. It has 269 native S++ tests, built and run in CI against the public S++ Community SDK. It runs on the native S++ Community runtime, and the same 269 tests pass on the TypeScript target (Node 22 with PostgreSQL 16) and on the Spring Boot with MyBatis target (H2 and PostgreSQL 16, none skipped). A cross-domain call that has neither a fake nor a locally deployed provider fails loudly instead of passing. The S++ Enterprise deployment is planned, not yet available.


## Numbers and Resources

PHY selects representation and capacity; APP organizes technical mappings. SPP specifies rounding; inexact unsupported conversion must fail rather than silently alter meaning. An application may also declare the in-memory decimal representation in APP, for example `decimal default (32,14) as long128;` (Chapter 24).

develop and testing can use different deployments and plans for one scenario. Compare selected environment, generated catalog and startup arguments rather than using artifacts from one to prove another.

## Verify That Declarations Are Honored

A successful build establishes source-generation checks, not actual business completion. Execute scenarios and verify results. The later Petstore practice follows requirements through fund and stock movement to show the architecture as a complete system.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](21-recovery.md) · [Next Chapter](../part-05-business-and-technology/23-separation-benefits.md)
