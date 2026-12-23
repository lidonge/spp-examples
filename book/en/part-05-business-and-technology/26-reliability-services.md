# Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

A repeated request must not repeat its business effect. Four different problems hide behind "repeated", and each has its own protection:

|Problem|Example|Protection|
|---|---|---|
|The same request arrives twice|The page retries a payment whose answer was lost|Idempotency: request identity|
|Two requests do the same thing by accident|A double click sends "add to cart" twice|Duplicate guard: a time window|
|Two different requests compete|Two clerks edit one profile|Optimistic locking (Chapter 19)|
|Nobody knows whether a request committed|A timeout|Confirmation before retry|

## Idempotency Identifies the Same Request

A payment of 100 dollars settles, but the answer never reaches the page. The page sends the request again. The second attempt must return the first result, not debit the buyer again.

The current remote-update protocol identifies a request by three things: the caller, the caller's serial number for this request, and the target service. Then:

1. The first request with serial S-501 is registered as *running*, executes and is registered as *completed* with its result.
2. A retry with S-501 and the same content gets the original participant facts and result back. Nothing executes again.
3. A request with S-501 but a different amount or payee is a conflict and is rejected (Chapter 25 explains content fingerprints, one way to make this comparison).
4. A request whose outcome is not yet clear is registered as *recovery needed*, not simply as "seen".

![Figure 26.1 — One request identity, four outcomes](../figures/part-05-business-and-technology/26-idempotency-outcomes.svg)

*Figure 26.1 — One request identity, four outcomes.*

The serial number is not the order number. One order goes through many activities, such as payment, shipping and refund, and each call has its own serial. A retry must reuse the serial of the original call. A client that creates a new serial on every retry makes the same payment impossible to recognize.

## Duplicate Guards Identify Repeated Operations

Idempotency recognizes one request sent twice. A duplicate guard recognizes two *different* requests that look like one accidental action. A double click on "add to cart" produces two requests with two serials; idempotency treats them as different, but the buyer meant one.

APP declares which facts identify such a duplicate and for how long, for example "same buyer, same goods, same quantity within 2 seconds". After the window ends, the same addition can be legitimate again: the buyer may really want two. So the rejection must never be permanent.

Whether an order can be paid again is SPP business eligibility. Expired technical windows do not make it payable or imply no previous settlement. Both protections cooperate.

For quantum settlement in S++ Community, the JDBC journal compares a versioned SHA-256 fingerprint of the request: the same key with the same request returns the saved receipt, and a changed expression, operand or bound is rejected with `IDEMPOTENCY_PAYLOAD_MISMATCH` (Chapter 20).

Current remote idempotency and UI guards are separate. Local calls do not repeat transport registration; quantum deduplication belongs to its backend. Queries do not replay through the update protocol; query caches are distinct. See [call idempotency](../../references/app-call-idempotency-and-duplicate-guard.md).

## Optimistic Locking Protects Competition Between Different Requests

Two legitimate edits of one profile are not duplicates, but they can still collide when both start from the same old facts. Conditional updates compare the query baseline and reject a write after a newer version (Chapter 19). Quantum services apply deltas and check the real bounds at settlement (Chapter 20).

So three mechanisms protect three different things: deduplication protects against repeated calls, versions against competing overwrites, and quantum settlement against wrong amounts under competition. One duplicate key cannot do the work of all three.

## Confirm Outcomes Before Retrying

A timeout may mean the work never committed, or that it committed and only the confirmation was lost. APP looks up the original execution by its identity, or keeps it in recovery status. Repeating a whole uncertain scenario with a new identity can debit twice or accept twice.

A retry is safe when the system has confirmed that everything was restored and no independent stage committed. If completion is partial or unknown, the original request's recovery continues instead. Quantum inverses are automatic; ordinary restoration follows version contracts; business handling follows rules. Part IV, Chapter 21, distinguishes them.

Retries need deadlines, limits and backoff. Exhaustion does not create a compensation policy; preserve evidence and enter defined technical handling.

## Interceptors Observe; Execution Protocols Confirm

Java services can correlate request identity, target and failures. Scenario entry events may include idempotent replay; if replay does not execute atomics, it produces no repeated atomic execution events.

Two entry events do not prove two debits; atomic after does not prove outer commit. Registration, journals and receipts establish actual duplication.

Current after/failure are observation stages, and failures do not replace original results/errors. There is no arbitrary retry, result mutation or independent commit callback. failure must not simply rerun payment. Execution protocols retain confirmation and reversal responsibility; interception supplies diagnostics.

## Durable Records Survive Restart

Memory-only registration can forget requests after restart. Required update recovery uses durable identities and results coordinated with actual settlement.

The framework supports two stores for request registrations: a memory store, which is fast but forgets on restart, and a JDBC store, which survives restarts. Unknown or partially committed records cannot expire into brand-new requests. Split zero creation also uses durable technical tasks rather than new business compensation. Central strategies keep scenarios focused on results rather than rewritten retry protocols.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](25-security-services.md) · [Next Chapter](27-operations-and-evolution.md)
