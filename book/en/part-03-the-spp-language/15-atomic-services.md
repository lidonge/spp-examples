# Chapter 15 — Atomic Services: Query, Check, Calculate, Update and Quantum Update

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Part I described the categories of atomic service. This chapter shows how each one is written in SPP. The ordinary business atomic services are query, check, calculate and update: they retrieve facts, judge conditions, form candidate results and apply changes. A fifth form, the quantum update, moves conserved quantities. Scenarios combine them into complete activities (Chapter 17).

| Service | How it is written | Body written by you? |
|---|---|---|
| Query | Built-in `findX`, or `atomic query` bound in APP | No |
| Check | `atomic check name(...) { require(...); }` | Yes |
| Calculate | `atomic calculate name(...) { ... }` | Yes |
| Ordinary update | Built-in `insertX`, `updateX`, `deleteX` | No |
| Quantum update | `quantum update name(...) { a -> b : amount; }` | Yes |

## Parameters Are Types; the Body Uses Short Names

A service signature lists participant types only, as in `(Buyer, Goods, StockLine[])`. You do not name the parameters. The body refers to each participant by a **short name**: the type name in lower camel case, so `buyer`, `goods` and, for an array, `stockLines`. A type can declare its own short names, for example `Entity ExternalLoss short loss, losses`; the second name is the array form.

Writing a parameter name (`f(Account a)`) is a compile error, and so is a short name used twice in one signature. A type appears once per shape: a scalar and an array of the same type may appear together (a selector and its result list), but two scalar records of one entity need two roles, such as Origin and Dest (Chapter 3).

When a scenario calls a service without arguments, the compiler matches each parameter to the scenario's participants by type and by array dimension. The match must be unique; if it is ambiguous, the call must pass the participant explicitly.

## Queries Complete Facts

Ordinary queries are built in. A scenario calls `findBuyer` and similar services directly; APP and PHY fetch the facts and fill in the participant. You do not declare standard queries.

A query has no return value in the business source. You do not write `buyer = findBuyer()`. Instead, `findBuyer;` fills in the `buyer` participant that the scenario already has. Whether the buyer was found is execution state, checked with `identify(buyer);`. It is never guessed from whether some fields happen to be filled.

A query need not load the whole role chain. Property analysis and caching can reduce what is read, as described in [Chapter 11](../part-02-service-cooperation/11-deployment-granularity.md).

When other participants supply the lookup values, the query lists them with `by`. The target's key fields are taken from the listed participants through their take mappings, or from a field set to a constant:

```spp
Role Book { String code; int edition; }
Role Selection { String requestedCode; }
take Selection as Book { String code = requestedCode; }

readonly Scenario readSelectedBook(Book, Selection) {
    findBook by selection, book.edition = 3;
}
```

APP declares `Book.code` and `Book.edition` as the primary key. The code comes from `selection.requestedCode`, through the `take` mapping; the edition comes from the constant 3. Each key field needs exactly one source, and the compiler checks the take relation and the field types.

Lists, totals and history are also queries: an `atomic query` service declared in SPP without a body, and mapped to SQL in APP. They are never calculations over rows loaded one by one.

## Checks Decide Whether to Continue

A check reads facts and states requirements with `require`. It never changes a participant. `require(condition, code)` fails with the business rejection code when the condition is false.

What a failing check stops depends on where it stands. A failing check ends its enclosing **bare block**. A bare block is an explicit `serial { }` or `parallel { }`, a `transaction { }`, or a failure handler. The bodies of `if` and `else` do not count: a check inside an `if` ends the bare block around that `if`, at any depth of nesting.

An example shows the three cases. A transfer may carry an optional fee:

```spp
Scenario transferWithFee(Origin, Dest, Transfer) {
    positiveAmount;
    transaction {
        withinDailyLimit;
        move bounds { origin.cash: [0, null]; };
        serial {
            feeApplies;
            chargeFee bounds { origin.cash: [0, null]; };
        }
    }
}
```

| If this check fails | What happens |
|---|---|
| `positiveAmount` (outside the transaction) | The scenario stops before anything is changed |
| `withinDailyLimit` (directly in the transaction) | The whole transaction rolls back; no money moves |
| `feeApplies` (inside the extra `serial { }`) | Only that block ends: no fee is charged, but the transfer itself commits |

![Figure 15.1 — What a failing check stops depends on the bare block around it](../figures/part-03-the-spp-language/15-check-scope.svg)

*Figure 15.1 — What a failing check stops depends on the bare block around it.*

To make the fee check a hard stop from inside the nested block, write `feeApplies, breakTransaction;`. The form `check, breakTransaction` rolls back the whole transaction from any depth.

A visible check makes the admission rule clear to readers. But a check that reads a balance does not protect it: by the time the money moves, the balance may have changed. Quantum bounds are enforced at settlement (see below), not by earlier balance reads.

## Calculations Prepare Results

A calculation changes candidate facts through formulas. It may call other calculations, but not queries, checks, updates or scenarios, so it cannot hide side effects.

```spp
atomic calculate priceLine(OrderLine) {
    orderLine.amount = (orderLine.unitPrice * orderLine.quantity).roundHalfUp(2);
}
```

This definition is from the [pricing source](../../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp). [Chapter 16](16-calculation-and-rules.md) covers the language of calculations: rounding, collections, numbers and dates.

## Ordinary Updates Apply Changes

Ordinary updates are also built in. After the facts are complete, a scenario calls the standard insert, update or delete service of a participant type, inside a transaction. This is the transaction of the pet store's order placement (from [order placement source](../../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp)):

```spp
    transaction {
        deleteCartLine;
        insertOrderLine(shopOrder.lines);
        insertShopOrder;
        reserveInventory bounds {
            stockLines.available: [0, null];
            stockLines.reserved: [0, null];
        };
        updateCart;
```

The cart lines are deleted, the order lines and the order are inserted, stock is reserved by a quantum update, and the emptied cart is updated. The scenario passes the current participants. The framework keeps the technical baseline (what was loaded) itself, so the business source never keeps a "before" copy. Business calculations and checks stay outside the built-in updates.

## Quantum Updates Move Conserved Quantities

A quantum update is the only place where a quantum property can change, and the arrow is the only way to change it:

```spp
quantum update payOrderFunds(Buyer, Merchant, PaymentAgreement) {
    buyer.wallet -> merchant.cash : paymentAgreement.paymentAmount;
}
```

The rules are strict, and the compiler enforces them:

- `a -> b : amount` debits `a` and credits `b` by the same amount. `=` or `+=` on a quantum property is a compile error.
- The arrow is allowed only inside a `quantum update`: not in a calculation, not in a scenario. A calculation works out the amount into a fact; the quantum update moves it; the scenario calls the quantum update inside `transaction { }`.
- A move with several sides is written as several transfers, one per line.
- One quantum update is one command. Every quantum value it reads is the value at the start of the command, and its bounds are checked once on the net result (Chapter 6).
- A business reversal is its own quantum update with the arrows the other way round.

The scenario states the bounds of every position the call can debit, for example `buyer.wallet: [0, null]`. A missing bound is a compile error, `SPP_QUANTUM_BOUND_REQUIRED`; an unlimited position is written `[null, null]`.

### Bounds for Each Member of a Collection

When a quantum update takes a collection of participants, the call states one interval for every member. The interval may read a field of the member being checked, so each member can have its own limit:

```spp
transfer(source, accounts) bounds { accounts.balance: [accounts.floor, null]; };
```

Here each account has its own `floor`, the lowest balance it may reach. The compiler checks that the field exists in the element type and is numeric. At run time each account is held to its own floor. If a single member would go outside its interval, the whole transfer is rejected and nothing is booked for any member.

## Order of Preparation and Settlement

Preparation and checks may run before settlement, as far as the dependencies allow. But earlier checks never replace protected execution: the bounds at the quantum update, and the transaction around the updates, are what make the result safe.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](14-take.md) · [Next Chapter](16-calculation-and-rules.md)
