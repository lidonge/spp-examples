# Chapter 4 — Service Categories and Scenario Organization

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

A business activity should show its separate responsibilities, not hide a whole workflow inside one big operation. S++ sorts business services into a few categories, by the effects each one is allowed to have. Knowing the category of a service tells a reader what it can and cannot do before reading its body.

## Business and Technical Responsibilities

First, separate business from technology. Checking whether a buyer may pay is a business rule: a business person can state it and review it. Checking the digital signature on an incoming message is a technical safeguard: it makes execution trustworthy but says nothing about the business. Protocols, serialization and database connections are also technical. S++ keeps them out of the business services; the technical layers (APP and PHY, introduced in [Chapter 12](../part-03-the-spp-language/12-layers.md)) provide them without changing the business rule.

## Atomic Categories

An **atomic service** does one thing. There are four categories of business atomic service:

| Category | S++ form | Responsibility | Payment example |
|---|---|---|---|
| Query | built-in `findX`, or `atomic query` | Read the facts of a participant | Load the order and the payer |
| Validation | `atomic check` | Decide whether execution may continue | Check that the payer owns the order |
| Calculation | `atomic calculate` | Derive results from facts already loaded | Work out the amount due |
| Update | built-in `insertX`, `updateX`, `deleteX`, or `quantum update` | Apply the prepared changes | Move the money; save the receipt |

The update category has two very different forms:

- An **ordinary update** stores descriptive facts or a status, such as a new address or "order paid". It writes the new value.
- A **quantum update** (also called a quantum service) moves a measurable amount, such as money or stock, from one place to another. It never writes a new value; it applies a change that takes from one side and adds to the other.

The category follows the meaning, not the data type. A selling price is a number, but it is descriptive: the store sets it, and an ordinary update can change it. A stock quantity is also a number, but it is transactional: stock is moved from "available" to "reserved", never just overwritten. [Chapter 5](05-quantum-services.md) defines quantum services.

![Figure 4.1 — The service categories and the call rule: only the front end calls scenarios, and the only call between atomic services is a calculation calling a calculation](../figures/part-01-roles-and-services/04-service-categories-call-rule.svg)

*Figure 4.1 — The service categories and the call rule: only the front end calls scenarios, and the only call between atomic services is a calculation calling a calculation.*

## A Scenario, Category by Category

Here is the pet store's wallet funding scenario, which lets a buyer add money to their wallet (from [wallet funding source](../../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-fundShopWallet.spp)):

```spp
Scenario fundShopWallet(Buyer, SettlementAccount, WalletFundingAgreement) {
    checkBuyerCredential;
    checkFundingAmount;
    prepareWalletFunding;
    parallel {
        findBuyer;
        findSettlementAccount;
    }
    identify(buyer);
    identify(settlementAccount);
    transaction {
        transferWalletFunds bounds {
            settlementAccount.balance: [null, null];
            buyer.wallet: [0, null];
        };
    }
}
```

Each line is one atomic service, and its category is clear from its declaration:

| Step | Category | What it does |
|---|---|---|
| `checkBuyerCredential` | Validation | Rejects a request without a membership number |
| `checkFundingAmount` | Validation | Rejects an amount that is not positive |
| `prepareWalletFunding` | Calculation | Fills the funding agreement with its buyer and source account |
| `findBuyer`, `findSettlementAccount` | Query (built-in) | Load both participants; they do not depend on each other, so they run in parallel |
| `identify(...)` | Scenario statement | Requires that each participant was actually found |
| `transferWalletFunds` | Quantum update | Moves the amount from the settlement account to the wallet, inside a transaction |

![Figure 4.2 — The wallet funding scenario, step by step, with the category of each step](../figures/part-01-roles-and-services/04-fund-wallet-scenario.svg)

*Figure 4.2 — The wallet funding scenario, step by step, with the category of each step.*

The `bounds` part says how far each debited balance may go; Chapter 5 explains it.

## Scenarios Define Completion

The scenario is the only place where services are combined. It decides the participants, the order of the steps, which steps form one transaction and what counts as completion. Not every scenario uses every category. A price quotation, for example, finishes after queries and calculations, without moving any money or stock.

The atomic categories make each effect visible: a reader knows that a check never changes data and that only an update stores anything. The scenario makes the composition visible. [Chapter 7](07-business-service-characteristics.md) gives the detailed rules for each non-quantum category, and Part III gives the full syntax.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](03-roles.md) · [Next Chapter](05-quantum-services.md)
