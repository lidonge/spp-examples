# Chapter 23 — Benefits of Separating Business and Technology

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Technical capabilities should be reusable without changing business contracts. Chapter 12 defines the layer boundaries; this chapter shows how APP interception and PHY bindings implement that separation. It ends with the two mechanisms behind it: the interceptor, a wrapper above a service, and the implementer, a wrapper below a declaration.

## Review, Adaptation and Reuse

A discount change belongs to SPP; a new customer endpoint belongs to APP/PHY. A replacement provider must preserve facts, effects and failure semantics, not merely types: timeout cannot become “not found.”

Shared request identification, encryption, tracing and throttling reduce duplicated technical implementations across orders, reservations and funding. Configuration selects the scope; implementation and verification establish the guarantees.

## Bind Java Technical Services Through APP Interception

Capabilities need not all be built into the compiler. Technical developers can implement Java services and bind them around scenario or atomic calls. SPP remains business; APP chooses targets and stages; PHY chooses classes and parameters.

To record all shop-service durations without modifying each payment, order or query, Petstore's [technical APP](../../../demos/petstore/src/main/spp/petshop/technical-services.app) declares:

```app
technical services { invocationTrace; }
intercept services {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}
```

`invocationTrace` names a capability. `intercept services` matches all generated services in this domain, including scenarios, ordinary CRUD and quantum services. `intercept scenarios` limits it to scenarios; `intercept findBuyer, reserveShopPet` selects named services. This is a technical binding, not a business call to a logging atomic service.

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

The interface exposes read-only service identity, kind, trusted headers, duration, validation result and technical error, not mutable participants. It directly supports observation and identity-based control. Data rewriting, query replacement or response changes need suitable adapters. Java capability can evolve while business ownership stays explicit. See the [interception protocol](../../references/app-technical-services.md).

## Two Ways to Separate Business from Technology

A service hook wraps a business call from above. APP selects the call and the stage, and PHY names the technical class. A collection implementer works below a declaration. APP selects the data structure that will hold the collection.

### Interceptor: A Wrapper Above

An interceptor leaves the service's internals unchanged and adds technical behaviour at its input and output boundary. The design covers four uses:

- **Transform input or output**: encrypt a field, mask a card number.
- **Route**: send reads to a replica and writes to the primary, or choose a shard.
- **Short-circuit**: answer from a cache, or refuse a call that exceeds a rate limit.
- **Observe**: record metrics, audit trails and traces.

Why any business service can be intercepted follows from the S++ theory: all business decomposes into b*p, a behaviour applied to a participant. The behaviour of a technical concern is itself a b*p. Composing a technical b*p onto a business b*p yields a new, independent technical b*p, and the business b*p is not edited. Sharding, read/write splitting, caching and metrics are therefore compositions, not special language features.

The wrapper must preserve the business result. With the service hooks shown above, a read-cache handler can check for a hit in `before`. On a hit it can call `event.call().complete(cachedResponse)` to return the saved response. On a miss it lets the read run.

**Planned (A-400).** A general wrapper that can rewrite service inputs or outputs is planned, with explicit opt-in for the quantum path.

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
| Quantum path | Explicit opt-in planned for the general wrapper | Allowed |
| Correctness shown by | The technical b*p leaves the business result unchanged | Same business tests pass on default and bound implementation |

Use an interceptor when a technical concern must be added around a service; use an implementer when the declared semantics are right but the default representation is not the fastest for your workload.

With full separation, the contract between business and technology is the S++ declarations together with the business tests. Whether a swapped technical implementation is still correct, whether an implementer or an interceptor that must not change results, is decided by those tests. Test sufficiency therefore matters more than a quality metric: when every mutant of the business logic is caught by the tests, a technical swap that passes them cannot have altered the business, and that is the guarantee of decoupling.

## Optimization Must Honor Business Agreements

Display names may tolerate caching; payment cannot overwrite balances based on caches. Lists may return summaries, while returns need eligibility facts.

Business defines fact purposes and results; technology chooses strategies. It cannot omit checks or relax quantum bounds for speed or success rate. Freshness, recovery and outputs must honor agreements.

The next chapters discuss performance, security, reliable execution and governance. Facilities may reside in runtime, integration or adapters, without each becoming a remote microservice.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](../part-04-consistency-and-execution/22-generation-and-runtime.md) · [Next Chapter](24-performance-services.md)
