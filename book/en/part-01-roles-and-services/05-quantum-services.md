# Chapter 5 — Quantum Behavior and Quantum Services

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

An ordinary update records information: it writes a new address or a new status. A quantum service moves a measurable business quantity: money, units of stock, reserved stock, loyalty points. Moving a quantity needs more than a new stored value. It needs a source, a destination, an amount, limits on how far each side may go, and a clear result: did the move happen or not?

## Quantum Properties

S++ marks such quantities with the keyword `quantum`. In the pet store, the buyer's wallet and the settlement account's balance are quantum properties:

```spp
Role SettlementAccount {
    business("Third-party payment settlement account number") String accountNumber;
    quantum decimal(25, 2) balance;
}
```

A quantum property can never be assigned. `buyer.wallet = 400` and `buyer.wallet += 20` are compile errors. The only way to change it is to move an amount from one quantum property to another.

## Definition and Minimum Unit

A **quantum service** is a conserved transfer between two quantum properties of the same kind (the same *business dimension*, such as US dollars or units of one product). Its smallest unit is a paired decrease and increase:

```text
A.balance -= 100 USD
B.balance += 100 USD
sum of changes = 0 USD
```

The two changes form one indivisible business transfer. Crediting B without debiting A, or committing the debit but not the credit, does not satisfy the service. Different dimensions are never added together: you cannot claim conservation by subtracting 100 dollars and adding 100 units of stock.

In S++ the transfer is written with an arrow, inside a `quantum update`. This is the pet store's wallet funding transfer:

```spp
quantum update transferWalletFunds(Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

Read it as: "move `walletFundingAgreement.amount` from the settlement account's balance to the buyer's wallet." The left side is debited, the right side is credited, the amount follows the colon. Because one arrow always names both sides, the language cannot express a one-sided change. Conservation holds by construction.

![Figure 5.1 — One arrow names both sides of a transfer; the scenario states a bound for each debited position](../figures/part-01-roles-and-services/05-quantum-transfer.svg)

*Figure 5.1 — One arrow names both sides of a transfer; the scenario states a bound for each debited position.*

Every source must be explicit, even when the money comes from outside. When a buyer funds a wallet, the money comes from an external settlement account, so the model has a SettlementAccount role for it. When the store receives stock, it comes from a supply role. Nothing appears from nowhere.

## Several Legs and Other Quantities

A business move with more than two sides is written as several transfers, one per line. Paying 100 to a merchant plus a 2 fee to the platform is two transfers from the same wallet. Each line is one conserved pair; together they run as one update.

The same mechanism handles stock. When an order is placed, units move from "available" to "reserved" on the same stock line (from the [inventory model](../../../demos/petstore/src/main/spp/inventory/inventory.spp)):

```spp
quantum update reserveInventory(StockLine[], ShopOrder) {
    for (StockLine stock : stockLines) {
        for (OrderLine line : shopOrder.lines) {
            if (stock.goods.sku == line.goods.sku) {
                stock.available -> stock.reserved : line.quantity;
            }
        }
    }
}
```

The total number of units on the stock line does not change. Units only move between two states.

![Figure 5.2 — A move with several sides is several transfers; reserving stock moves units between two states of one stock line](../figures/part-01-roles-and-services/05-multi-leg-and-states.svg)

*Figure 5.2 — A move with several sides is several transfers; reserving stock moves units between two states of one stock line.*

## Bounds: How Far a Balance May Go

A wallet must not go below zero. An external settlement account, on the other hand, may be allowed to go negative, because it stands for money that arrives from outside the store. These limits are called **bounds**, and the scenario states them where it calls the update:

```spp
transaction {
    transferWalletFunds bounds {
        settlementAccount.balance: [null, null];
        buyer.wallet: [0, null];
    };
}
```

`[0, null]` means "never below 0, no upper limit". `[null, null]` means "no limit in either direction". Every position that a call can debit must have a bound written at the call; an unlimited one must say so explicitly. This makes the most dangerous decision in the scenario (can this balance go negative?) visible in the source.

## Changes Instead of Stale Values

Why not simply read the balance, compute the new value and write it back? Because other changes can happen in between.

| Time | Event | Wallet |
|---|---|---|
| 1 | The payment service reads the wallet | 500 |
| 2 | A refund of 20 arrives from another request | 520 |
| 3 | The payment service writes "500 − 100 = 400" | 400 |

The refund of 20 is lost. A quantum service instead says "take 100 from this wallet". It is applied to the current state when it settles: 520 − 100 = 420, which is correct.

![Figure 5.3 — Writing back a value computed from an earlier read loses the refund; applying the change to the current state does not](../figures/part-01-roles-and-services/05-change-not-value.svg)

*Figure 5.3 — Writing back a value computed from an earlier read loses the refund; applying the change to the current state does not.*

So the service describes *the change*, not the final balance. The executor, the part of the runtime that settles quantum changes, checks the bounds against the authoritative current state and applies the whole transfer, or none of it. A balance the application read earlier proves nothing. [Chapter 20](../part-04-consistency-and-execution/20-quantum-execution.md) describes bounds and settlement in detail.

## Settlement Guarantees

A correct quantum execution must give four guarantees:

- **Atomicity and conservation.** The debit and the credit succeed or fail together.
- **Bounds under contention.** If two requests try to spend the same 100 at the same moment, at most one succeeds. Bounds hold even when many requests run at once.
- **Safe retry.** If the response to a transfer is lost and the caller sends the same request again, the transfer must not be applied twice.
- **Traceability and reversal.** The original changes and their identity are kept, so a transfer can later be reversed by an opposite transfer without overwriting changes that happened after it.

These are required behaviors. Writing two arithmetic expressions does not provide them; the runtime does. Execution protocols, failure recovery and deployment guarantees are developed in Part IV and Appendix D.

A scenario often combines quantum settlement with ordinary updates. Paying for an order, for example, moves money (quantum) and marks the order paid and saves a receipt (ordinary). The scenario's completion rule must cover both. The next chapter looks at how several quantum changes combine.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](04-decomposition.md) · [Next Chapter](06-composition-and-conservation.md)
