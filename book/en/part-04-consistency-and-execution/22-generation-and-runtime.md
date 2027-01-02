# Chapter 22 — Code Generation, Interfaces and Target Runtimes

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

SPP, APP and PHY files describe what the system must do and how it is deployed. The compiler turns them into a program that runs: Java or TypeScript code, REST interfaces, database schemas and runtime configuration. This chapter covers what is generated, what is checked on the way, how interfaces are declared, and the three runtimes the same source can target. Reading the generated output is also a good way to see what a declaration actually does.

## From Models to Runtime Artifacts

The compiler reads the models, the service calls, the role relationships and the transaction boundaries from SPP, and the mappings and resources from APP and PHY. For Petstore it generates, among other things:

- Java classes for the roles, entities and contracts, such as Buyer and PaymentAgreement;
- a service for each scenario and atomic service, such as `payShopOrder` and `payOrderFunds`, with the transaction plan of Chapter 19 built in;
- repository mappings and the DDL that creates tables such as `SHOP_ORDER_LINES`;
- an OpenAPI description of the scenarios that the front end may call;
- runtime catalogs that list the resources, plays and quantum attributes the process needs at startup.

![Figure 22.1 — From SPP, APP and PHY to running artifacts](../figures/part-04-consistency-and-execution/22-compiler-pipeline.svg)

*Figure 22.1 — From SPP, APP and PHY to running artifacts.*

The same input always gives the same output. Chapter 12 explains why that helps review.

Change rules in the source files and configuration, never in the generated Java under `target`: the next build overwrites direct edits.

## Generation and Startup Checks

Generation stops with an error on undefined facts, ambiguous parameter binding, illegal calls (for example a scenario calling a scenario), unsupported transaction propagation and contradictory resources. Startup then checks what only the running environment knows: override parameters, the selected environment, resource identities (for example whether a LOCAL plan really has one shared connection), provider contracts and readiness.

Resolution does not depend on file names. All domains are validated before any is generated, and APP files are compiled in two passes (tables first), so a provider may sort before or after its consumers, two domains may play each other's roles, and one domain's tables and scope may be split over several APP files. A table or service declared twice is reported with both declaring files.

Each check gives different evidence. A clean build does not prove that a remote settlement service is reachable and capable today, and a clean startup does not replace concurrency or fault tests.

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

`@parameter` selects the method (GET, POST, PUT, PATCH or DELETE; PUT without it), `@payload` maps path, query and body names to participant fields and back, and `@rejectionStatus` maps the rejection codes of a domain to statuses, with an unclassified technical failure answering 500. An infrastructure failure answers 503 `SPP_INFRA_UNAVAILABLE`: the failed step had no effect, but earlier commits of the request stand. A result that may or may not have taken effect answers 503 `SPP_OUTCOME_UNKNOWN`: check the business receipt first, and resend only with the same caller, serial and input. Names are checked at compile time. The generated OpenAPI carries the declared methods, query parameters and statuses, and a runtime dispatcher serves them. For the other direction, a PHY `remote` declaration with `adapter openApiClient` calls another REST service while the remote atomic stays unchanged in SPP and APP; business outcomes such as an absent party are mapped from status codes. Money travels as a plain decimal with its scale preserved (120.00 stays 120.00) in requests, responses and path or query values.

### The generated OpenAPI contract

Every target describes the operations the front end may call: the native runtime writes `openapi/<domain>.spp.yaml`, the Spring target serves `/v3/api-docs`, and the Nest target writes a static `openapi.json` without a Swagger runtime dependency.

- **Tags.** Operations are grouped by SPP domain. `@parameter(tag="Deposits") { initiateDeposit; }` overrides the group of one operation without changing its verb, path, payload or service name; the key may sit beside `method` and `path`. A blank tag keeps the domain.
- **Errors.** A rejected request is returned as `application/problem+json` with a stable `code`. The documented responses are listed by status, and each description names the codes that the reachable checks can produce (a dynamic enum contributes its possible members; without static codes the codes of the `@rejectionStatus` table are used). The list is an approximation: a scenario can catch a rejection, and an external provider can answer another code. A malformed body or path value is `400` with `MALFORMED_REQUEST`.

- **Technical failures.** The server can return `500 INTERNAL_ERROR` for an unclassified failure. Both infrastructure failures and uncertain outcomes can return `503`. With `SPP_INFRA_UNAVAILABLE`, the failed step had no effect, but earlier independent commits can stand. With `SPP_OUTCOME_UNKNOWN`, the work may already have succeeded or still be completing. Check the business result and the service's request protection before resending. Keep the original caller, `X-SPP-Request-Serial`, target and input. A serial alone cannot prevent a second execution.
- **Parameters, required fields and descriptions.** Query parameters are declared per operation. Field descriptions come from `business("...")` first, then from the adjacent `/** ... */` comment, and the operation description from the scenario's own comment. Fields are marked required unless they are nullable (`int?`, `long?`, `decimal(...)?` or an APP `nullable` declaration). This is documentation only: default values and calculation rules are unchanged.
- **Request bodies are grouped by participant (a change in this release).** For a derived route the JSON body holds one object per participant, named by the participant's wire name: `{"debit":{"amount":5},"credit":{"amount":5}}`. Path keys, facts loaded for an identified participant, and scalar facts that a rule assigns before they are read stay out of the body, and a participant with nothing left to send is omitted. Replies keep their flat names.
- **Reads.** A read-only operation with only path keys (or no input) is a `GET`; with further inputs it is a `POST` with a participant body. On Spring the earlier `GET` with query parameters stays callable as a compatibility route but is hidden from the OpenAPI document; the Nest document omits it.
- **Resource names.** Spring and Nest write kebab-case plural names (`BillingTerms` becomes `billing-terms`, `Analysis` becomes `analyses`). `@parameter(path="...")` pins an irregular name or an earlier spelling and always wins over the derived route.

**Migrating existing clients.** A client that sent the earlier flat body must either move its values under the participant names or keep the original wire mapping: an explicit `@payload(request = "...")` on that scenario retains the mapping you wrote. A `GET` read with query parameters can be moved to the `POST` form one operation at a time (`GET /transfercase/preview-payment?gross=10` becomes `POST /transfercase/preview-payment` with `{"payment":{"gross":10}}`). A route whose plural changed needs the new path, or a `@parameter(path=...)` that pins the old one.

### Several routes for one scenario

A scenario may appear in more than one `@parameter`/`@payload` block. Each block is its own operation with its own path, method, tag and request and response projection, so one behavior can be served under several resources without touching the SPP:

```text
@parameter(path="Member/{memberId}/Loan/{loanId}/Retrieve", method="GET", tag="Member")
@payload(request="Loan.memberNo=path.memberId, Loan.loanNo=path.loanId", response="LoanReference=Loan.loanNo")
{ viewLoan; }

@parameter(path="LoanDesk/{loanId}/Retrieve", method="GET", tag="LoanDesk")
@payload(request="Loan.loanNo=path.loanId", response="LoanRecord.LoanReference=Loan.loanNo")
{ viewLoan; }
```

- The first block is the primary operation. It keeps the scenario name as operation id and handler name, and its response projection is the one applied to in-process replies and `.spptest` replies.
- A further block becomes operation `viewLoan_2`, then `viewLoan_3`, and so on. The native OpenAPI file marks each with `x-spp-scenario`, and the generated interface catalogue lists every block.
- On the Spring and Nest targets a further block is emitted as a projected route, so it must state its `path` and a `@payload` request. Without them the target reports the block as unsupported.
- Two blocks of one scenario that resolve to the same method and path are a compile error (the names of the placeholders do not matter). Earlier compilers ignored the second block silently. A block that declares only a `tag` is grouping, not an operation, and does not count.

### Routes to scenarios with collection participants

An explicit projection may target a scenario whose participants include a collection, such as `Scenario listOverdue(Member, Loan[])`. Request entries address single participants only. The route starts each collection participant empty and the scenario fills it with its own `find ... into`, exactly as on the native target. Without a response mapping the reply is the whole result, collections included. This works on the native, Spring/MyBatis and TypeScript Nest targets.

### Exposing a standard API as a technical service

Industries publish API catalogues of their own: resource-style paths, fixed wire names and a fixed grouping. S++ treats such a catalogue as a technical service, not as business logic. The route, the field mapping and the status mapping are all bound in APP, which intercepts the business scenario from outside (every business service is a `b*p`, and a technical service is another `b*p` placed around it). Three consequences follow:

- The business `.spp` files do not change. The scenario keeps its business names and its rules; only APP knows the catalogue's vocabulary.
- A catalogue that offers the same behavior under several resources is served by several blocks on the same scenario, as above, and a catalogue that returns lists is served by the collection routes above.
- The catalogue's wire shapes come from `@payload` projections and its error statuses from `@rejectionStatus`, so the generated OpenAPI describes the catalogue's shapes while the logic underneath stays the one that the rest of the application uses.

A facade built this way implements the catalogue's semantic API shapes for the operations it lists; it makes no claim of certification or conformance. Publish the list of covered operations next to the facade so that clients can see what is and is not served.

## Sharing PHY Settings Across Domains

An application of several domains usually runs them on the same facilities: one database, one quantum store, one transaction engine. Instead of repeating those settings in every domain's PHY, declare them once in a *shared environment* and let each domain inherit it:

```phy
phy {
    shared environment bank {
        repository records { adapter jdbcObjectRepository; config default = true; config table = "records";
            config datasourceUrl = "jdbc:h2:mem:bank;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
        backend database { adapter localJdbc; at bankRes; repository records; quantumStore ledger;
            config datasourceUrl = "jdbc:h2:mem:bank;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
        quantumStore ledger { adapter jdbcQuantum; config journalTable = "journal"; config valueTable = "vals";
            config datasourceUrl = "jdbc:h2:mem:bank;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver";
            config journalStore = "com.servpp.service.transaction.JdbcQuantumJournalStore"; }
    }
}
```

Each domain's PHY then needs one line, `environment develop inherits bank;`, plus whatever is really its own. The payments domain keeps its records in its own table:

```phy
phy {
    environment develop inherits bank {
        repository records { config table = "payments"; }
    }
}
```

The domain gets everything from `bank`, but its repository uses the table `payments`. A restated block replaces only the items it restates; the other inherited items stay. The generated configuration is the same as if every item had been written out in the domain.

The rules are deliberately strict:

- Nothing is inherited unless the environment says `inherits`. A shared environment is never selected by itself.
- An item is identified by its kind and name, for example `backend database` or `quantumStore ledger`, and inside a block by its own key, such as `config datasourceUrl`. Everything a PHY environment can hold can be shared: datasources, quantum stores, transaction engines, remote endpoints and their defaults, technical services.
- If two parents define the same key, the build fails and names both places. The inheriting environment resolves it by declaring that key itself; nothing else does.
- A cycle, an unknown parent and a duplicate shared name are build errors.

## Hosted Pushdown into QService

Normally the application process runs a service and sends only the resulting transfers to QService. Some quantum services, however, read and change a structure that lives next to the balances, such as an exchange order book. Each new order must look at the resting orders, match, and move money and goods. Doing that from the application would cost a network round trip for every look at the book. APP can therefore declare such services a *push group*: they execute inside QService (an S++ Enterprise module), next to the data, and the application sends one command per request. From the S++ Exchange (rebuilt from the open-source OPEX exchange) case:

```app
push group OrderBook services recordBuy, recordSell, matchBooks, settleBooks, closeOrders, cancelOrder;
check pushdown strict;
group value OrderBook Market on MarketAccount.symbol;
schedule matchBooks(config, market, report) after recordBuy, recordSell;
schedule settleBooks(market, report) after matchBooks;
schedule closeOrders(market) after settleBooks;
```

Services that share a non-quantum structure move together; the compiler warns when a group is incomplete and `check pushdown strict` makes that an error. The scenario sends parameters in one command and receives the report or ticket in the reply; configuration, logs and history stay in the application. `schedule` declares the steps that follow each entry (match, settle, close) and their order; a scheduled calculate may be a group member; S++ source itself contains no endless loop.

![Figure 22.2 — Normal execution versus a push group hosted in QService](../figures/part-04-consistency-and-execution/22-hosted-pushdown.svg)

*Figure 22.2 — Normal execution versus a push group hosted in QService.*

The publish build reads the checked S++ bodies and generates the group's Java methods. The hosted loader verifies the signed archive, links the group and runs signed smoke vectors before registering it. No server code is written by hand for the group, and without QService the same services run through S++ Community's general translation with the same semantics, though without the same efficiency. Chapter 38 reports the parity checks and measurements.

## One Source, Several Runtimes

The business source stays the same when the runtime changes. The compiler takes the same SPP, APP and PHY and emits one of three things.

|Target|Command|Emitted project|
|---|---|---|
|Native S++ Community runtime|The Maven build above|The generated Java application of this book's demos|
|Spring Boot and MyBatis|`spp build --target spring-mybatis`|A standalone Spring Boot 3.5, MyBatis, Java 21 project: controllers, services, mapper XML, schema, OpenAPI and JUnit tests translated from the `.spptest` files|
|TypeScript on NestJS and Kysely|`spp build --target ts-nest`|A standalone Node 22 project: Nest controllers and services, typed Kysely repositories, PostgreSQL schema and Vitest tests|

**Choosing a target.** Take the native runtime when the application needs several domains in one process, role performers, hosted services or the native test runner. Take `spring-mybatis` when the maintainers will own a plain Spring Boot and MyBatis project, and `ts-nest` when they will own a Node 22 and PostgreSQL project; both emit ordinary code that needs no S++ runtime library. Anything distributed is S++ Enterprise whatever the target. Technical settings that are not business rules, such as implementation bindings, 64-bit decimal storage, hosted keys and the concurrency mode of a table, are APP declarations and never compiler switches; [Appendix H](../appendices/h-app-keys-and-targets.md) lists them with the commands.

Two practical notes. On the Spring target a MyBatis query mapper named in APP (`query tots using mybatis "mappers/x.xml#totals" totalsFor;`) must live under the `--source` directory (for example `<source>/mappers/x.xml`); a mapper elsewhere stops the build with "unreadable APP MyBatis query mapper". The generated Vitest suite of the Nest target runs with four workers, because every worker holds PostgreSQL schema locks and more workers exhaust the shared lock table.

The message is that **S++ is the source and Spring or Nest is a target**. The emitted project is ordinary code in a widely used stack, and it needs no S++ runtime library. Leaving S++ is therefore always possible; that is a statement of trust, not a recommendation. Rules still change in the S++ source, never in generated files.

Every `check`, `calculate`, `query`, `update`, quantum update, role projection, enum, date and decimal operation is lowered independently for each target, so the target never reinterprets the business meaning. A construct a target cannot yet express is a build error that names it; the build never publishes a half-translated project. A quantum update becomes one local database transaction: rows are locked in a fixed table and key order, the legs are staged, each position's final balance is checked against its declared bounds, and only then are the writes and the transfer journal committed. A bound violation rolls back and returns the same business rejection as the native runtime.

### Community runs in one process; Enterprise distributes

S++ Community emits and runs a single process with LOCAL transactions on one database. Distribution is S++ Enterprise. Asking a target for a distributed deployment without it fails with a diagnostic (`SPRING_TARGET_ENTERPRISE_REQUIRED` or `TS_TARGET_ENTERPRISE_REQUIRED`) and never falls back silently. The compiler reads the unchanged business source; PHY chooses the technology, and an Enterprise module emits the deployment, wiring and migrations.

Two decisions are kept apart, and the transaction coordinator and space coordinator each handle one.

- The **transaction coordinator** decides whether a source transaction completes or compensates across its participants. Enterprise uses established open-source engines (Seata, DTM) rather than a home-made one, and the generated code carries the fences and the compensation that such engines require: reserved columns and Try, Confirm and Cancel for TCC, undo images for ordinary rows with Seata AT, saga steps with their inverses.
- The **space coordinator** decides the outcome of one quantum group across the replicated spaces of QService. It stays in Java. The generated TypeScript client contains no voting or correction logic: it encodes a command, sends it with a stable idempotency key, receives the receipt and subscribes to pushes.

|Deployment|Spring Boot + MyBatis|NestJS + Kysely|
|---|---|---|
|LOCAL (S++ Community)|Supported source shapes|Supported source shapes|
|Seata TCC and AT; DTM TCC (S++ Enterprise)|Implemented for the Petstore slice; reverse-transfer TCC planned|Seata has no Node client and is not offered; DTM is in development|
|QService, topology T2 (S++ Enterprise)|Planned generated wiring|Available in 26.12: the target emits the Nest client and the sidecar configuration from PHY; a Java space-coordinator sidecar runs on the same host over loopback TLS 1.3. One application and memory spaces in this release|
|SAGA with the unified QService store (S++ Enterprise)|Implemented: APP declares `transactions { mode: SAGA; } quantum { system: UNIFIED_SERVICE; }`; one application instance per domain when collections are resident|Planned|
|Temporal|Planned|Planned|

![Figure 22.3 — Where the space coordinator runs: inside the application or as a sidecar (T2)](../figures/part-04-consistency-and-execution/22-coordinator-topologies.svg)

*Figure 22.3 — Where the space coordinator runs: inside the application or as a sidecar (T2).*

Topology T2 has three process roles: the application, the Java space-coordinator sidecar and the independent space servers. The two hops are mutually authenticated TLS 1.3. Durability comes from replicated in-memory spaces, not from a disk write per transaction, so the spaces belong in independent failure domains. A focused proof ran the Petstore payment and refund through a Java client and through a generated-style TypeScript client against the same sidecar and two space servers. Both clients, each with an identically seeded wallet, saw the same steps:

|Step|Receipt|Wallet (cents)|Merchant (cents)|
|---|---|---:|---:|
|Pay 3.75 from a 10.00 wallet|SUCCESS|625|1375|
|Resend the identical payment|SUCCESS, original receipt|625|1375|
|Try to pay 99.00|BUSINESS_FAILED (bound rejected)|625|1375|
|Refund with a new reversal key|SUCCESS|1000|1000|

This proof covers one journey over the existing Java boundary. It is not generated wiring, a full application or a physical-host failure test, and it carries no performance claim.

### Recorded tests by target

Recorded test runs use different suites across targets. CardDemo passed 4,404 native tests, GENAPP passed 842 and bank deposit passed 90. Petstore ran 42 native tests with one skipped. See the individual run records for target-specific coverage.

> **Case: an open credit card platform.** [spp-credit-card](https://github.com/lidonge/spp-credit-card) is an issuer-side credit card platform mapped to BIAN 14.0. At 79f6e73, the Community credit card project contains 24 domain packages and 230 scenarios. Its repository reports 635 passing cases from 62 test files on each of native Java, Spring Boot with MyBatis and TypeScript with PostgreSQL. The Enterprise adapter package is separate.


## Numbers and Environments

SPP states the precision and rounding of a number, for example `decimal(15,2)`, or `decimal(15,0,DOWN)` with an explicit rounding mode. APP and PHY choose how it is stored and held in memory. An application may declare the in-memory decimal representation in APP, for example `decimal default (32,14) as long128;` (Chapter 24). If a representation cannot hold a value exactly, the conversion must fail with an error; it must never silently change the amount.

One scenario can run with different plans in different environments. Petstore's develop environment uses LOCAL with all four domains in one process; its testing environment deploys two domains and a unified quantum store. A test that passed in one environment proves nothing about the other. To know what ran, compare the selected environment, the generated catalog and the startup arguments.

## Verify That Declarations Are Honored

A successful build proves that the source passed the generation checks. It does not prove that the business works. Run the scenarios and check the results: the native `.spptest` tests and the parity runs above do exactly that. Part VI follows Petstore from requirements through fund and stock movements to show the whole architecture working as one system.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](21-recovery.md) · [Next Chapter](../part-05-business-and-technology/23-separation-benefits.md)
