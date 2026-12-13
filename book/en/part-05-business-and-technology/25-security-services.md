# Chapter 25 — Security Services: Encryption, Fingerprints, Access Control and Audit

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Security protects requests, stored facts and results. It is technical work, and it does not replace business rules: proving who a caller is does not prove that the caller may have a refund. This chapter places each security task in its layer.

## Protect Data in Transit and at Rest

A customer's address may travel between domains and be stored in several databases. Two different protections apply:

- **Transport encryption** (for example TLS) protects the address while it travels.
- **Field encryption at rest** protects it in the database and in backups.

Neither replaces the other. Both are chosen in APP and PHY. The business never handles ciphertext, never chooses keys and never calls a decrypt function; the scenario sees the plain address. Keys live in a dedicated key-management facility, and PHY supplies its endpoint and configuration. When keys are rotated or an algorithm is upgraded, the adapters change and the business meaning stays the same.

Order matters at the edges. Authentication and decryption happen before the business runs; output encryption happens after it. These steps depend on each other, so they cannot be reordered freely just because some business atomics may run in parallel.

![Figure 25.1 — Security tasks along one request; business eligibility stays in SPP](../figures/part-05-business-and-technology/25-security-layers.svg)

*Figure 25.1 — Security tasks along one request; business eligibility stays in SPP.*

## Fingerprints Identify Content; Integrity Protection Verifies It

A *content fingerprint* is a digest computed over a normalized form of a request, used to detect that its content changed. Example: a client sends request number R-17 to transfer 100. Later the same number R-17 arrives asking for 200. That is not a retry of the first request; it is a conflict. Comparing the stored fingerprint with the new one detects it (Chapter 26 uses this for idempotency).

Two rules make fingerprints useful:

- **Cover all relevant content**, including the parties, not just the amount. Otherwise "100 to Alice" and "100 to Bob" look the same.
- **Normalize consistently**, so that the same fields in a different order, or with different spacing, give the same fingerprint.

The request identity says *which* call this is; the fingerprint checks that its content matches the original.

A plain digest does not prove who sent the request. An attacker who can replace the content can also replace the digest. When the origin matters, use an authenticated check such as an HMAC or a digital signature. The integration layer verifies it, and SPP receives facts that are already verified.

Biometric fingerprints are a different thing: a means of authentication. If the business requires a verified identity, for example for a large withdrawal, that requirement and its result are business facts in SPP. The biometric check itself stays in the technical layer.

## Authentication, Permissions and Business Eligibility

Three questions, three answers:

|Question|Answered by|Example|
|---|---|---|
|Who is calling?|Authentication (technical)|The caller is the logged-in buyer M-1001|
|May this caller use this entry and see this data?|Access control (technical)|Buyers may call the refund entry, and only for their own orders|
|Is this activity allowed?|Business validation (SPP)|The order belongs to this buyer, was delivered, and the return deadline has not passed|

APP supplies the trusted identity and the technical protections. SPP expresses the relationships and qualifications. Petstore checks order ownership in SPP:

```spp
atomic check checkOrderOwner(Buyer, ShopOrder) {
    require(shopOrder.buyer == buyer, RejectionCode.ORDER_NOT_FOUND);
}
```

This check is only meaningful if `buyer` really is the caller. A Buyer object sent in the request body is not proof of identity, and a duplicate-click marker set by the browser is not authentication. The integration layer verifies the caller first and binds the trusted identity to the participant before the business runs. Note also the rejection code: a stranger's order is reported as not found, so the answer does not reveal that the order exists.

## Technical Access Control in `before`

Some entries are internal and may be called only by certain verified systems. A Java technical service can enforce this in the `before` stage (Chapter 23): it reads the trusted headers and rejects an unauthorized call before the business starts. APP selects the entries, PHY selects the implementation, and SPP contains no technical identity code.

A failure in `before` prevents the call. The call then goes to the `failure` stage with the original technical error. The trusted headers must already have been set by authentication; a value typed by a user can never become a credential. Ownership and payment eligibility stay SPP checks.

The event metadata contains no addresses, amounts or message contents. Field encryption, content fingerprints and masking therefore need data or communication adapters, not an interceptor. Interception can audit *calls*, but evidence that a transaction committed must come from the transaction and storage records.

## Output Control and Audit

An order detail page may show a full telephone number while an order list shows a masked one, such as `***-***-1234`. APP combines permissions, selected fields and masking. The same rules must apply to logs and replays, not only to normal responses.

There are two kinds of records:

- **Technical audit** records callers, entries, verification results and traces.
- **Business contracts** record parties, amounts and processing results.

A shared correlation identity links them, so a security inquiry and a business inquiry can each find what they need without exposing keys or unnecessary sensitive facts.

One facility can serve many scenarios. But algorithms, key management, authentication and permissions each need a real implementation and verified scope. This chapter does not claim that all security infrastructure is built into S++.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](24-performance-services.md) · [Next Chapter](26-reliability-services.md)
