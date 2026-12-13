# Chapter 7 — Queries, Calculations, Validations and Ordinary Updates

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Besides quantum updates, there are four kinds of atomic service. They read, derive, judge and store business facts. Each kind is allowed a narrow set of effects. This prevents hidden side effects: a reader who sees `checkOrderOwner` knows it cannot change data, and a reader who sees `priceLine` knows it cannot touch the database. It also lets tools see what each step of a scenario needs and produces.

| Kind | Reads stored data | Changes facts in memory | Stores data | May call |
|---|---|---|---|---|
| Query | Yes | Fills in the participant's facts | No | Nothing |
| Calculation | No: uses facts already loaded | Yes | No | Other calculations only |
| Validation | No: uses facts already loaded | No | No | Nothing |
| Ordinary update | No | No | Yes | Nothing |

Only a scenario combines them.

## Query: Confirm Existing Facts

A query loads the facts of a participant. Every entity and role gets built-in queries such as `findBuyer`; the technical layers (APP and PHY) decide which table or remote system the facts come from. The business source only says `findBuyer;`.

A query distinguishes two outcomes that are easy to mix up. "The buyer does not exist" is a business answer: the scenario may reject the request, or may register a new buyer. "The customer database is not reachable" is a technical failure: the request cannot be answered at all. A scenario states which participants must exist with `identify(buyer);`.

Two queries can run at the same time when neither needs the other's result. The scheduling rules appear in Part II and Appendix B.

## Calculation: Derive Prepared Results

A calculation uses facts that are already loaded and writes derived results. The pet store prices an order line like this (from the [pricing source](../../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp)):

```spp
atomic calculate priceLine(OrderLine) {
    orderLine.amount = (orderLine.unitPrice * orderLine.quantity).roundHalfUp(2);
}
```

A calculation does not read the database, does not validate, does not save and does not start a scenario. The one exception to "atomic services never call each other" is that a calculation may call another calculation. The order quotation calls `priceLine` for every line, then adds up the subtotal.

Calculation calls must not form a cycle, directly or indirectly. Loops over lines are allowed, but a loop that repeats a formula until it converges must have a rule that ends it. If a calculation needs facts that are not loaded yet, the scenario must query them first; if it needs a precondition (for example, a valid membership), the scenario must check it first.

## Validation: Control Execution

A validation, written `atomic check`, judges whether execution may continue. It never changes facts. This is the pet store's funding amount check:

```spp
atomic check checkFundingAmount(WalletFundingAgreement) {
    require(walletFundingAgreement.amount > 0, RejectionCode.INVALID_FUNDING_AMOUNT);
}
```

`require` names the condition and the business rejection code returned when it fails.

What a failed check stops depends on where the scenario places it:

- Directly inside a `transaction { }` block, a failed check rolls back the whole transaction.
- Inside a nested `serial { }` block, it ends only that block. The rest of the transaction continues.
- Written as `checkSomething, breakTransaction;`, it rolls back the whole transaction from any depth.

So the same check can be a hard stop or a soft one, depending on the scenario. [Chapter 15](../part-03-the-spp-language/15-atomic-services.md) shows the exact rules with examples.

A validation does not call other validations or scenarios. Calculations work out amounts; validations decide whether the prepared conditions allow the activity to continue.

## Ordinary Update: Save Complete Facts

Ordinary updates are built-in: every entity and role has `insertX`, `updateX` and `deleteX`, and application authors never write their bodies. They store descriptive facts or a status, using facts prepared earlier by queries, calculations and quantum updates. They do not hide extra queries or calculations.

Inside a transaction, the generated execution plan settles quantum updates before ordinary saves. In the pet store's payment, the money moves first, and only then is the order marked paid and the receipt saved. If some facts can only be prepared after settlement (for example, a receipt that records the settled amount), a serial step prepares them before the save. Saves that are fully prepared and independent can then run concurrently.

![Figure 7.1 — The execution plan: preparation before the transaction; inside it, quantum settlement first, then the ordinary saves](../figures/part-01-roles-and-services/07-execution-plan.svg)

*Figure 7.1 — The execution plan: preparation before the transaction; inside it, quantum settlement first, then the ordinary saves.*

This freedom inside one transaction is not protection between requests. If two separate requests update the same order at the same time, the runtime must still detect or prevent the conflict; Part IV covers that.

## Scenario: The Only Composition Layer

Atomic services each keep one responsibility. Scenarios combine them and express the dependencies, the serial and parallel groups, the transaction boundaries and the completion rule. An order payment scenario queries the buyer and the order, checks the terms, calculates the amount due, settles the money and then saves the order and the receipt. The save cannot start before its inputs exist.

These rules let a reader find every business decision and every side effect quickly: decisions are in checks, numbers are in calculations, stored changes are in updates, and the order of everything is in the scenario. The language forms are specified in Chapters 15 to 17; dependency analysis, concurrency and deployment are developed in Part II.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](06-composition-and-conservation.md) · [Next Chapter](08-polymorphism-and-separation.md)
