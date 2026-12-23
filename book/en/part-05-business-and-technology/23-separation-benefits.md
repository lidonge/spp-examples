# Chapter 23 — Separating Business and Technology: Interceptors and Implementers

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

A technical capability, such as tracing, encryption or a faster data structure, should be added or replaced without touching the business source. Chapter 12 defines the layer boundaries. This chapter shows the two mechanisms that make the separation work in practice: the *interceptor*, a wrapper above a service, and the *implementer*, a replaceable implementation below a declaration. APP chooses where they apply, and PHY binds the Java classes.

## What Separation Gives You: Review, Replacement and Reuse

Separation decides who reviews a change. A new discount rule changes SPP, so business reviewers read it. A new endpoint for a partner changes APP and PHY, so technical reviewers read it, and the discount rule is not touched.

It also makes replacement safe to judge. Suppose the product catalogue moves to a new provider. The new provider must deliver the same facts with the same effects and the same failure meaning, not just the same Java types. For example, a timeout of the new provider must stay a technical failure; it must not turn into "product not found", which is a business answer.

And it allows reuse. Request identification, encryption, tracing and throttling are written once and applied to orders, reservations and wallet funding alike, instead of being coded again in each. Configuration selects where a capability applies; its implementation and its tests establish what it guarantees.

## Bind Java Technical Services Through APP Interception

Capabilities need not all be built into the compiler. Technical developers can implement Java services and bind them around scenario or atomic calls. SPP remains business; APP chooses targets and stages; PHY chooses classes and parameters.

To record durations for shop scenarios and selected atomic calls, Petstore's [technical APP](../../../demos/petstore/src/main/spp/petshop/technical-services.app) declares:

```app
technical services {
    invocationTrace;
}

intercept scenarios {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}

intercept findBuyer, rejectPetReservation, insertPetReservationAgreement {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}
```

`intercept scenarios` binds the hook to every scenario in the domain. The named list also binds it to three atomic services. `intercept services` matches every generated service in the domain, including CRUD. If the match reaches a quantum update or its delegate, the compiler raises `SPP_QUANTUM_INTERCEPT` by default. To observe those calls, compile with `--allow-quantum-intercept` (or set the JVM property `-Dspp.allowQuantumIntercept=true`) and use a noncritical `QUANTUM_OBSERVER` hook. The Petstore bindings compile with the default setting.

Its [PHY](../../../demos/petstore/src/main/spp/petshop/technical-services.phy) specifies:

```phy
phy {
    technical service invocationTrace {
        implementation: "com.servpp.service.technical.InvocationTraceService";
        config logger = "spp.petstore.invocations";
    }
}
```

The basic CLI accepts this declaration and reports when the optional trace implementation is unavailable. Custom hooks implement `TechnicalService` and must be on the runtime classpath. APP declares name and scope; PHY binds class and configuration. Chapter 27 builds a slow-call observer.

|Stage|When|Typical Use|
|---|---|---|
|before|Before business invocation|Technical access control and start recording|
|after|After normal return|Duration, validation result and completion recording|
|failure|When technical error propagates|Diagnostics and alerts|

`after` means normal method return, not validation acceptance or outer transaction commit. A reservation rejected and handled by fail can return normally and trigger after. Recording after alone cannot certify successful payment.

![Figure 23.1 — The stages of a service hook](../figures/part-05-business-and-technology/23-hook-stages.svg)

*Figure 23.1 — The stages of a service hook.*

The event a technical service receives exposes the service name and kind, trusted headers, duration, validation result and technical error. Through `event.call()` it can also read copies of the participant facts, and in `before` it can answer the call with a saved response (below). It never receives the mutable participants themselves. So it directly supports observation, identity-based control and answering from a cache. Rewriting data or changing a response needs suitable adapters. Java capability can evolve while business ownership stays explicit. See the [interception lifecycle in Chapter 27](27-operations-and-evolution.md#interception-scope-and-failure-meaning).

## Serial Numbers Are a Technical Service

A transaction serial number, a log number or a generated reference is a technical value. SPP never allocates it and never mentions the field that holds it. APP declares the rule and the field; PHY chooses the generator. A number with business meaning, such as a voucher number the customer quotes, stays in SPP.

```app
technical services { movementSerialEngine; }

serial movementSerial using movementSerialEngine {
    scope branch, businessDate;
    range 1..9999 wrap;
    format "{branch}{businessDate:yyyyMMdd}-{seq:4}";
    gapless;
}

tables contracts {
    table MOVEMENTS(CashMovement) {
        primarykey(CashMovement.movementCode);
        auto CashMovement.serialNumber serial movementSerial;
    }
}
```

There is one counter per value of the scope, and a date in the scope counts as its calendar day, so the numbers start again every business day. The 42nd movement of branch B01 on December 12, 2026 gets `B0120261212-0042`. The field is filled on insert. An SPP assignment to it is a compile error, but SPP may read it afterwards.

The engine that produces the raw numbers is an ordinary technical service, bound in PHY:

```phy
phy {
    technical service movementSerialEngine {
        implementation: "com.servpp.service.serial.GaplessCounterEngine";
    }
}
```

Every engine is bound the same way; none has its own keyword. The SDK ships a database-sequence engine, the gapless counter used here, which allocates inside the business transaction so that a rollback leaves no gap (the rule says `gapless`), an in-memory engine for tests and an optional engine based on the open-source CosId library. A team can implement the `SerialEngine` interface instead; S++ still applies the range, wrap and format. To replace the whole value, attach any technical service that produces a field value to the insert with `intercept CashMovement { insert: bankSerial -> serialNumber; }`. The built-in serial uses this same mechanism, so a replacement takes the same path.

## Two Ways to Separate Business from Technology

A service hook wraps a business call from above. APP selects the call and the stage, and PHY names the technical class. A collection implementer works below a declaration. APP selects the data structure that will hold the collection.

### Interceptor: A Wrapper Above

An interceptor leaves the service's internals unchanged and adds technical behaviour at its input and output boundary. The design covers four uses:

- **Transform input or output**: encrypt a field, mask a card number.
- **Route**: send reads to a replica and writes to the primary, or choose a shard.
- **Short-circuit**: answer from a cache, or refuse a call that exceeds a rate limit.
- **Observe**: record metrics, audit trails and traces.

Why can any business service be intercepted? S++ describes all business as *b\*p*: a behaviour (b) applied to a participant (p). "Debit" applied to "wallet" is one; "reserve" applied to "stock line" is another. A technical concern has the same shape. "Answer from memory" applied to the product query is a behaviour applied to a participant, and so is "record the duration" applied to the payment service. Putting a technical b\*p around a business b\*p gives a new, separate technical b\*p; the business b\*p itself is not edited. So sharding, read/write splitting, caching and metrics are compositions of this kind, not special language features.

The wrapper must preserve the business result. With the service hooks shown above, a read-cache handler can check for a hit in `before`. On a hit it can call `event.call().complete(cachedResponse)` to return the saved response. On a miss it lets the read run.

A scenario hook observes the scenario only. It gains no access to the quantum updates the scenario calls. A hook bound to a quantum update (see the compiler opt-in above) can observe the boundary but nothing else: `complete` and read-source selection fail with `QUANTUM_OBSERVATION_ONLY`.

### Choose a read source for one query

Suppose a fee lookup can use a slightly older amount. A ledger lookup after a posting must see the new entry. Keep both queries in SPP and bind their existing names in APP. An implicit `find` is already a query service.

```app
technical services {
    entryPrimary;
    feeReplicas;
}
intercept findEntry {
    before: entryPrimary;
}
intercept findFee {
    before: feeReplicas;
}
```

Bind the classes in PHY.

```phy
phy {
    technical service entryPrimary {
        implementation: "com.servpp.service.technical.PrimaryRead";
    }
    technical service feeReplicas {
        implementation: "com.servpp.service.technical.postgres.ReplicaRead";
    }
}
```

Regenerate the native Java services after changing either file. Each selector applies to all calls of its named query. Use `PrimaryRead` for lock reads, write decisions and any service with mixed consistency requirements. It retains the original repository and reuses its transaction connection, so an uncommitted posting is visible. Writes keep their original resource.

`ReplicaRead` uses the primary in a transaction. Outside one it borrows from a read-only HikariCP pool. Put pgJDBC on the application classpath and provide `pgreplica.properties` on the classpath, or set `-Dpgreplica.hikariConfig=/path/to/pool.properties`. The URL must carry `targetServerType=secondary`. Supply credentials through deployment configuration. An example pool file contains

```properties
jdbcUrl=jdbc:postgresql://replica1:5432,replica2:5432/ledger?targetServerType=secondary&loadBalanceHosts=true
maximumPoolSize=12
connectionTimeout=1000
```

pgJDBC balances physical connections. Pooled requests can reuse the same standby. An absent pool file or a failed borrow sends the read to the primary before SQL runs. SQL errors propagate without a retry. Both repository hydration and MyBatis bindings keep the original parameters and result mapping.

For tables with `readCache: caffeine` or `readCache: valkey`, a replica query can use a shared primary-key hit in the current table epoch. On a miss, the replica returns its own row without caching it, since it may still be behind the latest commit. `PrimaryRead` and fallback to the primary bypass both caches and reuse the open transaction connection when present.

A custom selector declares `TechnicalService.Capability.SELECT_READ_SOURCE` and calls `event.call().useReadSource(ReadSource.primary())` or supplies `ReadSource.of(dataSource)`. Only one selector may bind to a query, in `before`, and it cannot also call `complete`. Using a pooled source inside a transaction that already holds a connection fails. The implementation owns the consistency decision.

### Accept a write now, commit it later

Some writes may be acknowledged as soon as they are safely recorded and committed a moment later: an audit entry, a usage record, a notification row. The S++ does not change. Which service runs this way is a technical decision, so APP names it. A compiler switch could not tell a business journal from any other write; an interception names the exact service.

A scenario records an entry:

```spp
Entity Entry { String ref; long amount; }
Contract Report short report { String ref; long amount; }
atomic calculate prepareEntry(Report, Entry) {
    entry.ref = report.ref;
    entry.amount = report.amount;
}
Scenario record(Report, Entry) {
    prepareEntry;
    transaction { insertEntry; }
}
```

Run as it stands, `insertEntry` commits inside the scenario's transaction. To accept the insert on local disk and commit it in the background, APP declares a technical service and intercepts the implicit insert before it runs.

```app
technical services { backgroundWrites; }
intercept insertEntry { before: backgroundWrites; }
```

PHY binds the class.

```phy
technical service backgroundWrites {
    implementation: "com.servpp.service.technical.DurableAsyncService";
}
```

The hook appends the call's arguments to a persistent log owned by the application, hands the call to a worker pool and lets the caller continue. The worker commits the insert in its own transaction and marks the log entry done. After a restart the unfinished entries run again without waiting for another call. Remove the binding and the same S++ runs again, with the insert committing in the caller's transaction. The hook changes when the row appears, never what the business means.

Know what you accept. The caller's acknowledgement means "recorded", not "committed". A later rollback or retry of the scenario cannot cancel an accepted call, and a read right after the call may not see the row yet. Delivery is at least once, so choose a key that is stable across business retries; a duplicate key is acknowledged as an insert that is already committed. The row must be self-contained: no quantum updates, no participant projections, no state that belongs to the caller. The portable binding covers a direct single-row insert with one serializable argument. Thread count, log directory and whether log writes are forced to disk are properties of the component (`spp.async.threads`, `spp.async.dir`, `spp.async.fsync`), not of APP. The log holds the arguments in plain text, so protect its directory like the database. Generated test fixtures wait for the background writes after each request, so the next assertion sees the row; production calls never wait.

This is the pattern for any change of execution: asynchronous, routed, answered from a cache. A technical service intercepts the one business service concerned, and nothing in S++ or in the compiler decides which service that is.

### Implementer: A Wrapper Below

An implementer is the opposite shape. The S++ declaration is the outward interface and its appearance is fixed; only the inner implementation is swapped. The declaration states the semantics, and whatever sits inside must honour them.

In this order book, each bid price has one queue. Orders within a queue are sorted by acceptance number.

```spp
domain orderbook;

Entity MarketAccount {
    String symbol;
    BookQueue[] bids ordered by price unique;
}

Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
}

Role QueueItem {
    long acceptNo;
}
```

The default collection is a ring. To change the storage, keep the S++ file and add these bindings to APP.

```app
domain orderbook;

bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" {
    step: "0.01";
    low: "50.00";
    slots: "10000";
};

bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" {
    capacity: "64";
};
```

`SteppedOrderedMap` stores prices on a grid. Here, 50.00 uses slot 0 and 50.01 uses slot 1. Prices outside the 10,000 slots or between ticks go into a sorted fallback. `MonotonicFifoRing` starts with room for 64 orders and grows as needed. Use it when acceptance numbers arrive in nondecreasing order. It rejects an insert whose key is lower than the last one.

A collection binding can be used on the quantum path. Run the same business tests with and without the APP bindings. To compare the library implementations with the default ring, run this test from the `spp-basic` checkout.

```sh
mvn -pl appframe -am -Dtest=SppLibCollectionsTest -Dsurefire.failIfNoSpecifiedTests=false test
```

### Choosing Between Them

| | Interceptor | Implementer |
|---|---|---|
| Position | Above the service, at its boundary | Below the declaration, inside |
| Changes | What goes in or out, where it runs, whether it runs | Only how the declared semantics are realised |
| Adds behaviour | Yes, a technical b*p | No |
| Quantum path | Observation only, with explicit compiler opt-in | Allowed |
| Correctness shown by | The technical b*p leaves the business result unchanged | Same business tests pass on default and bound implementation |

![Figure 23.2 — Interceptor above the service, implementer below the declaration](../figures/part-05-business-and-technology/23-interceptor-and-implementer.svg)

*Figure 23.2 — Interceptor above the service, implementer below the declaration.*

Use an interceptor when a technical concern must be added around a service; use an implementer when the declared semantics are right but the default representation is not the fastest for your workload.

With full separation, the contract between business and technology is the S++ declarations together with the business tests. Whether a swapped technical implementation is still correct, whether an implementer or an interceptor that must not change results, is decided by those tests. Test sufficiency therefore matters more than a quality metric: when every mutant of the business logic is caught by the tests, a technical swap that passes them cannot have altered the business, and that is the guarantee of decoupling.

## Optimization Must Honor Business Agreements

Display names may tolerate caching; payment cannot overwrite balances based on caches. Lists may return summaries, while returns need eligibility facts.

Business defines fact purposes and results; technology chooses strategies. It cannot omit checks or relax quantum bounds for speed or success rate. Freshness, recovery and outputs must honor agreements.

The next chapters discuss performance, security, reliable execution and governance. Facilities may reside in runtime, integration or adapters, without each becoming a remote microservice.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](../part-04-consistency-and-execution/22-generation-and-runtime.md) · [Next Chapter](24-performance-services.md)
