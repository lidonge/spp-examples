# Chapter 6 — How Quantum Changes Combine: Superposition, Commutativity and Entanglement

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

S++ borrows three words from quantum physics. They are *analogies* for software architecture. They do not claim any physical quantum computation. Each word names one property of quantum changes (Chapter 5) that matters when many of them run at the same time:

| Word | Question it answers |
|---|---|
| Superposition | What does a balance I read earlier tell me about my own change? |
| Commutativity | Does the order of two changes affect the result? |
| Entanglement | Which changes must share one outcome? |

## Superposition: The Observed Value Is Not Fixed by One Change

A query reads a balance of 1,000 USD. A quantum service then settles a debit of 100. Meanwhile another, independent request settles a debit of 200. A later query shows 700, not the 900 the first service might expect.

| Time | Event | Balance |
|---|---|---|
| 1 | Request A reads the balance | 1,000 |
| 2 | Request B's debit of 200 settles | 800 |
| 3 | Request A's debit of 100 settles | 700 |
| 4 | Request A reads again | 700 |

Two different facts are involved. *Confirmation* tells request A whether its own debit of 100 settled: yes. *Observation* tells it what the balance is at one moment: 700. Neither implies the other. A confirmed debit does not mean the balance is "old value minus my amount", and a balance read does not tell you which changes produced it.

"Superposition" names this uncertainty: the value you observe depends on all the changes that settled, not just yours. It does not mean that the settlement itself stays uncertain. Once a transfer is confirmed, it has happened.

In practice this means: never design a service that needs to know the final balance in order to be correct. Design it around its own change, and let bounds (Chapter 5) protect the limits.

## Commutativity: Order Usually Does Not Matter, but Not Always

For two fixed changes `d1` and `d2` on the same property, addition does not care about order:

```text
(x + d1) + d2 = (x + d2) + d1
```

If both changes are accepted under the same limits, the final value is the same whichever settles first. This is what allows quantum changes from many requests to run concurrently without a fixed global order.

But "the final sum is the same" does not mean "every order is allowed". Bounds are checked along the way. Take a wallet with balance 100, a lower bound of 0, a payment of 150 and a top-up of 80:

| Plan | Steps | Result |
|---|---|---|
| Payment first, as two separate commands | 100 − 150 = −50 | The payment is rejected: below the bound |
| Top-up first, as two separate commands | 100 + 80 = 180, then 180 − 150 = 30 | Both succeed |
| Both in one quantum update | Net change −70, checked once: 100 − 70 = 30 | Succeeds |

S++ treats one quantum update as one command. All the transfers in it are netted, and the bounds are checked once on the net result. So when a business really means "top up and pay together", it writes both transfers in one update:

```spp
quantum update topUpAndPay(Wallet, TopUpSource, Shop, Payment) {
    topUpSource.balance -> wallet.balance : payment.topUp;
    wallet.balance -> shop.balance : payment.price;
}
```

Called with `bounds { wallet.balance: [0, null]; topUpSource.balance: [0, null]; }`, this succeeds in the example above, because the net change to `wallet.balance` is +80 − 150 = −70, and 100 − 70 = 30 stays above 0. Two separate updates would depend on which one happened to settle first. [Chapter 20](../part-04-consistency-and-execution/20-quantum-execution.md) gives the exact runtime rules.

![Figure 6.1 — Separate commands are checked along the way; one quantum update is netted and checked once](../figures/part-01-roles-and-services/06-net-bounds.svg)

*Figure 6.1 — Separate commands are checked along the way; one quantum update is netted and checked once.*

Commutativity applies only to quantum changes. It does not allow reordering of reads, checks, ordinary saves or any business decision that depends on a result. Appendix B states the conditions under which those can be reordered.

## Entanglement: Conservation Couples Changes

The debit and the credit of a transfer are tied together by conservation:

```text
change at source + change at destination = 0
```

Both parts must share one outcome: both happen, or neither does. This is the borrowed meaning of "entanglement". It is a business rule, not a physical state.

Stock reservation is another example. When two units are reserved, "available" goes down by two and "reserved" goes up by two, for the same item. The two changes are entangled. Dollars and units are separate dimensions, each conserved on its own: a payment of 25 USD for two units does not "balance" the two units.

The same holds when one asset is exchanged for another. A customer buys 100 EUR at a rate of 1.10 and pays 110 USD. This is two transfers, each within one asset: 110 USD from the customer's USD position to the bank's USD position, and 100 EUR from the bank's EUR position to the customer's EUR position. Each asset balances on its own. The rate only decides the two amounts; it is not a conversion inside the ledger. Chapter 20 shows the quantum update.

## Combining Quantum Commands

Suppose account A pays 100 to B and 200 to C. As changes per account, this is:

```text
A: −300, B: +100, C: +200
```

The executor can treat these as one group: one check that A stays within its bound after −300, one atomic decision for all three accounts. Fewer requests travel to the store, and the decision is made once. In S++ this is simply one quantum update with two transfers.

![Figure 6.2 — Two transfers in one quantum update become one group of changes per account, decided once](../figures/part-01-roles-and-services/06-combined-command.svg)

*Figure 6.2 — Two transfers in one quantum update become one group of changes per account, decided once.*

Combining has limits. The identity of each transfer, the bounds, conservation in each dimension, which changes form one atomic group and what happens on failure must all be kept. Two transactions that happen to produce the same totals cannot be merged if they have different contracts or if each result matters on its own (for example, two payments for two different orders, where one may be refunded later). Appendix D develops the execution mechanisms.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](05-quantum-services.md) · [Next Chapter](07-business-service-characteristics.md)
