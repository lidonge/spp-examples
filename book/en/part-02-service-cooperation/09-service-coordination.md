# Chapter 9 — Service Cooperation and Execution Order

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

To quote an order, the store needs the buyer's facts and the goods prices. It does not need the buyer query to finish before the goods query starts. The order in which steps run should follow what the business really depends on, not the order in which a programmer happened to write the lines.

## Three Sources of Waiting

When one step waits for another, there are three possible reasons:

| Source | Example | What to do |
|---|---|---|
| Business agreement | Inspect returned goods before refunding | Keep the order: it is the policy |
| Data dependency | Calculate the subtotal before a discount that uses it | Keep the order: one step produces what the other consumes |
| Code arrangement | Query the buyer, then the goods, although neither needs the other | Remove the wait |

The first two are real constraints. The third is only a habit of writing code line by line. It can be removed, provided the steps do not interfere with each other.

## Dependencies and Join Points

A scenario can be read as a **dependency graph**. Each step consumes prepared inputs and produces facts, decisions or effects. An arrow from A to B means "B needs something A produces". It does not necessarily mean a remote call.

```text
                  ┌─ Query buyer ─┐
Prepare inputs ───┤               ├─ Eligibility ─ Quote ─ Prepare inventory ─ Settle
                  └─ Query goods ─┘
```

The point where the two branches meet is a **join point**. At the join, both queries must have finished with usable results. If the buyer does not exist, or the goods database fails, quotation cannot continue normally. A parallel plan must also say what happens to the other branch when one fails: is its result discarded, and are its effects undone?

## Writing It in S++

A scenario body runs in the order it is written, unless the author groups independent steps in a `parallel { }` block. This is the start of the pet store's order placement (from [order placement source](../../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp)):

```spp
Scenario placeShopOrder(Buyer, Cart, StockLine[], ShopOrder, Goods, Goods[], Receipt, CartLine[]) {
    checkBuyerCredential;
    prepareProductSelection;
    parallel {
        findBuyer;
        listProducts;
    }
    identify(buyer);
    locateBuyerCart;
    findCart;
    identify(cart);
```

Read it step by step:

1. `checkBuyerCredential` and `prepareProductSelection` run first, in that order. They only use the request.
2. `findBuyer` and `listProducts` run together. Neither needs the other's result.
3. The block ends at the closing brace: that is the join point. `identify(buyer)` runs only after both queries have finished.
4. `locateBuyerCart` needs the buyer, so it comes after the join. `findCart` needs what `locateBuyerCart` prepared, so it comes after that.

![Figure 9.1 — The start of order placement as a dependency graph: two independent queries run in parallel and meet at a join point](../figures/part-02-service-cooperation/09-dependency-graph.svg)

*Figure 9.1 — The start of order placement as a dependency graph: two independent queries run in parallel and meet at a join point.*

Inside a `parallel { }` block, the steps have no order. The compiler therefore rejects a plain check inside one: a check is meant to stop the steps after it, and in an unordered block there is no "after". The message is: "A bare check cannot end an unordered parallel block; place it in a serial group or use a guarded check block."

## Independence Needs More Than Different Names

Two steps are independent only if neither reads what the other writes. Different service names are not enough:

- Queries fill facts into memory. Two queries that fill the same property conflict, even if their names differ.
- Order lines can be priced independently, but the subtotal must wait for all of them. If several branches add to one total at the same time, they need a safe way to combine their results (a *reduction*), or the additions can be lost.

## Settlement and Shared Writes

Some limits cannot be protected by ordering at all. Two requests each read a wallet of 100 and each try to pay 80:

| Request | Reads | Tries to debit | Result with bound `[0, null]` |
|---|---|---|---|
| A | 100 | 80 | Settles: wallet 20 |
| B | 100 | 80 | Rejected: 20 − 80 would be below 0 |

Both requests can prepare at the same time. Scheduling cannot decide which one should win; only the settlement of the quantum update, checking the bound against the current balance, can. At most one of the two debits settles. In the same way, the debit and the credit of one transfer must share one outcome (Chapter 6).

![Figure 9.2 — Scheduling cannot pick the winner of two concurrent debits; settlement against the current balance does](../figures/part-02-service-cooperation/09-settlement-decides.svg)

*Figure 9.2 — Scheduling cannot pick the winner of two concurrent debits; settlement against the current balance does.*

After settlement, ordinary saves follow the quantum-first plan of [Chapter 7](../part-01-roles-and-services/07-business-service-characteristics.md): independent saves may run together once the settlement results and all the facts they need are ready. Saves that write the same record still need protection, and the transaction completes only when all its parts do.

The method, then, is: list each step's inputs and outputs; keep the business and data dependencies; check that steps you want to run together do not interfere; and state what happens at each join and on each failure. Appendix B develops the formal conditions and counterexamples.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](../part-01-roles-and-services/08-polymorphism-and-separation.md) · [Next Chapter](10-parallelism-and-costs.md)
