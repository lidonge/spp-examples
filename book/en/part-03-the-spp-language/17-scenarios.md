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

## Keep a Transfer Scenario Small

A scenario that moves a quantity with a quantum update should write little else. Inside its transaction it moves the quantity and records the business fact that the movement happened: the payment, the booking, the entry. That record is the business's own document, and a reviewer or auditor needs it. Every other ordinary insert or update in the same transaction needs a reason of the same kind, a business document or rule that requires the row. Without one, remove it. Each extra write is one more row that concurrent transfers have to agree on, and one more thing to roll back.

The common extra write is a limit or a counter that constrains the transfer: a daily allowance, a count of uses, a free quota. Do not keep it in an ordinary row that each transfer reads, checks and updates under an optimistic version. Competing transfers then collide on that row even when they touch different accounts. Make the limit a quantum position and let the transfer consume it. The position is debited by the amount, and the bound at the call refuses the transfer that would exceed it. A tier or a counter that only grows is a position that is credited.

```spp
Entity Account { String code; quantum long cash; quantum long allowance; quantum long used; }
Entity Entry { String ref; String payer; String payee; long amount; }
Role Origin short origin;   Role Dest short dest;
take Account as Origin;     take Account as Dest;
Enum Rej { BAD_AMOUNT }
Contract Payment short payment { String ref; long amount; }
atomic check positive(Payment) { require(payment.amount > 0, Rej.BAD_AMOUNT); }
atomic calculate prepareEntry(Origin, Dest, Payment, Entry) {
    entry.ref = payment.ref;
    entry.payer = origin.code;
    entry.payee = dest.code;
    entry.amount = payment.amount;
}
quantum update spend(Origin, Dest, Payment) {
    origin.cash -> dest.cash : payment.amount;
    origin.allowance -> origin.used : payment.amount;
}
Scenario pay(Origin, Dest, Payment, Entry) {
    positive;
    findOrigin; findDest;
    identify(origin); identify(dest);
    prepareEntry;
    transaction {
        spend bounds { origin.cash: [0, null]; origin.allowance: [0, null]; };
        insertEntry;
    }
}
```

`spend` moves the cash and consumes the allowance in one command. The scenario states the bound on each debited position, `origin.cash` and `origin.allowance`, so a payment beyond either limit is rejected at settlement and nothing moves. The only ordinary write is `insertEntry`, the payment record. There is no allowance row to read, compare and update. Replenishing the allowance each day is another transfer, from a position that issues it.

Ask of every ordinary write in a transfer scenario: which business document or rule needs this row? If the answer is "it holds a count or a limit for the transfer", model it as a quantum position with a bound. If the answer is "it records what happened", keep it as the last step of the transaction. If there is no answer, delete it.

Scenarios turn combinations of services into readable business narratives. The next part explains the identity, storage, transactions and resources that make them run correctly.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](16-calculation-and-rules.md) · [Next Chapter](../part-04-consistency-and-execution/18-facts-and-storage.md)
