# Chapter 24 — Performance: Caching, On-Demand Data and Optimisation Layers

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Performance work in S++ never edits the business source. This chapter covers four techniques: observing where time goes, caching repeated reads, loading and returning only the facts that are needed, and the three layers where optimisations may live. Chapter 11 explains why the size of business services does not have to change for any of them.

Not everything here is finished. Observation and answering from a cache work today. General response projection, compiler pruning of unused role facts and multilevel caches are designs; each section says which is which.

## Observe Performance Before Choosing an Optimization

Measure first. A slow order may be slow because of product reads, stock settlement or saving. A technical service bound in APP to the `after` and `failure` stages (Chapter 23) records each query's and scenario's name, duration and faults, and shows which one dominates. No timing code enters SPP. A Java collector can feed an existing metrics system through PHY. Chapter 27 builds such an observer.

Interceptors can read copies of participant facts, and in `before` they can answer a call with a saved response, which skips the call (Chapter 23). They cannot modify participants. Field selection and response projection therefore belong in query, repository or output adapters.

## Caches Reduce Repeated Access

A cart with ten lines may need the same product facts several times, and the product domain may be in another process. Caches avoid repeating those reads. There are three scopes:

|Cache|Lives for|Saves|
|---|---|---|
|Request cache|One call|Repeated reads of the same product inside one scenario|
|Process cache|Many requests in one application instance|Reads of slowly changing facts, such as product names and categories|
|Shared cache|Many application instances|Reads of the source domain across the whole deployment|

The scenario does not change. It still calls the role query, for example the product find. When the cache has the facts, it completes them; when it does not, the query runs. Nobody writes "cache first, database next" in a scenario.

Three rules keep a cache honest:

- **The key covers identity, loaded fields and version.** A cached entry that has a product's name does not necessarily have its price and status.
- **Freshness follows purpose.** A product name shown on a page may be a few minutes old. A price used to settle an order must come from an authoritative source.
- **Balances are never settled from a cache.** A cached balance may be shown, or used to prepare a request, but the settlement checks the real value (Chapter 20).

![Figure 24.1 — Three cache scopes around an unchanged role query](../figures/part-05-business-and-technology/24-cache-scopes.svg)

*Figure 24.1 — Three cache scopes around an unchanged role query.*

## Cache a Table by Key in APP

A table that is read by primary key far more often than it is written, such as rates, fees or product facts, can name a cache in its APP mapping. The scenario still calls the same find. The generated code answers from the cache when it can.

```app
tables entities {
    table FEE(Fee) {
        readCache: caffeine;
        primarykey(Fee.code);
    }
}
```

The default is no cache. The value names where the rows are kept: `invocation` (the rows one scenario call has already read), `caffeine` (all calls of this process) or `valkey` (all processes that share one server). Size, time-to-live and server address stay in the cache component's own configuration. The rules that keep it honest are the ones above, made mechanical:

- **A commit invalidates what it wrote.** On the native target the table gets a new epoch, so a row read before the commit is never found after it. On Spring the commit evicts the primary keys the transaction wrote, and other keys of the table stay cached; the table's cached queries are dropped, and a write whose key is not known (bulk SQL, or an insert whose generated key the driver did not return) drops the whole table. A rollback invalidates nothing.
- **A transaction sees its own writes.** Until it commits, it neither reads from the cache nor fills it for a table it has written.
- **Locked reads never use the cache, and quantum values are never cached.** A `for update` read goes to the database. A table that owns quantum fields can cache its ordinary columns, but the quantum values are always read through the quantum store, also on a cache hit.
- **Only S++ writers are tracked.** A row changed by hand or by another system appears after the time-to-live, so such a table should not be cached.
- **A per-process cache sees only its own process's writes.** An invalidation reaches the instance that wrote. A cache that also remembers absent keys can hide a row that another process or hand-written SQL inserted until the time-to-live ends, and a transfer from this process may meanwhile fail with `PERSISTENCE_NOT_FOUND`. Do not put a per-process `caffeine` cache on a table whose rows other processes insert and this process must see at once.

The table needs a primary key and the default version-column concurrency.

## On-Demand Queries Reduce Read Sets

A role can expose many facts while one service needs only a few. Because the compiler sees every service that uses a role, it can work out which facts are actually needed, and the query can fetch only those. This is a design (Appendix C13), not a finished feature.

Example: Buyer has a name, an avatar, an address and a tier. The discount calculation needs only the tier; placing an order also needs the address. The role stays Buyer, but each scenario loads less.

Retain identity, internal baselines and loaded-property markers. An unloaded address must not become an empty saved address. Partial loading and saving need a protocol, not merely shorter SQL.

## On-Demand Responses Reduce Output Sets

What a calculation needs and what a page should show are different. A quotation may use the address and all pricing facts, but the page shows only names, quantity, unit price and total.

APP can define output sets per entry: order summaries, detailed lines, or payment receipt and system result. Roles and contracts retain meaning; output adapters select allowed needed fields.

Queries determine retrieval; response selection determines disclosure. Internal sensitive facts need not reach the page. Selection must cooperate with permissions, masking and replay.

Today the generated web interfaces mainly return the completed input objects and the result information; APP `@payload` mappings (Chapter 22) already choose the response fields of an endpoint. General projection, role-use query pruning and multilevel caches still need implementation and verification. Appendix C13 states the conditions they must meet.

## Batching and Execution Paths

Reads of independent goods can be batched or run in parallel (`parallel { }` in a scenario). Quantum services can merge requests into one command. Ordinary updates that are ready can save at the same time (`ordinaryUpdates: PARALLEL`, Chapter 19).

Calculations and checks normally run in the scenario's own process, so small work costs no network call. Compressing large payloads saves bandwidth but costs encoding time; decide by measurement.

Measure the whole request: total time, how much is read and returned, cache hits and calls to the source domain. A list that becomes faster by returning less may cause many detail reads later, and then the data sets need adjusting. Appendix C describes experiments.

## What Limits Throughput

Most of a business system can be scaled out by adding machines. Queries can run on read replicas or a distributed database. Ordinary writes, such as orders, authorization records and logs, are partitioned by key. One part cannot be split this way: the conserved update of a quantum group. Bounded transfers on a shared position must be decided against its one current value.

Take a card authorization:

1. Read the card and its limits (a read replica can answer).
2. Check the rules (any instance can do it).
3. Move the amount from available credit to a hold (a quantum update).
4. Store the authorization record (a partitioned table).

Steps 1, 2 and 4 grow with more instances and more partitions. Step 3 sets the ceiling for the whole system. The authorization record stays an ordinary business entity; it is not folded into the quantum log, so it can be partitioned like any other table.

Two consequences follow. A single-node benchmark of one business service does not measure the system's throughput, because its scalable parts were not scaled. And performance work belongs first to the quantum core, such as the standard quantum store in the application database or QService, while the rest is a deployment choice made in APP and PHY: partitions, replicas and instance counts.

## Optimisation Layers

Performance work never edits business source. It happens in three places:

|Layer|What it may do|Example|
|---|---|---|
|Compiler, general|Lowerings that S++ semantics already grant to every program|Decimals by declared precision: up to 18 digits as a scaled `long`, up to 38 as an exact 128-bit value, wider as BigDecimal; overflow is an error, never a wrap|
|APP selection|Representation and structure choices for one application|`decimal default (32,14) as long128;`, `bind BookQueue.items : ring;`, a push group (Chapter 22)|
|Platform library referenced from APP|A general structure supplied by the platform (QService platform libraries are S++ Enterprise components), loaded by a versioned identifier|`sink orderPool using "qservice.order-book/1" { ... }`, an order-book index for an ordered row pool|

![Figure 24.2 — Where an optimisation may live; the business source never changes](../figures/part-05-business-and-technology/24-optimisation-layers.svg)

*Figure 24.2 — Where an optimisation may live; the business source never changes.*

The compiler applies only what the language grants. A field that is too wide for a fast path is reported, not narrowed: precision is a business or APP decision. A structure the language does not imply, such as a columnar layout, is not introduced by the compiler; it must be selected in APP or supplied by a platform library. A platform library is general: the order-book sink serves any pool whose named queries read an ordered collection by partition, side, status and price, and the same checked queries run on the general index when the library is absent.

Hand-written versions are useful as lower bounds for estimating what remains, not as published results. Chapter 38 reports generated-code measurements together with the hardware they ran on.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](23-separation-benefits.md) · [Next Chapter](25-security-services.md)
