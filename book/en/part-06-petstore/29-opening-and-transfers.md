# Chapter 29 — Opening at Zero, Funding and Stock Receipt

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Before anyone can buy, three things must happen. Accounts and stock records are **opened**: they get an identity and start at zero. The buyer's wallet is **funded**. The shop **receives stock**. Opening creates identities only. Funding and stock receipt move value from a named source to a named destination.

## Opening Creates Identities, Not Value

A quantum property is a balance that can change only by a transfer from one property to another (Part I, Chapter 5). In the Petstore these are the buyer's wallet, the merchant's cash, the settlement source, and four stock figures per goods item: available, reserved, sold and the supply source.

When a buyer registers or a goods item is listed, each of these properties starts at zero. Opening is not a transfer. It writes no non-zero entry to the transaction journal, because no value moved. There is one more rule: if the opening request is sent again, for example after a timeout, it must not reset a wallet that has been funded in the meantime. A retry of “open” must never act as “set to zero”.

The business source only says which identities exist. Technology prepares the records and the storage addresses of the quantum properties. When ordinary records and quantum balances live in different stores, the runtime confirms the zero creation with a durable task and recovers it if a step fails, so each scenario does not need its own database retry. Part IV, Chapter 18, and Part V, Chapter 26, explain this lifecycle.

After opening but before funding, the buyer exists with a zero balance. That is a valid state you can query and explain: “registered, nothing paid in yet”.

## Funding Moves a Conserved Pair

Funding 500 USD increases `buyer.wallet` by 500 and decreases `settlementAccount.balance` by 500. Both start at zero, so the results are 500 and −500. The sum is still zero. This is conservation: money moved, nothing was created.

![Figure 29.1 — Funding and stock receipt each move a conserved pair](../figures/part-06-petstore/29-conserved-pairs.svg)

*Figure 29.1 — Funding and stock receipt each move a conserved pair.*

Why may the settlement source go negative? Inside the demo, it stands for “money that came from outside the shop”, such as a card payment. A negative balance there means “the shop owes this amount to the outside world”, which is exactly what happened. In a real integration, the funding source, the incoming payment and the settlement must be confirmed before this transfer. The negative source does not allow anyone to create wallet money for free.

The [funding source](../../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-fundShopWallet.spp) contains the transfer:

```spp
quantum update transferWalletFunds(Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

The arrow reads “from the source balance, to the wallet, this amount”. Both sides change in one step. Never split this pair into two unrelated remote calls, one that debits and one that credits. If the second call failed, the system would show a debit with no credit, and the single act of funding would be lost.

## Query Facts First, Check Real Bounds at Settlement

The scenario from the same file:

```spp
checkBuyerCredential; checkFundingAmount; prepareWalletFunding;
parallel { findBuyer; findSettlementAccount; }
identify(buyer); identify(settlementAccount);
transaction {
    transferWalletFunds bounds {
        settlementAccount.balance: [null, null];
        buyer.wallet: [0, null];
    };
}
```

Read it top to bottom:

1. `checkBuyerCredential` and `checkFundingAmount` check the input. The second one rejects an amount of zero or less.
2. `prepareWalletFunding` fills in the agreement: which buyer, which source.
3. `findBuyer` and `findSettlementAccount` load both parties. Each lookup has its inputs ready and neither needs the other's result, so they may run at the same time (`parallel`).
4. `identify(...)` stops the scenario with a rejection if either party was not found.
5. Inside the `transaction`, the transfer runs with **bounds**.

A bound is the allowed range of a balance after the transfer, written `[lowest, highest]`, with `null` meaning “no limit”. `buyer.wallet: [0, null]` means the wallet may never end below zero. `settlementAccount.balance: [null, null]` means the source has no limit. The compiler requires a bound on every balance that is debited, even an unlimited one, so that “no limit” is a written decision and not an omission.

Why check at settlement and not just after the query? Because time passes between the two. Another payment or refund can change the wallet after `findBuyer` read it. The bound is checked against the balance at the moment of the transfer, so a stale read cannot cause an overdraft. If a role has its own limit, such as a maximum wallet size, query the limit first and pass it to the quantum call as a bound.

## Stock Receipt Uses the Same Structure

Receiving ten units decreases `StockSupply.balance` by ten and increases `StockLine.available` by ten. Units are not money, but the shape is the same: a source, a destination, a quantity and bounds.

The [receipt scenario](../../../demos/petstore/src/main/spp/petshop/catalogue/petshop-scene-receiveShopStock.spp) checks the goods and the quantity, prepares the stock line and supply, loads both in parallel and calls `receiveInventory`. The shop declares only the signature of `receiveInventory`; the transfer itself lives in the [inventory domain](../../../demos/petstore/src/main/spp/inventory/inventory.spp), which owns stock:

```spp
quantum update receiveInventory(StockLine, StockSupply, StockReceiptAgreement) {
    stockSupply.balance -> stockLine.available : stockReceiptAgreement.quantity;
}
```

No database address or network protocol appears in the business call. APP and PHY decide where the inventory domain runs.

Funding and stock receipt look alike, but they are kept as two services with two names. They move different units and have different eligibility rules. A generic “move anything” service would hide that difference from reviewers.

## Record a Baseline You Can Check

|Fact|After Opening|After Funding and Receipt|
|---|---:|---:|
|Buyer wallet|0|500|
|Settlement source|0|−500|
|Available / reserved / sold|0 / 0 / 0|10 / 0 / 0|
|Supply source|0|−10|

Each pair sums to zero: wallet plus source, and the four stock figures together. Also test the edges. A negative or zero amount must be rejected. A request for an unknown buyer must not settle anything. Sending the same funding request twice must not credit the wallet twice. A button that blocks double clicks and duplicate filtering in the transport layer help, but they do not replace the business rule that the amount must be positive. Chapter 32 shows the duplicate-guard configuration.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](28-petstore-modeling.md) · [Next Chapter](30-order-lifecycle.md)
