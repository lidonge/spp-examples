# Chapter 17 — Scenarios: Orchestration, Transactions and Contracts

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

A **scenario** expresses one defined business activity: its participants, the conditions it requires, the order of its steps and its commit boundaries. It is the entry point that the front end calls. Only the front end calls scenarios: a scenario never calls another scenario, and there are no "helper" scenarios. Shared logic lives in atomic services, which any scenario can call.

A scenario contains no business logic of its own. It does not compute, it does not loop, and it does not move quantities with `->`. It orchestrates: it calls atomic services, in an order, inside the right boundaries.

## Reading a Funding Scenario

From the [wallet funding source](../../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-fundShopWallet.spp):

```spp
Scenario fundShopWallet(
    Buyer, SettlementAccount, WalletFundingAgreement) {
    checkBuyerCredential; checkFundingAmount; prepareWalletFunding;
    parallel { findBuyer; findSettlementAccount; }
    identify(buyer); identify(settlementAccount);
    transaction {
        transferWalletFunds bounds {
            settlementAccount.balance: [null, null];
            buyer.wallet: [0, null];
        };
    }
}
```

The inputs are the buyer, the source account and the funding agreement. The body names them `buyer`, `settlementAccount` and `walletFundingAgreement`. The steps run in this order:

1. Check the buyer's credential and the amount; prepare the agreement.
2. Load the buyer and the settlement account at the same time.
3. Require that both were found.
4. In one transaction, move the funds, with the bounds stated at the call: the wallet must not go below 0, and the settlement account is explicitly unlimited (`[null, null]`), because every position a call can debit needs a bound and an unlimited one must say so.

## The Building Blocks of a Scenario Body

| Form | Meaning |
|---|---|
| `step;` | Call an atomic service. Steps run in the order written |
| `parallel { a; b; }` | Run the steps in the block without a fixed order; the block ends when all have finished |
| `serial { a; b; }` | Run the steps in order, as one block; a failing check inside ends only this block |
| `identify(x);` | Require that participant `x` was found; otherwise end the enclosing block |
| `if (cond) { ... } else { ... }` | Choose steps by a condition on facts already prepared |
| `transaction { ... }` | Run the updates inside as one transaction: all commit or all roll back |
| `transaction REQUIRED { ... }` | A nested transaction that joins the enclosing one (`REQUIRES_NEW` starts a separate one) |
| `check, breakTransaction;` | If the check fails, roll back the whole transaction from any depth |

Scenarios are serial by default. A scenario cannot contain a loop: to process a list, read it with an array query and loop in a calculation.

A larger example, the pet store's order payment (from the [payment source](../../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp)), shows most of these together:

```spp
Scenario payShopOrder(Buyer, Merchant, ShopOrder, PaymentAgreement) {
    checkBuyerCredential;
    initializePaymentAgreement;
    configureMerchantLookup;
    parallel {
        findBuyer;
        findMerchant;
    }
    identify(buyer);
    identify(merchant);
    findShopOrder;
    identify(shopOrder);
    checkOrderOwner;
    checkPaymentEligibility;
    preparePayment;
    preparePaymentAgreementReceipt;
    transaction {
        transaction REQUIRED {
            payOrderFunds bounds {
                buyer.wallet: [0, null];
                merchant.cash: [0, null];
            };
        }
        updateShopOrder;
        insertReceipt(paymentAgreement.receipt);
    }
}
```

All checks and calculations run before the transaction opens, so the transaction holds its resources only for the updates. Inside it, the money moves first; then the order is saved (now marked paid by `preparePayment`) and the receipt is inserted. If any of these fails, all of them roll back. Where the deployment supports this transaction (Chapter 19), there is never a paid order without a receipt, or money moved for an order that still shows unpaid.

![Figure 17.1 — The order payment scenario: checks and calculations before the transaction, then money first and saves after](../figures/part-03-the-spp-language/17-pay-order-phases.svg)

*Figure 17.1 — The order payment scenario: checks and calculations before the transaction, then money first and saves after.*

## Contracts in Scenarios

Each contract corresponds to one activity. WalletFundingAgreement records the parties and the amount of a funding. ShopOrder records an order. ReturnRequestAgreement records a return request. A contract is not a general wrapper for a list or a return value.

Later activities refer to existing contracts. The payment scenario above loads an existing ShopOrder; a return uses the original order and a reason. The relationships stay intact, and the ordering scenario is never run again.

## Automatic Binding of Arguments

Most calls in the examples have no arguments: `findBuyer;`, `checkOrderOwner;`. The compiler binds each parameter of the called service to the scenario's participant of the same type. This removes repeated names without hiding any participant: the scenario's signature still lists them all.

The binding must be unique. If a scenario has two participants that could match, the call must name the one it means, as `insertReceipt(paymentAgreement.receipt)` does above. A reader never has to guess which participant is meant.

A scenario that only reads is declared `readonly Scenario`, and the compiler rejects any update in it.

## Naming an Entry: the Scenario Alias

A calculation, check or query that already states a whole business activity does not need a scenario written around it. One line gives it an entry name:

```spp
readonly Scenario summary = summarize;
Scenario sortOut = classify;
```

`summarize` and `classify` are atomic calculations. The alias exposes each as a front-end entry with its own name. `readonly` keeps its meaning, so the compiler still rejects any update behind it. An alias targets an atomic service (a check works as well). It cannot target another scenario, because scenarios are only called from the front end; the compiler says: `Scenario again cannot call Scenario summary; compose shared atomic services instead`. An alias adds no body, so there is nothing to review twice. Write a scenario body only when the entry orchestrates more than one service.

## A Reviewable Business Entry

A scenario should match a named activity. A generic entry such as `processOrder(command)` that switches on a command string hides the eligibility rules and the participants of each activity inside branches. Separate entries for payment, shipping and returns each state their own participants, checks and transaction. A reviewer can read one scenario and know exactly what that activity does.

Scenarios turn combinations of services into readable business narratives. The next part explains the identity, storage, transactions and resources that make them run correctly.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](16-calculation-and-rules.md) · [Next Chapter](../part-04-consistency-and-execution/18-facts-and-storage.md)
