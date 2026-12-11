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

New implementations implement `TechnicalService` and enter the runtime classpath. APP declares name and scope; PHY binds class and configuration. Chapter 27 builds a slow-call observer.

|Stage|When|Typical Use|
|---|---|---|
|before|Before business invocation|Technical access control and start recording|
|after|After normal return|Duration, validation result and completion recording|
|failure|When technical error propagates|Diagnostics and alerts|

`after` means normal method return, not validation acceptance or outer transaction commit. A reservation rejected and handled by fail can return normally and trigger after. Recording after alone cannot certify successful payment.

The interface exposes read-only service identity, kind, trusted headers, duration, validation result and technical error, not mutable participants. It directly supports observation and identity-based control. Data rewriting, query replacement or response changes need suitable adapters. Java capability can evolve while business ownership stays explicit. See the [interception protocol](../../references/app-technical-services.md).

## Two Ways to Separate Business from Technology

Chapter 12 separates the layers. Two mechanisms work across them, and they differ in where the technical part sits relative to the business service: one wraps it from above, the other from below. Both are declared in APP under `implementation`; business people read only SPP, and technical people write APP and the implementation classes.

### Interceptor: A Wrapper Above

An interceptor leaves the service's internals unchanged and adds technical behaviour at its input and output boundary. It can do four things:

- **Transform input or output**: encrypt a field, mask a card number.
- **Route**: send reads to a replica and writes to the primary, or choose a shard.
- **Short-circuit**: answer from a cache, or refuse a call that exceeds a rate limit.
- **Observe**: record metrics, audit trails and traces.

Why any business service can be intercepted follows from the S++ theory: all business decomposes into b*p, a behaviour applied to a participant. The behaviour of a technical concern is itself a b*p. Composing a technical b*p onto a business b*p yields a new, independent technical b*p, and the business b*p is not edited. Sharding, read/write splitting, caching and metrics are therefore compositions, not special language features.

One rule keeps this safe: a technical b*p must not change the business result. By default the quantum path cannot be intercepted, and attempting it is a compile error; an explicit option opens it for the cases that need it. The existing `before`, `after` and `failure` stages in the previous section are the observation subset of this mechanism.

<!-- TODO(A-400): add the APP syntax for binding an interceptor to a service or entity, the PHY class binding, and a worked example (read cache or read/write routing) once the interceptor feature is merged. Do not write syntax before then. -->

### Implementer: A Wrapper Below

An implementer is the opposite shape. The S++ declaration is the outward interface and its appearance is fixed; only the inner implementation is swapped. The declaration states the semantics, and whatever sits inside must honour them.

An order book is the standard example. Its bid side is declared in S++ as:

```spp
BookQueue[] bids ordered by price unique;
```

The declaration says the collection is ordered by price and holds one queue per price. It does not say how. The bound implementation can be:

- the default ordered map;
- an array indexed by integer, where index = price / tick, which suits a bounded price band;
- a HashMap plus a pointer to the best price, which suits sparse books where only the top of the book is hot.

The business text is identical in all three. Correctness does not rest on trust in the technical author: implementations come prebuilt in the system library, and equivalence is shown by running the same business tests against the default and the bound implementation. If the results are the same, the swap is accepted.

Because an implementer adds no behaviour, only the representation, it may sit in the quantum path, where an interceptor cannot by default.

<!-- TODO(A-402): add the APP syntax that binds a declared collection to an implementation, the list of prebuilt system-library implementations, the option names, and the test-comparison command, once the structure binding (branch feat/app-structure-impl) is merged. Do not write syntax before then. -->

### Choosing Between Them

| | Interceptor | Implementer |
|---|---|---|
| Position | Above the service, at its boundary | Below the declaration, inside |
| Changes | What goes in or out, where it runs, whether it runs | Only how the declared semantics are realised |
| Adds behaviour | Yes, a technical b*p | No |
| Quantum path | Compile error by default, opt-in option | Allowed |
| Correctness shown by | The technical b*p leaves the business result unchanged | Same business tests pass on default and bound implementation |

Use an interceptor when a technical concern must be added around a service; use an implementer when the declared semantics are right but the default representation is not the fastest for your workload.

With full separation, the contract between business and technology is the S++ declarations together with the business tests. Whether a swapped technical implementation is still correct, whether an implementer or an interceptor that must not change results, is decided by those tests. Test sufficiency therefore matters more than a quality metric: when every mutant of the business logic is caught by the tests, a technical swap that passes them cannot have altered the business, and that is the guarantee of decoupling.

## Optimization Must Honor Business Agreements

Display names may tolerate caching; payment cannot overwrite balances based on caches. Lists may return summaries, while returns need eligibility facts.

Business defines fact purposes and results; technology chooses strategies. It cannot omit checks or relax quantum bounds for speed or success rate. Freshness, recovery and outputs must honor agreements.

The next chapters discuss performance, security, reliable execution and governance. Facilities may reside in runtime, integration or adapters, without each becoming a remote microservice.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](../part-04-consistency-and-execution/22-generation-and-runtime.md) · [Next Chapter](24-performance-services.md)
