# Chapter 6 — Superposition, Commutativity and Entanglement

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

S++ borrows three words from quantum physics as *architectural analogies*, not claims of physical quantum computation. They describe how uncertain observations, additive deltas and conserved relationships affect transaction execution.

## Superposition: The Observed Value Is Not Fixed by One Delta

A query sees 1,000 USD and a quantum service settles a debit of 100 USD. If an independent debit of 200 also settles, a later observation may show 700 USD rather than 900 USD. Confirmation establishes whether this service's delta settled; observation establishes the balance at a particular point. Neither result implies the other.

Thus “superposition” denotes uncertainty of the observed value relative to an earlier read and the service's own delta. It does not mean that settlement itself can remain ambiguous after a confirmed outcome.

## Commutativity: A Conditional Result Property

For fixed deltas `d1` and `d2` on the same property, arithmetic addition commutes:

```text
(x + d1) + d2 = (x + d2) + d1
```

If both changes are admitted and settle under equivalent constraints, their *joint final value* is order-independent. This does **not** prove that every proposed execution order is admissible. For example, with balance 100, lower bound 0 and deltas −150 and +80, a sequential debit-first plan fails at −50 while the combined net change yields 30. Per-command net-bound checks and atomic decision boundaries therefore matter; Chapter 20 specifies the applicable runtime semantics.

Commutativity also does not allow arbitrary reordering of reads, validations, ordinary saves or failure-sensitive business decisions. Appendix B sets out the required independence and conflict conditions.

## Entanglement: Conservation Couples Effects

A transfer's debit and credit are coupled by a conservation requirement:

```text
Δsource + Δdestination = 0
```

Both parts must share the settlement outcome. This is the borrowed meaning of “entanglement.” It is a business invariant, not a physical quantum state. In inventory reservation, available decreases while reserved increases by the same quantity of the same item; dollars and items are separate conserved dimensions.

## Combining Quantum Commands

Two fixed transfers from A, one of 100 to B and one of 200 to C, may be represented by aggregate deltas:

```text
A: −300, B: +100, C: +200
```

Aggregation can reduce requests and allow an executor to make a coordinated decision, provided identity, bounds, conservation, atomic groups and failure semantics are retained. A mathematical equality of final sums alone does not authorize merging transactions with different contracts or independently significant results. Appendix D develops the execution mechanisms.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](05-quantum-services.md) · [Next Chapter](07-business-service-characteristics.md)
