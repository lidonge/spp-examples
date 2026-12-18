# Appendix E — Language and Engineering Reference

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

This appendix is a short reference for the main language concepts, the limits of the example backend, and the commands that build and run the Petstore demo. For exact syntax, see Appendix G. Run all commands from the repository root.

## Concept Reference

|Concept|Responsibility|
|---|---|
|Entity|A thing with its own identity and storage, owned by this domain (for example `Account`)|
|Reference|An entity, role or contract of another domain, read here; the declaration names its source domain|
|Role|The identity a participant takes on in an activity (for example `Buyer`), with the facts that belong to that identity|
|Contract|The facts of one request or agreement: parties, terms and the results the scenario produces|
|take ... as|States that one participant (or several together) can play a role, and how its facts map to the role|
|play ... by|In APP: binds a role to the entity that plays it, possibly in another domain|
|short|Short names of a participant type: `short x, xs` (scalar, array)|
|find... by|Read a participant by key from other participants or a constant|
|mapsame|Inside `take`: map fields with the same name and a compatible type. It must be written; it is not the default. A quantum fact of the player is copied (its current value) into a plain role field, never the reverse|
|takeall|Inside `take`: copy all fields of the player into the role and map them|
|business|`business("...")` on a field that looks technical (such as `orderId`) states its business purpose and removes the `SPP_TECHNICAL_FIELD_NAME` warning|
|query|Loads participants from storage, so that later steps have their facts and `identify` can confirm they exist|
|check|Tests conditions with `require`; never changes any fact|
|calculate|Computes new facts in memory, such as amounts, statuses or receipts; may call other calculations; never reads or writes storage|
|update|Saves prepared facts to storage (insert, update, delete); built in for every entity|
|quantum update|The only place where `->` transfers between quantum balances are written|
|Scenario|The front-end entry point of one complete activity; it orders the atomic services|
|Scenario alias|`readonly Scenario a = b;` gives an atomic service its own front-end entry name; the target is an atomic service, never another scenario|
|`x in {A, B}`|Constant-set membership; `.empty` and `a[cond].length` on filtered collections|
|transaction ... fail|`fail { }` runs business handling after a transaction failed and the runtime has done its technical recovery|
|ResultInfo|A participant the runtime fills in for each scenario run, describing the result and any recovery; scenarios can read it, atomic services cannot take it as a parameter|

A service lists the types of its participants, each type once: `pay(Buyer, ShopOrder)`. The body uses short names, by default the type name starting with a lower-case letter (`buyer`, `shopOrder`). A call without arguments, such as `checkOrderOwner;`, binds each parameter to the caller's participant of the same type, so each type must match exactly one participant. Services have no return values; they change the facts of their participants. A single participant keeps its identity during the scenario, while the contents of a collection can change.

A failing check ends the block that directly contains it. If that block is the `transaction` block, the transaction rolls back. If the check is inside a nested `serial { }`, only the serial block is left and the transaction continues. To roll back from any depth, write `checkXXX, breakTransaction;`. The participant-execution reference defines these rules in detail; not every transaction mode supports every combination.

## Example Backend Coverage

The table lists what the example backend supports today. It does not define new concepts:

|Feature|Conditions|
|---|---|
|LOCAL|All work in one JVM, on one database and schema, sharing connections, so one commit covers everything|
|REQUIRED|Joins the outer transaction; no separate commit|
|REQUIRES_NEW|Supported when the outer and inner transactions use the same kind of local resource; the inner result commits on its own and is handled separately|
|NESTED|Rejected by the example backend|
|Bare check in parallel|What it stops is limited; put the check in a `serial` block or use a guarded call instead|
|`for (X x : xs)`|Runs in collection order; it is not parallelized automatically|
|calculate calls|A calculation may call another calculation, with no cycles and no storage or other technical effects|
|fail|Allowed on outer transactions in serial scenarios; `fail(targetContract)` chooses the contract when there are several; `fail` on nested or parallel transactions is rejected|
|Remote transaction or quantum protocol|Accepted only where real coordination and recovery exist and are tested; otherwise the build rejects it|

The execution, storage and environment references define the exact checks. The principles in the chapters say which combinations make sense; a backend must still implement them.

## Implementation References for Service Categories

|Characteristic|Source or Example|
|---|---|
|Independent concurrent queries followed by fact use|[Ordering](../../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp), [payment](../../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp)|
|In-place completion and identity|[Query binding](../../references/participant-query-binding.md), [execution](../../references/spp-participant-execution.md)|
|Built-in query/update; visible scenario rules|[Implicit CRUD](../../references/implicit-participant-crud.md)|
|Atomic call restrictions and calculation cycles|SppDomain (maintainer reference: `../../../lang/src/main/java/com/servpp/lang/models/SppDomain.java`): validateBusinessCalculations, validateCalculationCycles|
|Calculation-only calls, no check mutation/require|BusinessCalculationValidator (maintainer reference: `../../../lang/src/main/java/com/servpp/lang/models/app/expr/BusinessCalculationValidator.java`)|
|Quotation reuses line calculation|[Pricing](../../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp): quoteOrder and priceLine|
|Lexical checks, guards and reversal|[Execution](../../references/spp-participant-execution.md), [atomics](../../references/spp-atomic-services.md)|
|Record rejection after recovery|[Reservation](../../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp), [system results](../../references/spp-transaction-failure-handling.md)|
|Local calculation/validation generation|SppService (maintainer reference: `../../../lang/src/main/java/com/servpp/lang/models/SppService.java`): isLocalService; generator (maintainer reference: `../../../generator/src/main/java/com/servpp/generator/openapi/MustacheClassWriter.java`); [APP](../../../demos/petstore/src/main/spp/petshop/petshop.app)|

Concurrency and local sequencing follow duties/dependencies, not automatically service categories. Local execution still accepts concurrent requests. Part I explains common arrangements, Part II costs and dependencies.

## Build and Test

```bash
mvn -pl :petstore-demo -am package -DskipTests -Dspp.environment=develop
mvn -pl :petstore-demo -am test-compile -DskipTests -Dspp.environment=testing
mvn -pl :petstore-demo -am test -Dtest=PetstoreScenarioTest -Dsurefire.failIfNoSpecifiedTests=false
```

The first two build/compile but skip running tests. The third runs selected tests. package success alone does not prove regression. Latest Petstore acceptance records provide joint-regression commands.

## Staged Checks and the Requirements View

```bash
spp-basic check --stage scenarios --source src/main/spp   # scenarios | model | flow | full
spp-basic req --source src/main/spp --lang en --out requirements.md
```

`--stage` limits the check to the layer you have written (the default `full` also validates APP and PHY). `req` generates the requirements view from the sources. Chapter 28 describes the four-stage method that uses them.

## Local Web Application

```bash
SPP_PETSTORE_JDBC_URL='jdbc:h2:file:/tmp/spp-book-develop' \
  ./demos/petstore/run-demo.sh web
```

Default port is 8086. Existing matching builds can use `SPP_DEMO_SKIP_BUILD=1`. Fixed paths retain previous data; choose paths by experimental round.

## Three-Process testing

Build testing artifacts first. Set identical caller credentials and experiment resources in all three terminals, replacing the token placeholder:

```bash
export SPP_ENVIRONMENT=testing
export SPP_DEMO_SKIP_BUILD=1
export SPP_DOMAIN_RPC_TOKEN='replace-with-session-token'
export SPP_TESTING_CUSTOMER_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-customer'
export SPP_TESTING_PRODUCT_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-product'
export SPP_TESTING_SHOP_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-shop'
export SPP_TESTING_LEDGER_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-ledger'
```

Start providers, confirm readiness, then start shop:

```bash
# Terminal 1, default port 8087
./demos/petstore/run-demo.sh web customerService
```

```bash
# Terminal 2, default port 8088
./demos/petstore/run-demo.sh web productService
```

```bash
# Terminal 3, default port 8086
./demos/petstore/run-demo.sh web petstore
```

Cross-host deployment needs endpoints and quantum resources ensuring one actual system. Identical copied H2 file-path strings do not create a shared remote database.

## Numbers and Output

SPP numeric specifications give defaults; PHY replacement and field overrides select representation, with field overrides taking precedence. Capacity is not rounding. Generated output stays in target; source in `src/main/spp`.

See [runtime instructions](../../../demos/petstore/docs/running-demo.md), [launcher](../../../demos/petstore/run-demo.sh), [execution](../../references/spp-participant-execution.md), [numbers](../../references/numeric-physical-semantics.md) and [environments](../../references/deployment-environments-and-physical-defaults.md).

---

[Appendix Contents](README.md) · [Full Book Contents](../README.md) · [Previous](d-quantum-contracts.md) · [Next](f-sources-and-evidence.md)
