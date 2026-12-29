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

A payment of 100 dollars settles, but the answer never reaches the page. Before sending the payment again, the page needs to know how the service recognises a retry.

A remote update is identified by three things. Keep the same caller, the same serial and the same target service. Check that request protection is enabled for this call and that the record is still within its retention period. Here is how a backend that saves replies and checks the input handles the payment.

1. The first request with serial S-501 claims that identity. The service runs and saves the completed result.
2. A retry with the same identity and the same input gets the saved reply while the record is retained.
3. With the same identity but a different amount or payee, the input no longer matches. The service rejects the request (see Chapter 25 on fingerprints).
4. If the outcome is still uncertain, check the original payment. Keep its identity for recovery.

![Figure 26.1 — A protected request with a backend that saves the reply](../figures/part-05-business-and-technology/26-idempotency-outcomes.svg)

*Figure 26.1 — A protected request with a backend that saves the reply.*

With DTM a retry under the same key after a successful saga can return `SPP_REQUEST_ALREADY_COMPLETED`. Look up the receipt.

While the earlier saga is still unresolved, DTM can return `SPP_OUTCOME_UNKNOWN`. Keep the original request identity for recovery.

Without a request coordination provider, native code runs the call directly. The payment can run twice even with the same serial. If the client omits `X-SPP-Request-Serial`, the native web server generates a fresh serial for each call.

The serial number is not the order number. One order goes through many activities, such as payment, shipping and refund, and each call has its own serial. A retry must reuse the serial of the original call. A client that creates a new serial on every retry makes the same payment impossible to recognize.

## Duplicate Guards Identify Repeated Operations

Idempotency recognizes one request sent twice. A duplicate guard recognizes two *different* requests that look like one accidental action. A double click on "add to cart" produces two requests with two serials; idempotency treats them as different, but the buyer meant one.

APP declares which facts identify such a duplicate and for how long, for example "same buyer, same goods, same quantity within 2 seconds". After the window ends, the same addition can be legitimate again: the buyer may really want two. So the rejection must never be permanent.

Whether an order can be paid again is SPP business eligibility. Expired technical windows do not make it payable or imply no previous settlement. Both protections cooperate.

A scenario can also declare an APP `idempotency key(...)` for a business identifier such as a delivery reference. The runtime checks it on entry. A completed duplicate within the window gets a result code, by default `REQUEST_DUPLICATE`, or a configured acknowledgement. An unresolved claim can return `REQUEST_RECOVERY_REQUIRED`. A known key past its deadline returns `REQUEST_EXPIRED`. These responses leave the original payload out of the reply.

For quantum settlement in S++ Community, the JDBC journal compares a versioned SHA-256 fingerprint of the request: the same key with the same request returns the saved receipt, and a changed expression, operand or bound is rejected with `IDEMPOTENCY_PAYLOAD_MISMATCH` (Chapter 20).

Remote request protection and UI guards are separate. A local call has no separate remote registration. The quantum store has its own rules for retries. Queries do not replay through the update protocol. Query caches are distinct. See [call idempotency](../../references/app-call-idempotency-and-duplicate-guard.md).

## Optimistic Locking Protects Competition Between Different Requests

Two legitimate edits of one profile are not duplicates, but they can still collide when both start from the same old facts. Conditional updates compare the query baseline and reject a write after a newer version (Chapter 19). Quantum services apply deltas and check the real bounds at settlement (Chapter 20).

So three mechanisms protect three different things: deduplication protects against repeated calls, versions against competing overwrites, and quantum settlement against wrong amounts under competition. One duplicate key cannot do the work of all three.

## Confirm Outcomes Before Retrying

A timeout may mean the work never committed, or that it committed and only the confirmation was lost. APP looks up the original execution by its identity, or keeps it in recovery status. Repeating a whole uncertain scenario with a new identity can debit twice or accept twice.

A retry is safe when the system has confirmed that everything was restored and no independent stage committed. If completion is partial or unknown, the original request's recovery continues instead. The runtime attempts to reverse compensable transfers; ordinary restoration follows version contracts; business handling follows rules. Part IV, Chapter 21, distinguishes them.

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
