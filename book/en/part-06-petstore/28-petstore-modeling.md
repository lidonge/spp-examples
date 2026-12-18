# Chapter 28 — Identifying Roles, Behavior and Services from Requirements

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Part VI follows one illustrative Petstore journey from start to finish. A VIP buyer adds 500 USD to a shop wallet, buys two units of one product at 60 USD each, pays, and receives the shipment. These amounts are chosen for the book so that every step can be checked by hand. They are not fixed seed data in the demo.

This chapter does the modeling work before any code runs. It turns the requirement into activities, then into participants and roles together with the conserved quantities they carry (which role facts are `quantum`, their bounds and their counterparties), then into the services of each scenario, and last into the quantum services that move the conserved quantities.

## Describe Complete Activities First

“The buyer purchases goods” is too broad to model. It hides several activities, and each one has its own participants and its own definition of “done”. Split it first:

|Activity|Participants|Completion Result|
|---|---|---|
|Funding|Buyer, settlement source, funding contract|The wallet increases; the source decreases by the same amount|
|Ordering|Buyer, cart, goods, stock, order|Terms are saved, stock is reserved, the cart is updated|
|Payment|Buyer, merchant, order, payment contract|Funds are transferred, the order is marked paid, a receipt is created|
|Shipping|Buyer, order, inventory, shipment contract|Reserved stock becomes sold; the shipment is recorded|
|Return request|Buyer, order, request contract|The reason and the processing state are recorded|
|Return approval|Buyer, merchant, order, inventory, refund contract|Funds are returned, stock is put back, the result is saved|

Take payment as an example. A Java design often starts with a `Buyer` class and adds a `pay()` method to it. But taking money out of the wallet is only one part of payment. Payment is complete only when the payee is known, the buyer is allowed to pay this order, the amount is the agreed amount, the order status changes and a receipt exists. If you start from the methods of one class, these duties end up spread over several classes. If you start from the activity “pay an order”, you list all of them in one place. This is the main idea of Part I, Chapters 1–2.

## Separate Entities, Roles and Contracts

Three kinds of model appear in the Petstore (Part III, Chapter 13):

- An **entity** is a thing with its own identity and storage, owned by one domain. `Person` belongs to the customer domain. `Product` belongs to the product domain. `StockLine` and `StockSupply` belong to the inventory domain.
- A **role** is the identity that a thing takes on in an activity. In the shop, a person acts as a `Buyer` or a `Merchant`, and a product acts as `Goods`.
- A **contract** records the facts of one agreement or request, such as an order (`ShopOrder`) or a payment request.

The shop does not take ownership of customer or product data. It declares a role and states which entity plays it. For example, the shop's `Buyer` role lists the facts the shop needs, including its own wallet:

```spp
Role Buyer {
    business("Membership account number used to identify the buyer and verify order ownership") String membershipNumber;
    business("Registration number of the linked customer-domain subject") String customerNumber;
    String name;
    String email;
    String address;
    MemberTier tier;
    quantum decimal(19, 2) wallet;
}
```

Identify the conserved quantities here, together with the participants and roles, and not later when a service needs them. The buyer's `wallet` is a quantum fact. Ask three questions for each one: how far may it go (the wallet must not go below zero), which fact is on the other side of every change (the merchant's cash, or the settlement source when the wallet is funded), and which activity moves it (funding, payment, refund). Chapter 29 shows the bounds in use.

The `Person` of the customer domain plays this role. Name, email and address come from `Person`; tier and wallet are the shop's own facts. The APP file binds the role to its player with `play Buyer by customer.Person { ... }`. In the same way, `Product` plays `Goods`.

Some roles are played by two participants together. A buyer and a goods item jointly form a `CartLine`, and only the cart line owns the quantity:

```spp
Role CartLine {
    Buyer;
    Goods;
    int quantity;
}
```

When an order is placed, each goods item becomes an `OrderLine`. The order line copies the name and price at that moment:

```spp
take Goods as OrderLine {
    String name = name;
    decimal unitPrice = price;
}
```

This copy matters. Suppose the shop later renames “Pet Food A” to “Pet Food A — New Packaging” and raises the price. An old order must still show the name and price the buyer agreed to. So the current name and the agreed name are two different facts. The APP file states this with `current(Goods.name)` for the live product and `snapshot(OrderLine.name, OrderLine.unitPrice)` for the order line. Chapter 32 shows the APP lines and how to test them.

![Figure 28.1 — Petstore: four domains, and the shop's roles played by other domains' entities](../figures/part-06-petstore/28-domains-and-roles.svg)

*Figure 28.1 — Petstore: four domains, and the shop's roles played by other domains' entities.*

Membership numbers and order numbers are business facts: customers see them and use them. The `business("...")` text in the model says why such a field exists. Technical keys, row versions and generated identifiers that no customer ever sees belong in APP, not in SPP (Part III, Chapters 13–14).

## Classify Scenario Responsibilities

A scenario is the entry point for one activity. It calls small services, each with one job. The payment scenario uses five kinds:

|Responsibility|Petstore Example|Work|
|---|---|---|
|Query|findBuyer, findMerchant, findShopOrder|Load existing facts|
|Validation (check)|checkOrderOwner, checkPaymentEligibility|Confirm ownership and that payment is allowed|
|Calculation|preparePayment, preparePaymentAgreementReceipt|Work out the amount, the new status and the receipt|
|Quantum update|payOrderFunds|Move funds from the wallet to the merchant|
|Ordinary update|updateShopOrder, insertReceipt|Save the prepared facts|

![Figure 28.2 — The payment scenario, step by step and by kind of service](../figures/part-06-petstore/28-payment-steps.svg)

*Figure 28.2 — The payment scenario, step by step and by kind of service.*

Design the quantum services last. By then the scenario already lists the queries, checks and calculations, so each quantum service reduces to its transfers: a source, a destination, an amount and bounds. Any value the amount depends on is computed before the transfer, as `paymentAmount` is here.

Developers write the calculations, checks and scenarios. Queries such as `findBuyer` and ordinary saves such as `updateShopOrder` come with every entity; you do not write them. The quantum update is one line:

```spp
quantum update payOrderFunds(Buyer, Merchant, PaymentAgreement) {
    buyer.wallet -> merchant.cash : paymentAgreement.paymentAmount;
}
```

Notice what this update does not do. It does not look up the order total and it does not compute a discount. A calculation has already put the amount into `paymentAgreement.paymentAmount`. All rules sit in visible calculations and checks, in the order the scenario lists them. The updates only store or move what was prepared, so they can be implemented and tuned separately.

## Model Top Down, One Stage at a Time

The steps above can be written as S++ while you analyse, so the compiler checks each step. This is *recursive descent modelling*. Like a recursive descent parser, it starts at the top rule, here the scenario names, and every level expands the empty definitions left by the level above, until every service has an implementation. At the end of each stage the source files are the conclusion of that stage, and a requirements document can be generated from them.

1. **Scenarios and results.** Write the `domain` and every scenario as an empty definition with no parameters. Describe the completion result in a doc comment and cite the requirement with `@source`.
2. **Participants, roles and quantum fields.** Define the entities and roles. Ordinary fields can stay incomplete, but the quantum fields must be complete: type, bounds, counterparty, and whether the position is real or virtual.
3. **Service flow.** Give each scenario its parameters, and write its internal flow: call order and transaction boundary. Write the quantum updates in full. Other atomic services are declared with empty bodies. Add only the ordinary fields that the flow needs, such as lookup keys.
4. **The remaining services.** Fill in the calculations and checks, one rule at a time, citing the source of each rule, and complete the ordinary fields (type, precision, nullability).

A wallet top-up shows the first three stages. Stage 1 is only a name and a result:

```spp
domain wallet;

/**
 * The wallet is credited and the top-up is recorded.
 * @source Wallet requirements 1
 */
Scenario postTopUp() { }
```

Stage 2 adds the participants. The quantum fields carry their meaning in doc comments, which have no runtime effect but appear in the requirements view:

```spp
Entity Wallet {
    String code;
    /**
     * @bounds [0, null]
     * @counterparty Funding.cash
     * @position real
     */
    quantum long balance;
}
Entity Funding { String code; quantum long cash; }
Role WalletRole short wallet;   take Wallet as WalletRole;
Role FundingRole short funding; take Funding as FundingRole;
```

Stage 3 writes the flow and the quantum update, and leaves the check as an empty declaration to implement in stage 4:

```spp
Contract TopUp short topUp { long amount; }
atomic check checkTopUp(TopUp) { }   // empty: implemented in stage 4
quantum update creditWallet(FundingRole, WalletRole, TopUp) {
    funding.cash -> wallet.balance : topUp.amount;
}
Scenario postTopUp(FundingRole, WalletRole, TopUp) {
    findWallet;
    identify(wallet);
    checkTopUp;
    transaction {
        creditWallet bounds { funding.cash: [null, null]; wallet.balance: [0, null]; };
    }
}
```

Run `spp-basic check --stage scenarios|model|flow|full --source DIR` after each stage (`full` is the default and also validates the APP and PHY mappings). The earlier stages still run the usual language checks on what has been written: service calls, quantum assignments, debit bounds, and the rule that amounts are computed before the transfer. `spp-basic req --source DIR --lang en --out requirements.md` generates a Markdown requirements view from the same sources: scenario results, participants, the quantum ledger (bounds, counterparties, real or virtual), ordered calls and transaction boundaries, a transfer table, services that are still empty, and the cited sources with file and line. Because the document is generated, it cannot drift from the code.

## Role-Based Reuse

Because services take roles, not concrete classes, one service can serve several players. The quotation calculation reads three things: the buyer's tier, the goods price and the cart-line quantity. It does not care whether the buyer is a person, a company account or a test fixture.

Suppose the shop later sells to business customers, stored in a different domain as `Company`. If `Company` can play `Buyer`, with a tier and an address that mean the same thing, the existing quotation works unchanged. If the tier of a company means something else, for example a contract price list instead of a VIP discount, it must not simply be mapped onto `tier`. In that case it needs its own role or its own calculation. Reuse is safe only when the meaning matches, not just the field names (Chapter 8).

## Follow Both Business and Technical Source

To read the real code, start with the [requirements](../../../demos/petstore/docs/implementation-path.md). Then open the [payment scenario](../../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp) and look up each service it calls. For every step, ask three questions: what facts does it use, what does it produce, and what must finish before it can start?

Then read the [APP file](../../../demos/petstore/src/main/spp/petshop/petshop.app) and the [PHY file](../../../demos/petstore/src/main/spp/petshop/petshop.phy). They hold storage, duplicate guards, transactions and resources. The source is split into folders by function (order, payment, returns and so on). The folders only organize files. They do not change which domain a model belongs to, and they do not decide which machine runs it.

The next chapter creates the participants and their resource sources, then follows one set of amounts and quantities.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](../part-05-business-and-technology/27-operations-and-evolution.md) · [Next Chapter](29-opening-and-transfers.md)
