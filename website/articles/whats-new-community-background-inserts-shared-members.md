# What's New in S++ Community: Durable Background Inserts, Shared Collection Members and a Native Read Cache

These changes reached the public spp-basic repository on 18 and 19 December 2026. They are part of S++ Community, and each is selected in APP or PHY, so the S++ source of an application does not change. The [SDK user guide](/sdk/user-guide/) and the [tutorial](/tutorial/) remain the reference for exact behaviour.

## Durable background inserts

A technical service can now accept a single-row insert on local disk and let the row appear a little later. The caller's transaction does not wait for the database commit. Bind the service as a `before` hook on the insert in APP and give its implementation in PHY:

```app
technical services { backgroundWrites; }
intercept insertEntry { before: backgroundWrites; }
```

```phy
technical service backgroundWrites {
    implementation: "com.servpp.service.technical.DurableAsyncService";
}
```

The generated native Java application and the Spring MyBatis target both support the binding. The service appends the call arguments to a private log, acknowledges the caller, and a worker commits the insert in its own transaction. Pending calls are replayed when the application starts and failed attempts are retried with a backoff. A later rollback of the calling scenario cannot cancel an accepted call.

The business logic stays as written. The binding is an execution choice made by a technical service that intercepts the business service, so the same S++ also runs without it. Three points matter when you use it:

- Delivery is at least once. A duplicate key is treated as an already committed insert, so every unique constraint must identify the same logical write.
- A read that follows may still see the old data until the worker has committed.
- The binding covers a direct single-row insert with one serializable argument. The row must be self-contained: no quantum updates, no participant projections and no state scoped to the caller.

The directory of the log and the worker count are set with JVM properties (`spp.async.dir`, `spp.async.threads`). Forcing log writes to disk (`spp.async.fsync`) is on by default. Switching it off removes the power-loss guarantee.

## Participant collections stored as shared members

A role can now be a member of several arrays at once on the local JDBC targets (native Java and Spring MyBatis). For example, a customer can hold `Hold[] holds ordered by eventNo unique` while a schedule keeps `Hold[] queue ordered by expiresAt`. The compiler stores one member row and one ordered link per owning array, so a keyed lookup on the unique member key reads only the requested link and member.

- Quantum transfers, invocation bounds and `first` lookups resolve against the member's identity, also when the role is played or projected from another participant. A bound rejection rolls the whole transaction back.
- Removing the last link retires the member row at commit. A rollback restores every link and balance.
- An APP table can name the member table and key. `number(Hold.eventNo, "EV") place;` assigns a missing string key on insert.
- An optional `bind Schedule.queue implementation "spp.lib.LinkedOrderedQueue" { };` selects a linked queue that keeps insertion order for equal order keys.

The local layout currently needs single-column keys.

## Read cache on native Java

`readCache: caffeine` on a table already served primary-key reads. On the native Java target, with eventual consistency, it now also serves single-table repository queries that take no row lock. Primary-key rows and query results share one table epoch, so a committed write invalidates both. Locked reads and reads inside a transaction that has written the table never use the cache. The Spring MyBatis target behaves the same way. The appendix on APP keys and targets in the book lists the preconditions: versioned tables with scalar columns, and quantum tables are never cached.

## Spring MyBatis fixes

- A selected string keeps its length: the generator can tell the length of a selected string from the count of a projected collection.
- A scenario declared private is tested through the test-only participant endpoint even when APP declares a payload mapping. Unit calls with collection arguments now check the collection after the call, including its size and case-bound expectations.

## Bounded retry also covers duplicate keys

When an insert fails with `PERSISTENCE_ALREADY_EXISTS` in a step that qualifies for the bounded optimistic retry (a read followed by a versioned write or a quantum transfer), the step is read and planned again within the same `@optimisticRetry` budget. A duplicate that is no race reaches the caller unchanged after the budget.
