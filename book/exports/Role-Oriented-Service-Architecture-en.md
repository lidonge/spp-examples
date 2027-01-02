# Role-Oriented Service Architecture

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

S++ (SPP): Modeling, Language Mechanisms and Engineering Practice

![Figure 0.1 — The S++ system at a glance: one business source in three layers, one compiler, three emit targets, and two editions that differ only in how the result is deployed; in Enterprise, space coordinators run in the application process (or a sidecar) and QService holds the spaces](../en/figures/overview/architecture.svg)

*Figure 0.1 — The S++ system at a glance: one business source in three layers, one compiler, three emit targets, and two editions that differ only in how the result is deployed; in Enterprise, space coordinators run in the application process (or a sidecar) and QService holds the spaces.*

## Contents

- [Part I — The Basic Model of Roles and Services](#section-00)
  - [Chapter 1 — From Objects to Business Activities](#section-01)
  - [Chapter 2 — Service Equals Participants Multiplied by Behavior](#section-02)
  - [Chapter 3 — Roles and Business Identity](#section-03)
  - [Chapter 4 — Service Categories and Scenario Organization](#section-04)
  - [Chapter 5 — Quantum Behavior and Quantum Services](#section-05)
  - [Chapter 6 — How Quantum Changes Combine: Superposition, Commutativity and Entanglement](#section-06)
  - [Chapter 7 — Queries, Calculations, Validations and Ordinary Updates](#section-07)
  - [Chapter 8 — Reusing Services and Scenarios Through Role Polymorphism](#section-08)
- [Part II — Service Cooperation and Execution](#section-09)
  - [Chapter 9 — Service Cooperation and Execution Order](#section-10)
  - [Chapter 10 — Parallel Execution and Service Call Costs](#section-11)
  - [Chapter 11 — Minimum Service Granularity and Deployment Principles](#section-12)
- [Part III — Expressing Roles and Services in S++](#section-13)
  - [Chapter 12 — Responsibilities of SPP, APP and PHY](#section-14)
  - [Chapter 13 — Declaring Business Types: Entity, Reference, Role and Contract](#section-15)
  - [Chapter 14 — Composing Roles: take, Field Mappings, play and Role Storage](#section-16)
  - [Chapter 15 — Atomic Services: Query, Check, Calculate, Update and Quantum Update](#section-17)
  - [Chapter 16 — Writing Calculations: Rounding, Collections, Numbers and Dates](#section-18)
  - [Chapter 17 — Scenarios: Orchestration, Transactions and Contracts](#section-19)
- [Part IV — Consistency and Execution Guarantees](#section-20)
  - [Chapter 18 — Business Facts, Participant Identity and Storage Ownership](#section-21)
  - [Chapter 19 — Transaction Boundaries, Locking and Failure Handling](#section-22)
  - [Chapter 20 — Quantum Transfers, Bounds and Settlement Execution](#section-23)
  - [Chapter 21 — Rollback, Inverse Transactions, Reversals and Compensation](#section-24)
  - [Chapter 22 — Code Generation, Interfaces and Target Runtimes](#section-25)
- [Part V — Separating Business and Technology](#section-26)
  - [Chapter 23 — Separating Business and Technology: Interceptors and Implementers](#section-27)
  - [Chapter 24 — Performance: Caching, On-Demand Data and Optimisation Layers](#section-28)
  - [Chapter 25 — Security Services: Encryption, Fingerprints, Access Control and Audit](#section-29)
  - [Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution](#section-30)
  - [Chapter 27 — Observability, Resource Protection and Safe Technical Change](#section-31)
- [Part VI — Complete Petstore Practice](#section-32)
  - [Chapter 28 — Identifying Roles, Behavior and Services from Requirements](#section-33)
  - [Chapter 29 — Opening at Zero, Funding and Stock Receipt](#section-34)
  - [Chapter 30 — Quotation, Ordering, Payment and Shipping](#section-35)
  - [Chapter 31 — Cancellation, Returns, Reservations and Failure Handling](#section-36)
  - [Chapter 32 — Technical Configuration, Deployment and Integrated Verification](#section-37)
- [Part VII — Advanced Cases and Architectural Methods](#section-38)
  - [Chapter 33 — Bank Deposits, Repayment Allocation and Reversal](#section-39)
  - [Chapter 34 — Migrating an Existing System: Object-Oriented and Legacy Code](#section-40)
  - [Chapter 35 — Architecture Review: Modeling Method, Scope and Limits](#section-41)
  - [Chapter 36 — Case Study: AWS CardDemo (COBOL, CICS, VSAM, Db2)](#section-42)
  - [Chapter 37 — Case Study: IBM GENAPP (COBOL, CICS, Db2 Insurance)](#section-43)
  - [Chapter 38 — Case Study: S++ Exchange, Rebuilt from the Open-Source OPEX Exchange (Kotlin, Partial Conversion)](#section-44)
  - [Chapter 39 — Feature Scenarios: Claims Checked Against the Cases](#section-45)
- [Appendices](#section-46)
  - [Appendix A — The Service Model and Formal Derivations](#section-47)
  - [Appendix B — Conditions for Exchange, Reordering and Parallelism](#section-48)
  - [Appendix C — Performance Models and Experimental Methods](#section-49)
  - [Appendix D — Quantum Services and Conservation Mechanisms](#section-50)
  - [Appendix E — Language and Engineering Reference](#section-51)
  - [Appendix F — Sources and Verification Evidence](#section-52)
  - [Appendix G — S++ Language Quick Reference (Release 26.12)](#section-53)
  - [Appendix H — Emit Targets, APP Keys and Implementation Bindings (Release 26.12)](#section-54)
  - [Appendix I — Moving Work into APP: Writing Implementation Classes (Worked Example: S++ Exchange)](#section-55)


---

<a id="section-00"></a>

# Part I — The Basic Model of Roles and Services

Part I establishes behavior-centered modeling, the participant–behavior service model, role identity, atomic service responsibilities, quantum conservation, and role-based reuse. Execution costs and deployment belong to Part II; language syntax and formal proof obligations are developed in later parts and appendices.


---

<a id="section-01"></a>

# Chapter 1 — From Objects to Business Activities

Object-oriented modeling starts with entities and gives each entity its operations. Role-oriented modeling starts with a business activity: what it must achieve, who takes part, which rules apply and when it counts as finished. Both styles use objects. The difference is which idea organizes the model.

## The Modeling Subject

Take a purchase in an online shop. An object-oriented design usually begins with the classes Customer, Product, Inventory and Order. The purchase is then spread across their methods:

```text
customer.checkCredit()
inventory.reserve(product, 2)
order.addLine(product, 2, price)
order.setStatus(PLACED)
```

Each method can be correct on its own and still the purchase can end up half done. Suppose `inventory.reserve` succeeds and then `order.addLine` fails because the price has changed. Two units of stock are now reserved for an order that does not exist. No single class owns the question "did the purchase succeed?", so the answer is buried in whichever controller happens to call these methods.

A role-oriented design asks four questions first:

1. What business result counts as a completed purchase?
2. In which capacities do people and things take part?
3. Which facts and changes establish that result?
4. Which changes must succeed or fail together?

For the purchase, the answers might be:

| Question | Answer for a purchase |
|---|---|
| Result | An order exists with an agreed quantity and price, and the stock for it is committed |
| Capacities | A **Buyer**, the **Goods** being sold and the **Seller** (the shop) |
| Facts and changes | The buyer may buy; the goods are on sale; two units move from available stock to reserved stock; an order record is written |
| Must succeed together | The stock reservation and the order record |

The capacities in the second row are called **roles**. A role is not a class of thing. A person is a thing; *buyer* is a capacity in which a person takes part in a purchase. The same person can be a buyer in one activity and a seller in another. Concrete entities, such as a Person record or a Product record, supply the facts a role needs. [Chapter 3](../en/part-01-roles-and-services/03-roles.md) defines roles in detail. The behavior itself is organized as **services** (one responsibility each) and **scenarios** (one complete activity each), which Chapters 2 and 4 introduce.

![Figure 1.1 — Starting from objects spreads the purchase over methods; starting from the activity makes the roles and the all-or-nothing result explicit](../en/figures/part-01-roles-and-services/01-object-vs-activity.svg)

*Figure 1.1 — Starting from objects spreads the purchase over methods; starting from the activity makes the roles and the all-or-nothing result explicit.*

## Actions Are Not Complete Behavior

Setting an order status, reserving stock or sending a payment request is an *action*. Purchasing is a *behavior*: it has an objective and a rule that says when it is complete. If stock is reserved but the order is not established, the purchase has not succeeded, even though one action did.

Technical steps are actions too. Serializing a message, opening a database connection or calling a remote endpoint can all succeed while the business result fails. They are useful, but they are not the measure of completion. The business result decides which actions matter and which effects must be settled together or undone together.

## One Running Example

Most examples in this book come from a pet store. Here is the first one. Alex buys two units of dog food from the store. The purchase must establish four things:

- Alex is allowed to buy (for example, Alex is a registered member).
- The quantity and the price are agreed (two units at the current price).
- The store commits two units of stock to this order.
- An order record exists that Alex can look up later.

The purchase succeeds only when all four hold together. The model then gives each of these responsibilities to the participant it belongs to. No single object's method is declared to be "the purchase".

This change of starting point does not remove entities or their data. Person and Product still exist and are still stored. What changes is that their *capacity in an activity* (buyer, goods) and the *activity's result* (an agreed, committed order) become explicit in the model. The next chapter gives that relationship a short formula.


---

<a id="section-02"></a>

# Chapter 2 — Service Equals Participants Multiplied by Behavior

A transfer behavior alone cannot make a payment: it needs to know the source, the destination and the agreed amount. Two accounts alone do not move money either: they just exist. A business result needs both the participants, in their business capacities, and the behavior applied to them.

## The Service Model

S++ writes this idea as a short formula:

```text
B = p × b
B: a business activity, or its result
p: the participants (or a structured combination of participants)
b: the behavior applied to them in their business capacities
```

The phrase "service = participants × behavior" uses *service* in the everyday sense of a complete business activity. Inside the S++ language the words are more precise. An atomic **service** has exactly one defined responsibility, such as "check that the amount is positive" or "move this amount from the wallet to the shop". A **scenario** combines several services and their participants into one complete activity, such as "pay for an order". The formula describes both levels.

The multiplication sign is not arithmetic. It means that participants and behavior *contribute jointly* to the result. You cannot understand the behavior without knowing who takes part and in which capacity.

## One Behavior, Three Activities

The pet store moves money in three situations. All three use the same mechanical behavior: decrease one balance and increase another by the same amount. But the participants differ, and so does the business meaning:

| Activity | Money leaves | Money arrives | Who may start it | What it means |
|---|---|---|---|---|
| Wallet funding | An external settlement account | The buyer's wallet | The buyer | The buyer adds money to spend later |
| Order payment | The buyer's wallet | The merchant's cash | The buyer, for their own order | The order is paid |
| Refund | The merchant's cash | The buyer's wallet | The store, after a return is accepted | Money goes back for returned goods |

If you model only the behavior ("transfer"), these three collapse into one method with flags, and the rules about who may start it and what it means are lost in `if` statements. If you model only the participants (two accounts), nothing tells you why money moved. `B = p × b` keeps both visible: three different products of participants and behavior, even though the behavior part is shared.

![Figure 2.1 — B = p × b: one shared behavior, three sets of participants, three different business activities](../en/figures/part-01-roles-and-services/02-participants-times-behavior.svg)

*Figure 2.1 — B = p × b: one shared behavior, three sets of participants, three different business activities.*

## Decomposition and Composition

A complex activity can be split into smaller responsibilities:

```text
Purchase = eligibility + quotation + stock commitment + order formation
```

The `+` here lists responsibilities. It is not an equation about money or stock. A scenario puts the matching services together, keeps the order they depend on, and defines one completion result for all of them.

The model also allows a rule that looks like algebra. For a fixed set of participants and a way of combining behaviors that keeps their meaning:

```text
p × (b1 ⊕ b2) ≡ (p × b1) ⊕ (p × b2)
```

Here `⊕` means "combine these two compatible activities in a specified way" and `≡` means "gives the same business result". In words: applying two behaviors to the same participants as one combined step gives the same result as applying them one by one and combining the results.

An example shows when this holds and when it does not. Let `p` be the buyer Alex. Let `b1` be "check that Alex's membership number is present" and `b2` be "look up Alex's address for delivery". Neither uses the other's result, and neither changes anything the other reads. Running them as one step, or as two separate steps, gives the same result. The rule holds.

Now let `b2` be "give Alex a 10 percent member discount", which depends on `b1` having confirmed the membership. Here the order matters: running `b2` without `b1`, or before it, gives a different result. The rule does not hold for this pair as written; the combination must keep `b1` first.

So the rule is conditional. The behaviors must have well-defined participants, contracts, ordering and failure rules. Neither the notation nor the S++ syntax proves that any two behaviors can be split or reordered. Part II uses this rule to decide what can run in parallel, and Appendix A states its formal assumptions.

## The Boundary Between Service and Scenario

Paying for an order involves separate responsibilities: read the payer's facts, check that the payer may pay, calculate the amount, and move the money. Each is one service. The scenario binds them to the order and the payment agreement, says which changes form one transaction, and decides whether the whole payment completed.

This split lets each service stay small and precise, without pretending to be the whole business. Chapters 4 to 7 define the kinds of atomic service and what each kind is allowed to do.


---

<a id="section-03"></a>

# Chapter 3 — Roles and Business Identity

An **entity** is a concrete business subject that exists on its own: a person, a product, a company. A **role** is a capacity in which an entity takes part in an activity: buyer, seller, goods for sale. The two are related, but their facts need not have the same owner, and they need not live and die together.

A product, for example, has a catalog name and technical specifications. These belong to the product whatever happens to it. When the store sells it, the product takes on the role Goods, which adds a selling price and an "on sale" flag. Those facts exist only because the product is being sold. If the store stops selling it, the product still exists, but it is no longer Goods.

## Facts, Qualification and Identity

One person can play Buyer and Merchant. As a buyer the person has a membership tier and a wallet; as a merchant the person has a shop and a cash account. Membership tier is a fact of the *buying* participation, not of the person. Store identity is a fact of the *selling* participation.

The pet store declares Buyer like this (from the [membership model](../../demos/petstore/src/main/spp/petshop/membership/petshop-00-model.spp)):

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

`name`, `email` and `address` come from the person. `membershipNumber`, `tier` and `wallet` exist only because the person is a buyer. (The keyword `quantum` marks a quantity that can only be moved, never overwritten; [Chapter 5](../en/part-01-roles-and-services/05-quantum-services.md) explains it. The `business(...)` text explains why a field that looks like an identifier has business meaning; [Chapter 13](../en/part-03-the-spp-language/13-business-models.md) covers it.)

The technical layer, called APP, says which entity plays each role. In the pet store the same customer-domain entity, Person, plays both Buyer and Merchant:

```app
play Buyer by customer.Person {
    customerNumber = customerNumber;
    name = name;
    email = email;
    address = address;
}

play Merchant by customer.Person {
    customerNumber = customerNumber;
    name = name;
    email = email;
    address = address;
}
```

Creating a person does not make that person a buyer. Membership, and the right to buy, must be established for this participation. This is why roles matter in practice: the question "may this person buy?" is a question about the Buyer role, and the model has a place to answer it.

![Figure 3.1 — One entity plays two roles; each role maps the person's facts and adds the facts of its own participation](../en/figures/part-01-roles-and-services/03-entity-plays-roles.svg)

*Figure 3.1 — One entity plays two roles; each role maps the person's facts and adds the facts of its own participation.*

The opposite also happens: different kinds of entity can play the same role. A private person and a company can both be buyers if each meets what the Buyer role requires. This is called role polymorphism; [Chapter 8](../en/part-01-roles-and-services/08-polymorphism-and-separation.md) treats it. This chapter is about how one participating identity is modeled.

## Relationships Can Be Roles

A cart line depends on both a buyer and some goods. Its quantity is a fact of their relationship: it is neither a property of the buyer nor of the goods. A **composed role** expresses those participants together:

```spp
Role CartLine {
    Buyer;
    Goods;
    int quantity;
}
```

The lines `Buyer;` and `Goods;` say that every cart line *contains* a buyer and some goods as participants. The line `int quantity;` is a fact of the cart line itself.

A role can also take its facts from another role. An order line is built from goods, but it keeps its own copy of the agreed name and unit price:

```spp
Role OrderLine {
    business("Order-line reference used to verify individual items during delivery and returns") String lineNumber;
    Goods;
    String name;
    int quantity;
    decimal(19, 2) unitPrice;
    decimal(19, 2) amount;
}
```

Why keep a copy? Suppose Alex orders dog food at 12.50 on Monday, and on Tuesday the store raises the price to 13.00. Alex's order must still say 12.50: that is what was agreed. If the order line only pointed to the current goods price, the price change would silently rewrite a historical agreement. The order line therefore records `unitPrice` as its own fact, taken from the goods when the order was placed.

## Composition Is Not Flattening

When CartLine contains Buyer, it keeps Buyer as a member. A service reads `cartLine.buyer.name`; the buyer's fields are not copied into CartLine as `cartLine.buyerName`. The intermediate identities (this buyer, these goods) stay meaningful, so a rule about buyers still applies to the buyer inside a cart line.

Roles can also be joined from several sources, or have alternative players, with the keyword `take`. [Chapter 14](../en/part-03-the-spp-language/14-take.md) specifies those rules, and how roles are stored.

![Figure 3.2 — A composed role keeps its members as members; an order line keeps its own copy of the agreed price](../en/figures/part-01-roles-and-services/03-composed-roles.svg)

*Figure 3.2 — A composed role keeps its members as members; an order line keeps its own copy of the agreed price.*

## Two Participants of the Same Kind

A service names each participant once, by its role. In a transfer between two cash drawers, both drawers may be the same entity type, but they play different roles: one is the source and one is the destination. The model declares two roles, for example Origin and Dest, so every rule can say which drawer it means. [Chapter 15](../en/part-03-the-spp-language/15-atomic-services.md) shows how services refer to them.

In short, roles separate three questions: *what an entity is*, *how it takes part* in an activity, and *which facts belong to that participation*.


---

<a id="section-04"></a>

# Chapter 4 — Service Categories and Scenario Organization

A business activity should show its separate responsibilities, not hide a whole workflow inside one big operation. S++ sorts business services into a few categories, by the effects each one is allowed to have. Knowing the category of a service tells a reader what it can and cannot do before reading its body.

## Business and Technical Responsibilities

First, separate business from technology. Checking whether a buyer may pay is a business rule: a business person can state it and review it. Checking the digital signature on an incoming message is a technical safeguard: it makes execution trustworthy but says nothing about the business. Protocols, serialization and database connections are also technical. S++ keeps them out of the business services; the technical layers (APP and PHY, introduced in [Chapter 12](../en/part-03-the-spp-language/12-layers.md)) provide them without changing the business rule.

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

The category follows the meaning, not the data type. A selling price is a number, but it is descriptive: the store sets it, and an ordinary update can change it. A stock quantity is also a number, but it is transactional: stock is moved from "available" to "reserved", never just overwritten. [Chapter 5](../en/part-01-roles-and-services/05-quantum-services.md) defines quantum services.

![Figure 4.1 — The service categories and the call rule: only the front end calls scenarios, and the only call between atomic services is a calculation calling a calculation](../en/figures/part-01-roles-and-services/04-service-categories-call-rule.svg)

*Figure 4.1 — The service categories and the call rule: only the front end calls scenarios, and the only call between atomic services is a calculation calling a calculation.*

## A Scenario, Category by Category

Here is the pet store's wallet funding scenario, which lets a buyer add money to their wallet (from [wallet funding source](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-fundShopWallet.spp)):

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

![Figure 4.2 — The wallet funding scenario, step by step, with the category of each step](../en/figures/part-01-roles-and-services/04-fund-wallet-scenario.svg)

*Figure 4.2 — The wallet funding scenario, step by step, with the category of each step.*

The `bounds` part says how far each debited balance may go; Chapter 5 explains it.

## Scenarios Define Completion

The scenario is the only place where services are combined. It decides the participants, the order of the steps, which steps form one transaction and what counts as completion. Not every scenario uses every category. A price quotation, for example, finishes after queries and calculations, without moving any money or stock.

The atomic categories make each effect visible: a reader knows that a check never changes data and that only an update stores anything. The scenario makes the composition visible. [Chapter 7](../en/part-01-roles-and-services/07-business-service-characteristics.md) gives the detailed rules for each non-quantum category, and Part III gives the full syntax.


---

<a id="section-05"></a>

# Chapter 5 — Quantum Behavior and Quantum Services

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

![Figure 5.1 — One arrow names both sides of a transfer; the scenario states a bound for each debited position](../en/figures/part-01-roles-and-services/05-quantum-transfer.svg)

*Figure 5.1 — One arrow names both sides of a transfer; the scenario states a bound for each debited position.*

Every source must be explicit, even when the money comes from outside. When a buyer funds a wallet, the money comes from an external settlement account, so the model has a SettlementAccount role for it. When the store receives stock, it comes from a supply role. Nothing appears from nowhere.

## Several Legs and Other Quantities

A business move with more than two sides is written as several transfers, one per line. Paying 100 to a merchant plus a 2 fee to the platform is two transfers from the same wallet. Each line is one conserved pair; together they run as one update.

The same mechanism handles stock. When an order is placed, units move from "available" to "reserved" on the same stock line (from the [inventory model](../../demos/petstore/src/main/spp/inventory/inventory.spp)):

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

![Figure 5.2 — A move with several sides is several transfers; reserving stock moves units between two states of one stock line](../en/figures/part-01-roles-and-services/05-multi-leg-and-states.svg)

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

![Figure 5.3 — Writing back a value computed from an earlier read loses the refund; applying the change to the current state does not](../en/figures/part-01-roles-and-services/05-change-not-value.svg)

*Figure 5.3 — Writing back a value computed from an earlier read loses the refund; applying the change to the current state does not.*

So the service describes *the change*, not the final balance. The executor, the part of the runtime that settles quantum changes, checks the bounds against the authoritative current state and applies the whole transfer, or none of it. A balance the application read earlier proves nothing. [Chapter 20](../en/part-04-consistency-and-execution/20-quantum-execution.md) describes bounds and settlement in detail.

## Settlement Guarantees

A correct quantum execution must give four guarantees:

- **Atomicity and conservation.** The debit and the credit succeed or fail together.
- **Bounds under contention.** If two requests try to spend the same 100 at the same moment, at most one succeeds. Bounds hold even when many requests run at once.
- **Safe retry.** If the response to a transfer is lost and the caller sends the same request again, the transfer must not be applied twice.
- **Traceability and reversal.** The original changes and their identity are kept, so a transfer can later be reversed by an opposite transfer without overwriting changes that happened after it.

These are required behaviors. Writing two arithmetic expressions does not provide them; the runtime does. Execution protocols, failure recovery and deployment guarantees are developed in Part IV and Appendix D.

A scenario often combines quantum settlement with ordinary updates. Paying for an order, for example, moves money (quantum) and marks the order paid and saves a receipt (ordinary). The scenario's completion rule must cover both. The next chapter looks at how several quantum changes combine.


---

<a id="section-06"></a>

# Chapter 6 — How Quantum Changes Combine: Superposition, Commutativity and Entanglement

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

Called with `bounds { wallet.balance: [0, null]; topUpSource.balance: [0, null]; }`, this succeeds in the example above, because the net change to `wallet.balance` is +80 − 150 = −70, and 100 − 70 = 30 stays above 0. Two separate updates would depend on which one happened to settle first. [Chapter 20](../en/part-04-consistency-and-execution/20-quantum-execution.md) gives the exact runtime rules.

![Figure 6.1 — Separate commands are checked along the way; one quantum update is netted and checked once](../en/figures/part-01-roles-and-services/06-net-bounds.svg)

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

![Figure 6.2 — Two transfers in one quantum update become one group of changes per account, decided once](../en/figures/part-01-roles-and-services/06-combined-command.svg)

*Figure 6.2 — Two transfers in one quantum update become one group of changes per account, decided once.*

Combining has limits. The identity of each transfer, the bounds, conservation in each dimension, which changes form one atomic group and what happens on failure must all be kept. Two transactions that happen to produce the same totals cannot be merged if they have different contracts or if each result matters on its own (for example, two payments for two different orders, where one may be refunded later). Appendix D develops the execution mechanisms.


---

<a id="section-07"></a>

# Chapter 7 — Queries, Calculations, Validations and Ordinary Updates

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

A calculation uses facts that are already loaded and writes derived results. The pet store prices an order line like this (from the [pricing source](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp)):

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

So the same check can be a hard stop or a soft one, depending on the scenario. [Chapter 15](../en/part-03-the-spp-language/15-atomic-services.md) shows the exact rules with examples.

A validation does not call other validations or scenarios. Calculations work out amounts; validations decide whether the prepared conditions allow the activity to continue.

## Ordinary Update: Save Complete Facts

Ordinary updates are built-in: every entity and role has `insertX`, `updateX` and `deleteX`, and application authors never write their bodies. They store descriptive facts or a status, using facts prepared earlier by queries, calculations and quantum updates. They do not hide extra queries or calculations.

Inside a transaction, the generated execution plan settles quantum updates before ordinary saves. In the pet store's payment, the money moves first, and only then is the order marked paid and the receipt saved. If some facts can only be prepared after settlement (for example, a receipt that records the settled amount), a serial step prepares them before the save. Saves that are fully prepared and independent can then run concurrently.

![Figure 7.1 — The execution plan: preparation before the transaction; inside it, quantum settlement first, then the ordinary saves](../en/figures/part-01-roles-and-services/07-execution-plan.svg)

*Figure 7.1 — The execution plan: preparation before the transaction; inside it, quantum settlement first, then the ordinary saves.*

This freedom inside one transaction is not protection between requests. If two separate requests update the same order at the same time, the runtime must still detect or prevent the conflict; Part IV covers that.

## Scenario: The Only Composition Layer

Atomic services each keep one responsibility. Scenarios combine them and express the dependencies, the serial and parallel groups, the transaction boundaries and the completion rule. An order payment scenario queries the buyer and the order, checks the terms, calculates the amount due, settles the money and then saves the order and the receipt. The save cannot start before its inputs exist.

These rules let a reader find every business decision and every side effect quickly: decisions are in checks, numbers are in calculations, stored changes are in updates, and the order of everything is in the scenario. The language forms are specified in Chapters 15 to 17; dependency analysis, concurrency and deployment are developed in Part II.


---

<a id="section-08"></a>

# Chapter 8 — Reusing Services and Scenarios Through Role Polymorphism

**Role polymorphism** means that different kinds of entity can take part in the same business behavior by playing the same role. The services and scenarios written for the role work for all of them. This is reuse *without* pretending that the entities are the same kind of thing.

In object-oriented terms, it resembles programming against an interface instead of a class. The difference is that a role is a business capacity with its own facts and rules, not just a set of method signatures.

## Substitution Through a Business Contract

Suppose the pet store, which so far sells only to private persons, starts selling to companies. A company has a legal name and a billing address instead of a name and a home address. In an object-oriented design, every purchasing method that takes a `Customer` now needs a branch or a new subclass.

With roles, the purchasing scenarios do not take a Person or a Company. They take a Buyer. Both entities can play Buyer, each with its own mapping of facts:

```spp
domain shop;
Enum MemberTier { STANDARD, GOLD }
Entity Person {
    business("Customer registration number") String customerNumber;
    String name;
    String address;
}
Entity Company {
    business("Company registration number") String registrationNumber;
    String legalName;
    String billingAddress;
}
Role Buyer {
    business("Membership number used to identify the buyer") String membershipNumber;
    String name;
    String address;
    MemberTier tier;
}
take Person as Buyer { mapsame; }
take Company as Buyer {
    String name = legalName;
    String address = billingAddress;
}
Contract Quote { decimal(19, 2) discountRate; }
atomic calculate memberDiscount(Buyer, Quote) {
    quote.discountRate = buyer.tier == MemberTier.GOLD ? 0.05 : 0.00;
}
```

`take Person as Buyer { mapsame; }` says that a person can play Buyer, and that fields with the same name (`name`, `address`) are copied across. `take Company as Buyer { ... }` says that a company can also play Buyer, and maps its differently named fields. The two `take` lines are alternatives: a given buyer is either a person or a company. ([Chapter 14](../en/part-03-the-spp-language/14-take.md) gives the full rules of `take`.)

`memberDiscount` reads only `buyer.tier`. It works unchanged whether the buyer behind it is a person or a company. The same holds for every check, calculation and scenario written against Buyer.

![Figure 8.1 — Person and Company both play Buyer; services and scenarios written against Buyer serve both](../en/figures/part-01-roles-and-services/08-role-polymorphism.svg)

*Figure 8.1 — Person and Company both play Buyer; services and scenarios written against Buyer serve both.*

Substitution is valid only when the role's meaning is really satisfied. Copying a company name into the buyer's name field is not enough if companies have different credit terms, eligibility rules, delivery addresses or ownership rules. The role's contract (its facts and the rules that use them) decides compatibility, not the fact that the fields happen to fit.

## Polymorphism Is Role Playing

In S++, service polymorphism is role playing. A domain declares the Roles it needs and writes its business against them. It does not name who provides them. At compile time the APP layer binds each Role to a real player: another domain, an external system or a technical service. The business code does not change when the player does.

So domains are fully independent during development. The decision about which domain to work with is made when the application is compiled, not when the domain is written. A service-domain architecture such as BIAN lets one service domain declare its dependence on another at design time. S++ domains can follow the same domain boundaries and offer the same kind of API, but the coupling between them moves from design time to compile time.

A Role is also a message contract. Any caller or callee whose messages match the Role's definition can work with it, and neither side needs to know what the other is or how it is implemented. This matters mainly when a domain is integrated with a heterogeneous system, such as one written in another language, whose messages follow the Role definition. This book has no worked example of that case.

## Reuse at Three Levels

- **Calculation.** `priceLine` multiplies an order line's agreed unit price by its quantity. It does not care whether the goods are dog food or a toy.
- **Validation.** A quantity check or a payment eligibility check reads role facts, not the runtime class of the buyer.
- **Scenario.** Quotation and purchasing combine role-based services, so they accept a new kind of player without copying the workflow.

## Where Reuse Ends

The boundary of reuse is the business contract. Compare two ways companies might buy:

| Situation | What changes in the model |
|---|---|
| Companies follow the same purchasing rules as persons | Only a new `take Company as Buyer` mapping, and in APP the storage of companies |
| Companies need manager approval above an order limit and pay on credit | New role facts (approval limit, credit account), a new check, and a different payment step: a real change in behavior |

In the first case, polymorphism gives the new buyer type almost for free. In the second case, pretending that a company is "just another buyer" would hide a new policy inside data. The model must change explicitly, so reviewers can see the new rule.

## What Polymorphism Does Not Guarantee

Playing the same role does not make two storage layouts, transaction protocols or deployments equivalent. If companies live in another system, APP and PHY must still supply their facts and the required runtime guarantees. Nor does polymorphism remove domain rules: adding a new kind of buyer is easy while the contract stays the same, but a new purchasing policy is a real change.

The principle is therefore precise: **entities may vary, and services and scenarios stay reusable as long as the role contracts and the behavior they need stay the same.** Part II now looks at how these fine-grained responsibilities can run efficiently.


---

<a id="section-09"></a>

# Part II — Service Cooperation and Execution

Before deciding which queries and calculations can run at the same time, find out why each step waits for another. These three chapters cover how services cooperate inside a scenario (Chapter 9), what parallel execution and remote calls cost (Chapter 10), and how the smallest business service relates to deployment and transaction boundaries (Chapter 11). Formal proofs and performance derivations appear in Appendices B and C.


---

<a id="section-10"></a>

# Chapter 9 — Service Cooperation and Execution Order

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

A scenario body runs in the order it is written, unless the author groups independent steps in a `parallel { }` block. This is the start of the pet store's order placement (from [order placement source](../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp)):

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

![Figure 9.1 — The start of order placement as a dependency graph: two independent queries run in parallel and meet at a join point](../en/figures/part-02-service-cooperation/09-dependency-graph.svg)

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

![Figure 9.2 — Scheduling cannot pick the winner of two concurrent debits; settlement against the current balance does](../en/figures/part-02-service-cooperation/09-settlement-decides.svg)

*Figure 9.2 — Scheduling cannot pick the winner of two concurrent debits; settlement against the current balance does.*

After settlement, ordinary saves follow the quantum-first plan of [Chapter 7](../en/part-01-roles-and-services/07-business-service-characteristics.md): independent saves may run together once the settlement results and all the facts they need are ready. Saves that write the same record still need protection, and the transaction completes only when all its parts do.

The method, then, is: list each step's inputs and outputs; keep the business and data dependencies; check that steps you want to run together do not interfere; and state what happens at each join and on each failure. Appendix B develops the formal conditions and counterexamples.


---

<a id="section-11"></a>

# Chapter 10 — Parallel Execution and Service Call Costs

Small business services make the model precise. But if every small service becomes a separate remote endpoint, each call adds communication, encoding, queueing and coordination costs. A scenario with ten steps would make ten network round trips. S++ keeps two things apart: the *business decomposition* (which services exist) and the *execution plan* (where and when they run). Independent waits can then overlap, and unnecessary calls can be avoided.

## Waiting Time and the Critical Path

Suppose the buyer query takes 40 milliseconds, the goods query 70 milliseconds, and the quotation that follows them 10 milliseconds. If the two queries are independent and there are enough resources to run them together:

```text
Serial:     40 + 70 + 10 = 120 ms
Concurrent: max(40, 70) + 10 + overhead = 80 ms + overhead
```

These are illustrative durations, not benchmark results. The best possible saving is 40 milliseconds, minus the cost of scheduling the two branches and joining them. Note that the total work is the same: overlapping steps shortens the wait, it does not make any step cheaper.

![Figure 10.1 — Serial and concurrent plans for the same steps (illustrative durations); the critical path bounds any parallel plan](../en/figures/part-02-service-cooperation/10-critical-path.svg)

*Figure 10.1 — Serial and concurrent plans for the same steps (illustrative durations); the critical path bounds any parallel plan.*

In general, for a dependency graph whose steps take times t₁, t₂ and so on, serial execution takes the sum of all of them. The longest chain of dependent steps, called the **critical path**, is the shortest time any parallel plan can reach. In the example the critical path is "goods query, then quotation": 80 milliseconds. Real waiting time also depends on contention for resources, communication and coordination. Running steps in parallel helps only when the waiting it removes is larger than the costs it adds.

## Three Complementary Mechanisms

| Mechanism | Effect | Example |
|---|---|---|
| Run independent services concurrently | Overlap database or network waits | `parallel { findBuyer; listProducts; }` |
| Merge quantum requests | Fewer trips to the quantum store, while each transfer keeps its own meaning | One quantum update with several transfers is sent and settled as one command |
| Run calculations and validations locally | No remote call for rules that only need prepared data | `priceLine` and `checkFundingAmount` run in the same process as the scenario |

The third mechanism is often the largest. In a typical microservice design, "calculate the discount" might be a call to a pricing service. In S++ a calculation only reads facts that are already loaded, so it can always run where the scenario runs, with no network call at all.

Independent ordinary saves can also overlap, after the quantum phase and the preparation they need. The dependency rules of Chapters 6, 7 and 9 still apply: neither merging nor concurrency allows arbitrary reordering.

## Performance Is Not Availability

Traditional microservices are often deployed separately for good reasons: isolation, independent scaling, team ownership. But every remote dependency that a scenario *requires* is one more thing that can fail. Running calls in parallel reduces waiting. It does not reduce the number of dependencies that must all succeed.

An illustrative calculation: if a scenario needs five remote services, and each is available 99.9 percent of the time and fails independently, the scenario succeeds only when all five do, about 99.5 percent of the time. With one remote dependency it would be 99.9 percent. Parallel calls do not change this.

Resources can also cancel the gains. A saturated database, a small connection pool or a shared thread pool can remove the benefit of parallel calls, or make the slowest requests slower. To compare designs fairly, use the same business rules and the same commit guarantees, and measure the distribution of response times, the throughput and the resources used. Appendix C develops the performance models and the experimental method. Chapter 11 covers the deployment choices that decide these costs.


---

<a id="section-12"></a>

# Chapter 11 — Minimum Service Granularity and Deployment Principles

How small should a service be? And should each service run in its own process? Many microservice designs answer both questions at once: one service, one deployment. S++ separates them. The smallest business service is a *modeling* boundary. Where it runs is a *deployment* choice, made later and changeable without touching the business source.

## Minimum Business Granularity

| Service | Smallest responsibility |
|---|---|
| Quantum update | One conserved change between a pair of quantum properties |
| Query, calculation, validation, ordinary update | One defined operation on a role |

A debit alone is not a complete quantum transfer; its counterpart is indispensable (Chapter 5). A role operation, such as querying the Buyer or calculating an order line amount, may use only some of the role's properties. A field read, a multiplication or a comparison is an expression *inside* such an operation. It is not a smaller business service, and making it one (a "get price" endpoint, a "multiply" endpoint) would add calls without adding meaning.

Larger units are built from these by calculation reuse and by scenarios. Merging several quantum transfers into one request (Chapter 10) does not change the smallest responsibility of each transfer.

## Role Granularity Does Not Decide Data Volume

A common worry is that a fine-grained role model loads too much data: if Buyer is played by Person, does every query load the whole person? It does not have to.

The compiler can collect, for each scenario, which properties its calculations, validations and saves actually use. Quotation may need the membership tier, eligibility may need the membership status, and delivery may need the address. A query for quotation then needs only the tier; the other customer data need not be loaded.

Caching works in the other direction. A request-level cache avoids reading the same buyer twice within one scenario. A shared cache can reuse facts that change rarely (product descriptions, for example) across requests. APP and PHY settings, together with a freshness policy, decide when such reuse is valid. Cached observations never replace the authoritative settlement of money or stock: a quantum update always settles against the current state.

So there are two separate tools. *On-demand loading* reduces the data per read; *caching* reduces the number of reads. Neither requires splitting a role into one service per property. Appendix C13 and Part V develop these optimizations.

## Deployment Granularity Is an Independent Choice

One process can host many independently defined services. As a rule of thumb:

- **Calculations and validations** work on prepared facts, so they usually run locally, in the same process as the scenario.
- **Queries** run locally or remotely, depending on which domain owns the facts. Independent queries can overlap.
- **Quantum updates** go to the quantum store; several transfers can be combined into one command when their contracts allow it.
- **Ordinary saves** follow the settlement and preparation phases (Chapter 7).

Separate deployment can still be justified by scaling, resource isolation or team ownership. Running services together reduces communication and may simplify coordination, without changing what each service is responsible for.

## The Same Model, Two Deployments

The pet store has four domains: customer, product, inventory and the shop itself (petshop). Its APP source declares two environments (from [petshop.app](../../demos/petstore/src/main/spp/petshop/petshop.app)):

```app
application petstore {
    environment develop {
        deploy customer;
        deploy product;
        deploy inventory;
        deploy petshop;
        transactions {
            mode: LOCAL;
            resource: shopRecordsResource;
            ordinaryUpdates: PARALLEL;
        }
    }
    environment testing {
        deploy inventory;
        deploy petshop;
        quantum {
            system: UNIFIED_STORE;
            resource: shopLedger;
        }
    }
}
```

In `develop`, all four domains run in one process and share one local transaction resource (`mode: LOCAL`). A payment that moves money and saves a receipt commits in one local database transaction. In `testing`, the customer and product domains are separate applications (declared in their own APP files), and only inventory and the shop run here. Quantum changes go to one unified quantum store shared by the domains. The business source, every role, check, calculation and scenario, is the same in both environments. What differs is the cost of each call and the commit guarantees available.

![Figure 11.1 — The same pet store model in the develop and testing environments](../en/figures/part-02-service-cooperation/11-two-deployments.svg)

*Figure 11.1 — The same pet store model in the develop and testing environments.*

## Deployment Must Honor Transaction Boundaries

Services that run together and share a suitable transactional resource can commit quantum and ordinary changes in one local transaction. Services on separate resources or in separate processes need a supported coordination mechanism, or explicitly modeled phased settlement and recovery (Part IV). Running in one process does not by itself guarantee atomicity: two databases in one process still need coordination. Running distributed does not by itself provide a joint commit: something must coordinate it.

The rule is: model at the defined minimum; deploy according to dependencies, capacity, communication cost and transaction guarantees. Fine-grained business expression does not require fine-grained remote deployment.


---

<a id="section-13"></a>

# Part III — Expressing Roles and Services in S++

SPP, APP and PHY separate business from technology and logic from physical implementation, clarifying the work of requirements specialists, technical developers, operators and AI. We then express the model in source. Goods, carts and funding examples introduce role playing, atomic services and scenarios as checkable declarations.


---

<a id="section-14"></a>

# Chapter 12 — Responsibilities of SPP, APP and PHY

S++ separates business from technology, and technical logic from physical implementation. Each S++ domain is written in three kinds of source file:

- **SPP** (`.spp` files) defines the business: participants, roles, contracts, calculations, checks, scenarios and transaction boundaries.
- **APP** (`.app` files) declares the technical contracts needed to run that business: how roles map to tables, which entity plays which role, how the domains are deployed.
- **PHY** (`.phy` files) supplies the physical resources for one environment: the database connection, the quantum store, the adapters.

Every file starts with the line `domain name;`, so the three files of one domain belong together.

## A Complete Minimal Domain

The smallest useful example is a ledger that moves cash between two accounts. Here are all three files. Together they compile and run.

The business file:

```spp
domain ledger;
Entity Account { String code; String owner; quantum long cash; quantum long hold; }
Role Origin short origin;   Role Dest short dest;
take Account as Origin;     take Account as Dest;
Contract Transfer short transfer { long amount; }
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.hold -> origin.hold : transfer.amount;      // a second leg is a second transfer
}
Scenario transferCash(Origin, Dest, Transfer) {
    transaction { move bounds { origin.cash: [0, null]; dest.hold: [0, null]; }; }
}
```

It says: there are accounts with two quantum amounts; in a transfer, one account plays Origin and another plays Dest; a transfer moves the agreed amount of cash from origin to destination, and the same amount of "hold" back the other way; the front end can call `transferCash`, which runs that move in one transaction and refuses to let either debited amount go below zero. Nothing here mentions tables, SQL or connections.

The technical file:

```app
domain ledger;
application basicLedger { environment develop { deploy ledger; transactions { mode: LOCAL; resource: ledgerResource; } } }
tables entities { table ACCOUNT(Account) { primarykey(Account.code); index byOwner(Account.owner); } }
transactions { default at resource ledgerResource; }
scope { local { repository account where (code == account.code) using records findAccount; } }
play Origin by ledger.Account { code = code; cash = cash; hold = hold; }    // role played by an entity (here, or provider.Entity)
play Dest by ledger.Account { code = code; cash = cash; hold = hold; }
```

It says: in the `develop` environment, deploy this domain with local transactions on a logical resource called `ledgerResource`; store accounts in a table `ACCOUNT` keyed by `code`, with an index on the owner; find an account by its code; and both roles, Origin and Dest, are played by the Account entity. `ledgerResource` is only a name here. APP does not say which database it is.

The physical file:

```phy
domain ledger;
phy { environment develop {
    repository records { adapter jdbcObjectRepository; config default = true; config appDdlTables = true;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; config table = "records"; }
    backend ledgerDb { adapter localJdbc; at ledgerResource; repository records; quantumStore q;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
    quantumStore q { adapter jdbcQuantum; config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver";
        config journalStore = "com.servpp.service.transaction.JdbcQuantumJournalStore"; config journalTable = "journal"; config valueTable = "vals"; }
} }
```

It says: in `develop`, the logical resource `ledgerResource` is an in-memory H2 database reached through JDBC, and the quantum store keeps its journal and values in two tables of that database. Moving to PostgreSQL in production means writing another PHY environment. The SPP file does not change, and neither does the APP file unless the mapping itself changes.

![Figure 12.1 — The three files of the ledger domain, linked by names: SPP roles are bound in APP, and APP's logical resource is made physical in PHY](../en/figures/part-03-the-spp-language/12-three-layers.svg)

*Figure 12.1 — The three files of the ledger domain, linked by names: SPP roles are bound in APP, and APP's logical resource is made physical in PHY.*

## Who Owns Which Layer

| Layer | Content | Primary responsibility |
|---|---|---|
| SPP | Buyer, merchant, agreement, qualifications, amounts and transaction boundaries | Business developers, or requirements specialists who know the language |
| APP | Storage mappings, role players, interfaces and technical contracts | Technical developers and integrators |
| PHY | Databases, endpoints, resources and physical representations | Operators, with adapters supplied by technical developers |

A membership discount belongs in SPP. SQL, transport protocols and the integration of an external system do not. Requirements specialists who know the language can write business models that compile; technical developers connect their roles and contracts to real systems.

APP also organizes duplicate-request protection, numbering, logical resources and the deployment of domains. PHY selects databases, protocols, numeric representations, endpoints and runtime resources. A new protocol or representation may first need an adapter written by a developer before PHY can select it.

APP mappings can fix part of a selection in the declaration. A repository where-term may compare a column with a named constant of the column's type instead of a parameter field:

```text
repository rows where (groupCode == HOME and sequence >= FIRST) homeFrom;
```

with `const String HOME = "H";` and `const int FIRST = 2;` declared in the SPP source. The constant may be a string, a number or a boolean. It cannot be used with `in`, and there is no inline literal: declare a named `const`.

A where-term may also name a fact of a role's performer, or follow a reference from one participant to another. Suppose a `Member` role plays a `Person` entity (`take Person as Member { mapsame; }`), so the member stores only its code and the current email belongs to the person, and a `Ticket` contract has an `owner` of type `Member`. Two queries find rows by those facts:

```text
repository member where (email == search.email) using records byEmail;
repository ticket where (owner.email == search.email) using records byOwner;
```

The first finds a member by the performer's indexed email. The second follows the ticket's owner to the member and then to the same person; a longer path such as `member.account.number` follows two declared foreign keys. Every step must be single-valued. A missing link matches nothing, and an unknown path, an ambiguous performer or a missing key mapping is the compile error `QUERY_COLUMN_UNKNOWN`. The tables beside it declare the keys that make the lookup indexed:

```text
tables entities { table PEOPLE(Person) { primarykey(Person.code); unique index byContact(Person.email); } }
tables contracts {
    table TICKETS(Ticket) {
        primarykey(Ticket.number);
        foreignkey(Ticket.owner) references Member;
        index byAssignee(Ticket.owner);
    }
}
```

Declare an index on the table that owns the final fact (`Person.email`) and on each referencing foreign key or mapped performer key, unless the primary key or another declared index already supplies the leading columns; a missing prefix is `QUERY_NOT_INDEXED` or `QUERY_RANGE_ORDER`. Joined keys accept `==` and `in`; range and tuple bounds stay on the result table. The result rows keep the ordering, limit and read revision of the result table, so a later update or delete of a found row is checked against the revision that was read. The native runtime and the Spring target support local foreign keys and mapped performer keys (the native runtime also a cross-domain reference on the same database); the TypeScript Nest target also supports them (equality and `in`, emitted as correlated subqueries). An external or independent performer path in a joined predicate stays with the native runtime, and the TypeScript target stops with `TS_TARGET_UNSUPPORTED` for it.

## Drawing the Line: Three Examples

- **Order numbers.** A number that the buyer sees and quotes on the phone has business use, so it can belong to SPP. An internal storage key, used only by the database, is supplied by the compiler and the runtime. The business model does not declare a technical ID for it.
- **Rounding.** "Round the line amount half up to two decimals" is a business rule, so it is written in SPP. Whether the number is stored as a decimal column or as a scaled integer is physical, so it belongs to APP and PHY.
- **Payment.** SPP states that the buyer's wallet goes down by 100 and the merchant's cash goes up by 100, and that an order receipt results. APP organizes storage and integration and picks an execution that honors the transaction boundary. PHY supplies the actual database and quantum store.

## Deterministic Generation and Review

The compiler, the code generators and the runtime derive the repetitive code from these declarations: models, mappings, query and save integration, interfaces and storage. With the same source, configuration and tool version, the output is the same. Humans and AI therefore maintain much less implementation code by hand.

Each group reviews its own layer. Business specialists check roles, formulas, conditions and settlement results against the requirements. Technical developers check mappings and adapter guarantees. Operators check resources and configuration. An AI assistant can change only the layer concerned, instead of regenerating business and infrastructure code mixed together.

Generation does not prove that the business is right, or that an adapter keeps its promises. Requirements, exceptions, expected results and real execution still need testing, and a change in the toolchain needs its own review.

## Locate a Change in Its Layer

A new membership discount changes an SPP calculation. A new customer system changes the APP mapping and integration. A new production database or endpoint changes PHY.

The following chapters introduce the SPP source forms one by one. Part V, Chapters 23 to 27, extends the benefits of the separation to technical services for performance, security, reliability and governance.


---

<a id="section-15"></a>

# Chapter 13 — Declaring Business Types: Entity, Reference, Role and Contract

SPP has four kinds of business type. Each answers a different question:

| Type | Question it answers | Pet store example |
|---|---|---|
| `Entity` | What exists on its own and is owned by this domain? | Person in the customer domain |
| `Reference` | What does this domain use that another domain owns? | Person, as seen from the shop |
| `Role` | In which capacity does something take part? | Buyer, Goods, OrderLine |
| `Contract` | What did an activity agree or record? | WalletFundingAgreement, ShopOrder |

Together they say what each fact means and which domain is responsible for its lifecycle (creating, changing and retiring it). This chapter also covers how to name fields in these types: when an identifier field is allowed, and which words may be used as names.

![Figure 13.1 — The four kinds of business type across a provider domain and a consumer domain](../en/figures/part-03-the-spp-language/13-business-types.svg)

*Figure 13.1 — The four kinds of business type across a provider domain and a consumer domain.*

## Natural Entities and External References

An **Entity** is something that exists on its own and that the current domain owns. The customer domain owns Person (from [customer.spp](../../demos/petstore/src/main/spp/customer/customer.spp)):

```spp
Entity Person {
    business("Customer-domain subject registration number") String customerNumber;
    String name;
    String email;
    String address;
}
```

The shop domain also needs a person's name and address, but it does not own persons. It must not create or delete them. It declares a **Reference** instead (from the [shop's external entities](../../demos/petstore/src/main/spp/petshop/shared/petshop-01-external-entities.spp)):

```spp
Reference Person from customer.Person {
    business("Customer-domain subject registration number") String customerNumber;
    String name;
    String email;
    String address;
}
```

`from customer.Person` makes the origin explicit: these facts come from the customer domain, which keeps the lifecycle. The Reference lists only the fields the shop uses. APP and PHY decide how the facts are fetched: from the same database when the domains run together, or from a remote service when they do not (Chapter 11).

A Reference can point to a provider's entity, role or contract. In every case it identifies where the facts come from, without taking lifecycle maintenance away from the provider.

## Roles and Contracts

A **Role** is a participating identity. Buyer is a shopping identity; Goods is a selling identity. [Chapter 3](../en/part-01-roles-and-services/03-roles.md) introduced roles and [Chapter 14](../en/part-03-the-spp-language/14-take.md) shows how they are composed.

A **Contract** records what one activity agreed or produced. ShopOrder records the ordering terms; PaymentAgreement records the payment terms. Later activities refer to an existing contract instead of repeating the activity: payment, shipping and return scenarios all refer to the order, without running the ordering scenario again.

A short pet store contract (from the [payment model](../../demos/petstore/src/main/spp/petshop/payment/petshop-00-model.spp)):

```spp
Contract WalletFundingAgreement {
    Buyer buyer;
    SettlementAccount source;
    decimal(19, 2) amount;
}
```

It names the participants of one funding activity, the buyer and the source account, and the agreed amount. The contract records the terms; services carry out the changes. `transferWalletFunds` (Chapter 5) reads `walletFundingAgreement.amount` to know how much to move.

A contract corresponds to a defined business activity. It is not a general-purpose wrapper for a list or a return value.

## Constituent Facts and Independent Participants

Look at the order contract:

```spp
Contract ShopOrder {
    business("Order reference presented to the buyer") String orderNumber;
    Buyer buyer;
    OrderStatus status;
    OrderLine[] lines;
    int reservedQuantity;
    decimal(19, 2) subtotal;
    decimal(19, 2) discount;
    decimal(19, 2) shipping;
    decimal(19, 2) total;
    String address;
    String tracking;
    String reason;
}
```

Each order line keeps its goods, its quantity and its agreed unit price. The total is a **constituent fact** of the order: a value that belongs to the agreement. It is not a separate participant, so there is no "Total" role. A thing deserves its own role only if it really takes part in activities and has a lifecycle of its own. Buyer does; a total does not.

The order also *contains* its lines (`OrderLine[] lines`). Containing is not the same as playing. ShopOrder does not play OrderLine; it holds a list of them. Composition (one thing contains another) and role playing (one thing takes part in the capacity of another) are separate relationships.

## Internal Keys and Business IDs

Every stored entity needs a technical identity, for the database and for references between rows. S++ provides one automatically: an internal key that the business model never sees. So database uniqueness alone is no reason to declare an `id` field.

Habit pushes developers to add fields such as `id` or `customerId` anyway. In a business model such a field suggests that some business credential exists, when often none does. The compiler therefore warns about habitual identifier names: `id`, `version`, `rowKey`, `rowId`, `requestId`, `recordId` and any name ending in `Id`. The warning is `SPP_TECHNICAL_FIELD_NAME`. It is a warning, not an error: the build continues. A blank explanation, `business("")`, is an error.

When an identifier really serves the business, the keyword `business` explains its purpose and removes the warning. A receipt number that customers use to look up their result is one example:

```spp
Entity Receipt {
    business("Business receipt number used by customers to look up and verify the outcome") String receiptId;
}
```

In review, ask: who uses this number, in which activity, and how does it help them process or verify something? The `business` text records that answer. It explains a purpose; it does not merely claim that the value is unique.

## Missing numbers and enum codes

A discount of zero can mean a price was checked and no discount applies. A missing discount can mean the price has yet to be checked. Declare that distinction on the field.

```spp
Enum Reason { REVIEW, OTHER: "Other" }
Enum Outcome { APPROVED, UNKNOWN: other, MISSING: null }
Contract Offer { long quantity; decimal(15,2)? discount; Reason reason; Outcome outcome; }
```

An omitted `quantity` reads as zero. An omitted `discount` stays null in a request, a stored row or a list element made with `+= {...}`. A supplied zero passes `offer.discount != null`. The suffix follows the complete type, as in `int?`, `long?` or `decimal(15,2,HALF_UP)?`. For a model supplied by another team, APP can declare the same policy with `nullable Offer.discount;`.

The wire code `"Other"` selects `Reason.OTHER`. A missing reason stays null and an unknown code fails decoding. Only `: other` declares a fallback. It preserves the original unknown code for output. The optional `: null` member takes precedence for null input. If only `: other` is declared, it also handles null.

## Names and Keywords

Keywords are contextual. A word that starts a declaration or a statement (`transaction`, `check`, `query`, `update`, `default`, `domain`, `quantum`, `other` and the type names) is also a legal name for a field, a local variable, a member (`order.update`), an enum value or an argument. A business term never has to be bent to avoid the language:

```spp
Contract Ticket { String check; String default; Mode mode; }
Enum Mode { transaction, update, other }
atomic calculate relabel(Ticket) { String delete = ticket.check; ticket.default = delete; }
```

Only the literals `null`, `true` and `false` stay reserved, plus a field named `class` (its Java accessor would override `getClass()`). A type, entity or service still cannot be named after a keyword. Generated code escapes each name for the target language and quotes it for SQL, so a column called `limit`, `order`, `group` or `user` is created and queried as a quoted identifier on H2 and PostgreSQL.

The pet store organizes its models by function: membership, goods, cart, orders and so on. See the [Petstore source guide](../../demos/petstore/docs/language-tour.md).


---

<a id="section-16"></a>

# Chapter 14 — Composing Roles: take, Field Mappings, play and Role Storage

A role is two things at once: a business identity, and the data structure that services read. A role does not depend on any one player, but its members must be written out. This chapter shows the four tools for building roles:

| Tool | Where | What it does |
|---|---|---|
| Participant members (`Buyer;` inside a role) | SPP | Say which participants a role always contains |
| `take X as R` | SPP | Say which other types can supply or join a role |
| Field mappings inside `take { }` | SPP | Say which source field fills which role fact |
| `play R by Entity` | APP | Bind a role to the entity that plays it, possibly in another domain |

The last section explains how APP stores a role and the links to its players.

## Intrinsic Composition Needs No Repeated take

```spp
Role CartLine {
    Buyer;
    Goods;
    int quantity;
}
```

A line with only a type name, such as `Buyer;`, declares a **participant member**: every cart line contains a buyer and some goods. This is called *intrinsic composition*, because it is part of what a cart line is. `int quantity;` is an ordinary fact of the cart line.

Services read `cartLine.buyer`, `cartLine.goods` and `cartLine.quantity`. Generated Java and JSON keep ordinary bean property names.

Because Buyer and Goods are already members, writing `take Buyer, Goods as CartLine` as well would add nothing. The opposite mistake is worse: declaring only `quantity` and expecting an empty `take` to add the members silently would leave the service contract incomplete. A reader of CartLine should see everything a cart line contains.

A member can also be given an explicit name. If a role contains two buyers, each needs its own name, because the type alone cannot tell them apart.

## take Adds Players Rather Than Replacing Intrinsic Roles

`take` says which types can supply a role. Suppose a cart line can also be created from a reservation:

```spp
take ReservationSource as CartLine;
```

With ReservationSource declared, a cart line created this way combines Buyer, Goods *and* ReservationSource. Quantity remains a fact of the cart line. The intrinsic members are never replaced.

Two rules decide how several `take` lines combine:

- **Commas inside one `take` mean "together".** `take C, D as R` means that C and D take part jointly.
- **Separate `take` lines mean "one or the other".** `take A as R;` and `take B as R;` are alternatives.

```spp
Role R;
take A as R;
take B as R;
take C, D as R;
```

Here an R is made from A alone, or from B alone, or from C and D together: the valid combinations are `{A}`, `{B}` and `{C, D}`. Each stored R uses one complete combination. Separate A and B lines do not make A and B joint, and C cannot appear without D.

Intrinsic members join every alternative:

```spp
Role R { R1; R2; }
take A as R;
take B as R;
take A, B as R;
```

The valid combinations are `{R1, R2, A}`, `{R1, R2, B}` and `{R1, R2, A, B}`. R1 and R2 are always present. When a role has no `take` at all, its intrinsic members alone are the only combination. To store an R, one complete declared combination must be present.

![Figure 14.1 — Separate take lines are alternatives, commas mean together, and intrinsic members join every alternative](../en/figures/part-03-the-spp-language/14-take-combinations.svg)

*Figure 14.1 — Separate take lines are alternatives, commas mean together, and intrinsic members join every alternative.*

At run time, the request decides which combination applies. If a request supplies the participants of several `take` lines together, they are joint; if it supplies only one line's participants, that line is chosen. A role that is never found or filled stays blank and unidentified. It is not created implicitly just because other roles share its players, and a lookup of a sibling role keeps its own key. In storage, the identities of players that are not active are null (inline layout) or absent (separate layout); see the last section.

The chain of identities stays visible. If Person plays Buyer and Product plays Goods, a cart line can be traced back to that person and that product, while Buyer and Goods remain distinct business identities in between.

A role can also be identity-only, with no fields:

```spp
Role Goods;
take Product, Package as Goods;
```

Here Goods is made from a product and a package together. Their fields are **not** automatically copied into Goods. If services need facts on Goods, declare them on the role and map their sources. A role with no fields still expresses an identity: "this product, in this package, is being sold".

## Field Mappings: Filling Role Facts

When a role's member and a player match uniquely, S++ maps the whole participant automatically. Scalar facts (single values such as a name or a price) need a mapping when their names differ or when several sources could supply them:

```spp
Role OrderLine {
    Goods;
    String name;
    decimal(19, 2) unitPrice;
    int quantity;
}

take Goods as OrderLine {
    String name = name;
    decimal unitPrice = price;
}
```

Goods is an intrinsic member of OrderLine. The mapping says: the order line's `name` comes from the goods' `name`, and its `unitPrice` comes from the goods' `price`. This is how the order line captures the agreed price at the moment of ordering (Chapter 3). A mapping can only target facts declared on the role. It never adds new fields silently. If two sources could fill one fact, the mapping must choose explicitly.

Three shorthand forms exist:

- `mapsame;` maps every field that has the same name and a compatible type in both. It must be written; an empty `take { }` block does not imply it. Loading `Product.name` does not by itself make it `Goods.name`. When the player's fact is a quantum fact (a balance) and the role's field of the same name and type is a plain one, `take Account as View { mapsame; }` copies the value the position currently holds into the plain field, which is how a role can show a balance. The copy goes one way only: a quantum fact of the role is never filled by a `take`; a balance moves only by a transfer. The same rule holds when a take is used as a value (`held = account;`): if the take would map a quantum fact of the player onto a quantum fact of the role, the compiler rejects it (`A take copies no quantum fact: ...`), because a quantum fact of a role is the position of its player, not a copy of a value. Leave that fact out of the take, or map it to a plain role fact.
- `takeall;` imports all source properties into the role. It still works, but new models should prefer a complete role declaration, so that the facts services depend on stay visible.
- Collections keep the identity of each element. A list of goods is not turned into one scalar player. When several members share a type, they still need explicit names.

## Binding a Player in APP

An SPP `take` joins roles in the business model. APP can also bind a role to a player in another domain, with `play`. The pet store binds its buyer to the customer domain's person:

```app
play Buyer by customer.Person {
    customerNumber = customerNumber;
    name = name;
    email = email;
    address = address;
}
```

The mapping lists the role facts that the player supplies.

A role carries all the facts of one player: the player named in the APP `play` if there is one, otherwise the first `take` in declaration order. Further `take` lines of the same role only map their own sources onto those facts; they add none.

One entity can play two roles. In a transfer between two accounts, Origin and Dest are both played by Account (Chapter 12). Both roles then address the same stored facts under different business names. When a quantum update moves `origin.cash -> dest.cash`, it books the change on the stored Account rows behind each role: one conserved attribute moves between two positions.

### Updating a role played in the same domain

A role played by an entity of the same domain can be saved with its built-in update. In this stock count, the role Slot is played by the entity Item:

```spp
Entity Item { business("Item id") String id; long qty; String note; }
Role Slot { String id; long qty; }
Contract Count { long counted; }

atomic calculate recount(Slot, Count) { slot.qty = count.counted; }

Scenario recountSlot(Item, Slot, Count) {
    findItem;
    identify(item);
    findSlot by item;
    recount;
    transaction { updateSlot; }
}
```

```app
play Slot by shop.Item { id = id; qty = qty; }
```

`updateSlot` writes the facts the play maps back to the Item row, in the same transaction and against the revision the scenario read. If item I-7 has quantity 12 and the note "top shelf", and the count says 10, the row ends with quantity 10 and the note unchanged. The player still does the storing; the role has no table of its own.

The compiler guards this write:

- Only `update` is allowed. `insertSlot` and `deleteSlot` are refused: a role cannot create or remove its player.
- The play must map the player's primary key (`id = id` here), so the write finds exactly one row.
- One scenario may not write the same row twice. `updateSlot` together with `updateItem` is refused, because one write would silently undo the other.

A role played by an entity of another domain stays read-only. A change goes through a service of the domain that owns the entity.

## Stable Role Identity and APP Storage

A role that is stored (such as a cart line) needs its own identity, and that identity must not change when the role later gains a new kind of player. APP handles this.

A role table without an explicit key receives an APP-only text key called `roleId`. A named, independent key can be declared:

```app
tables roles {
    table SHOP_CART_LINES(CartLine) {
        primarykey notnull String cartLineId;
        identity independent;
        performers in SHOP_CART_LINE_PLAYERS;
    }
}
```

The runtime generates `cartLineId` when a cart line is inserted, and later reads, updates and deletes use it. SPP never declares or changes it. The keys of the players (the buyer's key, the goods' key) are relationship facts, not the role's primary key by default. Older models with explicit business keys or composite keys are still supported. Business uniqueness and physical identity are separate concerns.

The links from a role to its players (its *performers*) can be stored in two layouts:

- `performers inline;` stores each player's identity in extra columns of the role table.
- `performers in TABLE;` stores them in a separate association table, joined through the role's stable identity. The current JDBC implementation uses the columns role_type, role_id, performer_type and performer_key.

Both layouts store identities only, not copies of the players' facts.

![Figure 14.2 — A stored role has its own stable key; its players are linked inline or through an association table](../en/figures/part-03-the-spp-language/14-role-storage.svg)

*Figure 14.2 — A stored role has its own stable key; its players are linked inline or through an association table.*

Role rows and association rows are written in the same local transaction and roll back together. Nested participants carry their technical identity in private persistence metadata, not in business properties. Whether ordinary facts are stored as current values or as snapshots is a separate policy; agreed order prices, for example, still belong in the role's snapshot storage.

Adding a new kind of player later does not invent history. Existing rows do not get backfilled relationships; the business rules decide whether the new relationship is required. With the inline layout, a new player type needs new columns and therefore a schema migration. With the separate layout, new association rows can simply be added. APP chooses the layout; PHY chooses the database and deployment. Neither changes the business cardinality or obligations.

See the [composition and storage specification](../references/role-composition-and-storage.md) for the full rules.


---

<a id="section-17"></a>

# Chapter 15 — Atomic Services: Query, Check, Calculate, Update and Quantum Update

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

A query need not load the whole role chain. Property analysis and caching can reduce what is read, as described in [Chapter 11](../en/part-02-service-cooperation/11-deployment-granularity.md).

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

![Figure 15.1 — What a failing check stops depends on the bare block around it](../en/figures/part-03-the-spp-language/15-check-scope.svg)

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

This definition is from the [pricing source](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp). [Chapter 16](../en/part-03-the-spp-language/16-calculation-and-rules.md) covers the language of calculations: rounding, collections, numbers and dates.

## Ordinary Updates Apply Changes

Ordinary updates are also built in. After the facts are complete, a scenario calls the standard insert, update or delete service of a participant type, inside a transaction. This is the transaction of the pet store's order placement (from [order placement source](../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp)):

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

<a id="section-18"></a>

# Chapter 16 — Writing Calculations: Rounding, Collections, Numbers and Dates

A calculation derives candidate facts from facts that are already loaded, using formulas, conditions and loops. This chapter is a guided tour of the calculation language: rounding, the order of rules, collections and arrays, filters and totals, missing values, numbers and dates. SPP states the business arithmetic; PHY chooses how numbers are physically represented. There is no function library: text, dates and mathematics are all written with operators.

## Make Rounding a Business Rule

A line amount is the unit price times the quantity, rounded to two decimals as agreed with the customer. In `priceLine` (Chapter 15), `.roundHalfUp(2)` states that rule in the source. Rounding is a business decision: if the business has not asked for rounding, the size of a database column or a default precision must not silently change a value.

How the number is stored is a separate, physical choice. Java's BigDecimal is one option; a scaled integer is another. Even exact decimal arithmetic cannot represent every result exactly: one divided by three has no finite decimal form. So whenever a result may have more digits than its field can hold, the business must say how to round it.

A result can also declare its precision, scale and rounding mode, such as `decimal(15,0,DOWN) qualifiedUnits;`, and the calculation then uses ordinary division: the repeating quotient of 0.29 by 0.03 is computed at high precision and the assignment rounds it toward zero to 9. A calculation local can declare the mode the same way, for example `decimal(18,6,HALF_UP) rate`. If a calculation may lose fractional digits at a target that has a scale but no rounding mode, the compiler warns and uses `DOWN`. Choosing the mode in SPP keeps the business rule the same across PHY representations.

## Rules Execute in Defined Order

A calculation runs from top to bottom, like ordinary code. The pet store's quotation (`quoteOrder` in the [pricing source](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp)) works in this order:

1. Build one order line per cart line, price it with `priceLine`, and add its amount to the subtotal.
2. Give VIP members a discount of 10 percent of the subtotal, rounded half up to two decimals.
3. Set shipping to 8, or to 0 when the subtotal minus the discount is at least 100.
4. Total = subtotal − discount + shipping, rounded half up to two decimals.

Each rule uses the facts as they are at that point. The shipping rule sees the discount because the discount was calculated first. Swap steps 2 and 3 and free shipping would be decided on the undiscounted subtotal: a different business rule.

`if`, `switch`, `while` and `for` give deterministic control flow. This is not a rule engine, where rules fire again and again whenever their conditions match, and it is not a way to call arbitrary Java. Formulas use only the supported expressions and the calls allowed between calculations.

## Collections and Internal Lines

A participant can be a one-dimensional collection, such as `Goods[]`. A query fills it; a calculation loops over it. The quotation, for example, loops over the cart lines and the goods list and builds new order lines inside the order. A calculation may change the facts of a scalar participant, but it cannot replace the participant with another object. For a collection participant, the list itself stays the same while its contents change.

The syntax accepts `Goods[][]`, but the current query, update and calculation implementations do not support collections of collections as participants. The examples use one dimension; support may be added if real demand appears.

A subtotal calculation (an illustration; the domain and type declarations are left out):

```spp
atomic calculate sumOrderLines(ShopOrder) {
    shopOrder.subtotal = 0;
    for (OrderLine line : shopOrder.lines) {
        shopOrder.subtotal += line.amount;
    }
}
```

The loop runs the lines one after another. Processing lines in parallel would need explicit per-branch results, a safe way to combine them and runtime support, so the language does not do it implicitly.

## Arrays as Built-in Collections

A participant field can itself be an array with declared order and identity, so structures such as an order book need no hidden containers. From the S++ Exchange (rebuilt from the open-source OPEX exchange) case (Chapter 38):

```spp
Entity MarketAccount short market {
    String(16) symbol;
    quantum decimal(32,14) cash;
    BookQueue[] bids ordered by price unique;
    BookQueue[] asks ordered by price unique;
    QueueItem[] fresh;
}

Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
    retire when items.length == 0;
}
```

|Form|Meaning|
|---|---|
|`xs += x`, `xs -= x`|Append (an ordered array inserts by key; `unique` rejects a duplicate key); remove by element identity|
|`xs += {amount: fee}`|Append a new element with the listed fields set; unlisted fields keep their defaults and quantum fields start at zero; field names and types are checked at compile time|
|`xs.first`, `xs.last`, `xs.length`|End elements (null when empty) and length|
|`xs[price <= limit]`|Filtered sub-array in the original order; elements are references (see "Set Membership, Filters and Aggregates" below)|
|`for (X x : xs)`, `for (X x : -xs)`|Forward and reverse traversal|
|`retire when ...`|Elements that satisfy the condition at the end of the service are removed; their quantum fields must be zero|

Sums, minima and maxima are operators on a filtered projection (next section); other aggregation is an explicit loop. A new element's quantum fields start at zero and change only through transfers in the same service, and an array being traversed cannot be appended to or removed from. Iteration order is deterministic, so replicas that execute the same command reach the same result. APP may bind an array to a physical structure (Chapter 24) without changing these semantics.

## Set Membership, Filters and Aggregates

`x in {A, B, C}` and `x not in {A, B, C}` test a scalar against constants. The elements are enum values, literals or named constants of the type of `x`; a mixed set or a non-constant element is a compile error. The compiler emits the equality chain a person would write by hand, on every target, so there is no run-time set object:

```spp
if (order.phase in {Phase.SAVED, Phase.DELETED}) { reset; }
order.known = order.kind not in {"retail", "wholesale"};
```

`a[cond]` filters an array of participants. Inside the brackets a bare name is a field of the element, `==` is the only equality, and the condition must be boolean. (When the expression in the brackets is a number instead, `xs[0]` or `xs[page.at + 1]`, it reads the element at that position, counting from 0. A position outside the array rejects with `SPP_ARRAY_RANGE`, so test `xs.length` first. Assigning to `xs[i]` is not supported.) A local variable that has the same name as an element field is a compile error; rename the local. A chain of `a[cond]` and the members below compiles to one loop with no intermediate array:

|Form|Result|
|---|---|
|`lines[status == OPEN]`|The matching elements, in order|
|`lines[status == OPEN].first`, `.last`|One element, or no value (null) when nothing matches|
|`lines[status == OPEN].first.code`|The field of the first match, or no value|
|`lines[status == OPEN].exists`, `.empty`|Boolean|
|`lines[status == OPEN].length`|The number of matches|
|`lines.amount`, `lines[status == OPEN].amount`|Projection: the field values as an array|
|`lines[status == OPEN].amount.sum`|Exact decimal sum; 0 when nothing matches; a null field counts as 0|
|`.min`, `.max` on a numeric projection|Smallest or largest value; no value when nothing matches|

An array member (`length`, `first`, `last`, `exists`, `empty`, `sum`, `min`, `max`) wins over an element field of the same name. When there is no value, `.min`, `.max` and `.first.field` assign null to an optional number (`decimal(12,2)?`) and zero to an ordinary one. A supplied zero counts as a value in `.min` and `.max`. Guard with `.exists` when zero would be misleading:

```spp
if (lines[status == Status.OPEN].exists) { order.biggest = lines[status == Status.OPEN].amount.max; }
order.openTotal = lines[status == Status.OPEN].amount.sum;
```

These replace the `||` chains and search loops that a membership test or a total used to need.

## Absent Values and Nested Lists

A bare name inside a filter may be compared with `null`, so a filter can ask which elements have no text, no date or no enum value. For `decimal(12,2)? amount;`, `xs[amount != null]` selects every supplied amount, including zero. If the declaration omits `?`, a missing amount defaults to zero, so `xs[amount != null]` selects every element.

```spp
atomic calculate markGaps(Cart) {
    cart.unnoted = cart.items[note == null].length;
    cart.hasGap = cart.items[due == null].exists;
}
```

A list that a request leaves out is an empty list, not null, and so is a list inside a list element. `for`, filters, `.length` and `.sum` simply see no elements.

A calculate called from a loop takes the loop element as an explicit argument. A call without an argument list binds only the caller's own parameters, by type, and a loop variable is not a parameter:

```spp
atomic calculate priceItem(Item) { item.amount = item.qty * 2.00; }
atomic calculate priceAll(Cart) {
    for (Item i : cart.items) { priceItem(i); }
}
```

A total over two list levels is a loop over the outer list with a filter over the inner one. A chain does not run through an array-valued field (`cart.items.details[...]` is not supported), because a projection reads a scalar field of a one-level array:

```spp
atomic calculate feesByLoop(Cart) {
    for (Item i : cart.items) {
        cart.fees += i.details[kind == Kind.FEE].total.sum;
    }
}
```

## Appending an Object Literal

An element can be built where it is appended, listing only the facts that matter:

```spp
atomic calculate addFee(Statement) {
    statement.lines += {amount: statement.fee, code: "FEE"};
}
```

The fields not listed keep their defaults, and quantum fields of the new element start at zero; they move only through `a -> b : x`. The compiler checks every listed field name and type against the element type of the collection, rejects a field listed twice, and rejects a quantum field in the literal. The literal works on collections of participants; for numbers and strings write `xs += value`.

## Negative Numbers

A constant or an expression can be negative: `const int NOT_FOUND = -1;`, `x = -amount;`, `balance > -100`. The unary minus applies to any number, including a constant, a field or a parenthesised expression. A sign before a text or boolean is a compile error. A constant takes one optional sign followed by a numeric literal.

## Numeric Operators and Properties

Powers, roots and logarithms are operators, not library calls:

```spp
atomic calculate monthlyRate(Offer) {
    offer.monthly = (1 + offer.annual) ^ (1 / 12) - 1;
    offer.spread = (offer.bid - offer.ask).abs;
    offer.growth = (1 + offer.monthly).ln * offer.months;
    offer.shown = offer.growth.roundHalfEven(2).clamp(0, 100);
}
```

|Form|Meaning|
|---|---|
|`x ^ n`|Power. It binds tighter than `*`, `/`, `%` and unary minus and associates to the right: `2 ^ 3 ^ 2` is 512 and `-2 ^ 2` is -4. A literal fraction such as `x ^ (1/12)` is a direct twelfth root; `x ^ 0.5` is a square root|
|`e`, `x.ln`|Euler's number and the natural logarithm of a positive number|
|`x.abs`, `x.sign`|Absolute value (`(a - b).abs` for a difference), and -1, 0 or 1|
|`x.roundDown(n)`, `x.roundUp(n)`, `x.roundHalfUp(n)`, `x.roundHalfEven(n)`|Rounding at a decimal scale of `n` places; `x.floor` and `x.ceil` give whole numbers|
|`x.clamp(lo, hi)`|Bounding to an inclusive interval with `lo <= hi`|

The properties also apply to literals and parenthesised expressions (`3.ln`, `(1 + r).ln * n`). A single `|` is not available in business expressions; `||` is logical OR. Arithmetic uses a decimal context of 34 significant digits with half-even rounding, so results do not depend on the platform. A zero to a negative power, a negative base with a fractional exponent and the logarithm of a non-positive number are business rejections.

## Dates by Operators

`Date` is a calendar day without a time zone. It maps to `java.time.LocalDate` and to a DATE column. Dates are handled with operators, not functions:

```spp
atomic calculate schedule(Loan) {
    loan.dueDate = loan.startDate + 30 days;
    loan.reviewDate = loan.startDate + 2 months;
    loan.maturity = loan.startDate + 1 year;
    loan.elapsedDays = (loan.asOfDate - loan.startDate) / 1 day;
    loan.overdue = loan.dueDate < loan.asOfDate;
    loan.inGrace = loan.asOfDate in [loan.dueDate, loan.dueDate + 5 days];
    loan.lastDayOfMonth = loan.dueDate.monthEnd;
}
```

|Form|Meaning|
|---|---|
|`d + n days`, `d - n months`, `d + n years`|A date moved by a whole number of calendar units; the unit may be singular or plural (`1 day`, `2 days`)|
|`b - a`|The distance between two dates; it is only meaningful divided by a quantity|
|`(b - a) / 1 day`|The whole number of units between the dates, divided by the number and truncated toward zero; days, months and years are accepted|
|`a == b`, `a != b`, `a < b`, `a <= b`, `a > b`, `a >= b`|Comparison; only `==` and `!=` accept null|
|`d in [a, b]`|True when `a <= d <= b`; both ends are inclusive and an empty range holds no date|
|`d.year`, `d.month`, `d.day`|The parts of the date as numbers|
|`d.dayOfWeek`, `d.dayOfYear`|ISO day of week (Monday is 1, Sunday is 7) and the day number within the year|
|`d.isLeapYear`, `d.daysInMonth`|Calendar facts about the date|
|`d.monthStart`, `d.monthEnd`, `d.yearStart`, `d.yearEnd`|The first and last day of the month and of the year, as dates|

Adding months or years keeps the day number when the target month has it and otherwise clamps to the last day of the month: January 31 plus 1 month is February 28, or February 29 in a leap year. Properties are read-only. A quantity is a whole number (`1.5 days` is a compile error); an expression that is not a whole number at run time, a null date in an operator other than `==` and `!=`, and a result outside the supported calendar reject the scenario with `SPP_DATE_AMOUNT`, `SPP_DATE_NULL` and `SPP_DATE_RANGE`. Date operators are compile errors in quantum transfer amounts, quantum services and APP expressions.

## Instants: DateTime

`DateTime` is a point in time in UTC with millisecond precision. It maps to `java.time.Instant` and to a `timestamp(3) with time zone` column, and it never depends on the time zone of the JVM, Node or database session. Like `Date`, it is handled with operators:

```spp
const DateTime Launch = DateTime("2026-12-10T10:00:00Z");
atomic calculate plan(Shift) {
    shift.late = shift.ends + 90 minutes;
    shift.minutes = (shift.ends - shift.starts) / 1 minute;
    shift.hours = (shift.ends - shift.starts) / 1 hour;
    shift.early = (shift.starts - shift.ends) / 1 minute;
    shift.onBreak = shift.breakAt in [shift.starts, shift.ends];
    shift.afterLaunch = shift.starts >= Launch;
    shift.day = shift.starts.date;
    shift.midnight = DateTime(shift.day);
}
```

|Form|Meaning|
|---|---|
|`DateTime("2026-12-10T10:00:00Z")`|A constant. The only text is `YYYY-MM-DDTHH:MM:SSZ` with an optional fraction of one to three digits and an upper-case `T` and `Z`; offsets, lower-case letters, a space for `T`, missing seconds and leap seconds are refused. A constant that is not an instant is a compile error|
|`DateTime(text)`, `DateTime(d)`|A run-time text (a bad one rejects with `SPP_DATETIME_INVALID`), or midnight UTC of a `Date`|
|`t + n hours`, `t - n minutes`, `t + n seconds`, `t + n days`|The instant moved by a whole number of fixed units (`n` that is not whole rejects with `SPP_DATE_AMOUNT`). There are no months or years: a month is not a fixed length|
|`(b - a) / n unit`|The whole number of units (`second`, `minute`, `hour`, `day`) between two instants, **rounded toward negative infinity**|
|`==`, `!=`, `<`, `<=`, `>`, `>=`, `t in [a, b]`|Comparison; `in` is inclusive at both ends|
|`t.date`|The UTC calendar day, as a `Date`; read calendar parts from it (`t.date.year`)|

Two rules differ from `Date`. First, the difference of two instants is floored: when `b` is 61 seconds earlier than `a`, `(b - a) / 1 minute` is `-2`, and in the example a shift of 2 hours 30 minutes 30 seconds gives `150` minutes while the same span reversed gives `-151`. A `Date` difference such as `(b - a) / 1 day` keeps its truncation toward zero, so a distance of minus one and a half days is `-1`. Second, `Date` and `DateTime` never mix implicitly: write `t.date` or `DateTime(d)`. A `const Date` cannot be built with `DateTime(...)`, nor the reverse. A result outside `0001-01-01T00:00:00.000Z` to `9999-12-31T23:59:59.999Z` rejects with `SPP_DATE_RANGE`. Write `t = t + 1 hour`; `t += 1 hour` and text concatenation with an instant are not available.

A request, a reply, a stored JSON fact (an array element, a nested participant, a `DateTime[]`) and the replayed result of an idempotent request all carry the same canonical text `YYYY-MM-DDTHH:MM:SS.SSSZ`, always with three fraction digits, on the native, Spring and TypeScript targets; a JSON number is refused. A request whose instant text is not valid is refused before the scenario runs with `SPP_DATETIME_INVALID`. Inside a filter, compare the field itself (`legs[dep >= cutoff]`); `legs[dep.date == d]` is refused, so compare an instant range (`dep >= DateTime(d) && dep < DateTime(d) + 1 day`) or test it in a loop. A repository query may use a DateTime column as a condition, and every target compares it as an instant. A DateTime cannot be a primary key, a unique index, a business number or an ordering key, and it is refused in quantum services and push groups; its column has no APP override.

## Date Literals, Enum Values and Blank Text

A date constant is written `Date("2026-12-10")` or `Date(2026, 12, 10)`. A constant that is not a calendar day is a compile error, a computed one rejects with `SPP_DATE_INVALID`, and `isDate(y, m, d)` tests the parts without rejecting. A date is never an eight-digit integer: keep the field a `Date` and use `d.year`, `d.month`, `d.day` and `d + n months`. The old integer helpers (`isGregorianDate`, `dateYear`, `dateMonth`, `dateDay`, `dateEpochDay`, `addUtcMonths`) and the text helpers `isAsciiDigits` and `parseUnsignedInteger` are reported as `SPP_LEGACY_SYNTAX`; write `s.isDigital` and `#s` for the text ones.

```spp
atomic calculate open(Clock) {
    clock.day = Date("2026-12-10");
    clock.end = Date(2026, 12, 31);
    clock.valid = isDate(clock.y, clock.m, clock.d);
}
```

An enum can carry values. Each member supplies the values as literals. Read the values through a field or an indexed array element, for example `week.days[week.n].iso`. To filter on a value carried by an enum, iterate over the elements and test the value on each element.

`BLANK` is the abstract empty text. `s.isBlank` means `s == BLANK`. The application’s read settings decide which stored values match (empty, spaces or NUL). An assignment can use `BLANK` as a conditional branch, as in `n.code = n.present ? n.memo : BLANK;`. The destination field supplies its representation.

```spp
Enum Period(int months, int days) { MONTHLY(1, 0), WEEKLY(0, 7) }
Role Plan { Period period; int months; String note; boolean blank; }
atomic calculate c(Plan) {
    plan.months = plan.period.months;
    plan.blank = plan.note.isBlank;
}
```

## Reading a Number Before It Is Assigned

A numeric local that is declared without a value, or a numeric field of an object just made with `new T()`, holds its default until it is assigned. Reading it first usually means a statement is missing. The compiler warns `SPP_NUMERIC_UNASSIGNED` and changes nothing else; any earlier assignment, even inside a branch, silences it.

## Candidate and Settled Facts

Everything a calculation produces is a *candidate*: a fact in memory that nobody else can see yet. In the pet store's paid-order cancellation, `preparePaidCancellation` sets `shopOrder.status = OrderStatus.CANCELLED` and computes the quantity to release. At that moment the order is not cancelled. It becomes cancelled only when the scenario's transaction runs the quantum update that returns the money and stock, and the ordinary update that saves the order, and commits. If the database fails before the commit, the candidate is discarded, and no other request ever sees a cancelled order whose money was not returned.

![Figure 16.1 — A calculation produces candidate facts; only the transaction's commit makes them settled and visible](../en/figures/part-03-the-spp-language/16-candidate-settled.svg)

*Figure 16.1 — A calculation produces candidate facts; only the transaction's commit makes them settled and visible.*

This split has two benefits. Formulas can be tested on their own, without a database. And transactions stay short, because the calculations run before the transaction opens.

The split also has a cost to keep in mind: time passes between preparation and commit. Another request may change the same order in between. Version checks on ordinary records, and bounds on quantum settlement, must prevent a prepared candidate from overwriting a newer state; Part IV explains how.

Collection bounds, the per-member limits on a quantum transfer over a list of participants, are described with quantum updates in [Chapter 15](../en/part-03-the-spp-language/15-atomic-services.md).


---

<a id="section-19"></a>

# Chapter 17 — Scenarios: Orchestration, Transactions and Contracts

A **scenario** expresses one defined business activity: its participants, the conditions it requires, the order of its steps and its commit boundaries. It is the entry point that the front end calls. Only the front end calls scenarios: a scenario never calls another scenario, and there are no "helper" scenarios. Shared logic lives in atomic services, which any scenario can call.

A scenario contains no business logic of its own. It does not compute, it does not loop, and it does not move quantities with `->`. It orchestrates: it calls atomic services, in an order, inside the right boundaries.

## Reading a Funding Scenario

From the [wallet funding source](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-fundShopWallet.spp):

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

A larger example, the pet store's order payment (from the [payment source](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp)), shows most of these together:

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

![Figure 17.1 — The order payment scenario: checks and calculations before the transaction, then money first and saves after](../en/figures/part-03-the-spp-language/17-pay-order-phases.svg)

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

<a id="section-20"></a>

# Part IV — Consistency and Execution Guarantees

A correct payment formula is not enough. The system must also find the right participants, protect competing updates and explain every failure. This part shows how S++ turns those needs into guarantees: who owns each fact (Chapter 18), transaction boundaries and locking (Chapter 19), quantum transfers and where they settle (Chapter 20), the different kinds of undo (Chapter 21), and how the source becomes a running program (Chapter 22).


---

<a id="section-21"></a>

# Chapter 18 — Business Facts, Participant Identity and Storage Ownership

Three questions about a fact are easy to mix up. Who is this participant (identity)? Who is allowed to change this fact (ownership)? Where is it stored (storage)? This chapter keeps the three apart. One Buyer can carry facts that three different owners maintain.

## Borrowed and Owned Facts

In Petstore, the shop domain declares a Buyer role:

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

The shop's APP says that a person from the customer domain plays this role:

```app
play Buyer by customer.Person {
    customerNumber = customerNumber;
    name = name;
    email = email;
    address = address;
}
```

The Buyer's facts now have three owners:

|Fact|Owner|How it changes|
|---|---|---|
|`name`, `email`, `address`|The customer domain (`Person`)|Only through the customer domain's services, including its implicit CRUD such as `insertPerson`. The shop *borrows* them by role playing|
|`tier`|The shop domain (Buyer)|Shop services that update the Buyer|
|`wallet`|The quantum store|Only through quantum transfers (Chapter 20)|

Borrowed facts are read-only for the borrower. When the shop saves a Buyer, the insert, update or delete writes only the Buyer's own table. It does not cascade to the Person. In the same way, saving goods in the shop does not edit the product catalogue, and saving a cart does not quietly change the buyer. When shop registration must create the person as well, the scenario says so by calling the customer domain's `insertPerson` next to `insertBuyer`. Every change has one visible entry point.

![Figure 18.1 — One Buyer, three owners of its facts](../en/figures/part-04-consistency-and-execution/18-three-owners.svg)

*Figure 18.1 — One Buyer, three owners of its facts.*

## Contracts Keep the Facts of the Agreement

An order for "Kitten Food 1kg" must keep that name after the merchant renames the product "Kitten Formula Food 1kg". The product page shows the new name. The old order must still say what the buyer actually bought, at the price agreed on that day.

So a current name and an agreed name have different jobs. An order query must not refill the historical name from today's product. Role relationships alone do not give this behaviour; the APP declares it. Petstore's order lines keep their name and unit price as a snapshot:

```app
table SHOP_ORDER_LINES(OrderLine) {
    primarykey(OrderLine.lineNumber);
    auto OrderLine.lineNumber prefix "ORDER-LINE";
    foreignkey(OrderLine.goods) references Goods;
    snapshot(OrderLine.name, OrderLine.unitPrice);
}
```

`snapshot` stores the listed facts with the order line when it is written. Later queries return the stored values, not the product's current ones.

The same need appears in banking. A record of a failed deposit or reversal must keep the contract as it was at the moment of failure: the cause, the service, the phase and the recovery status that the system reported. If the record kept only a link and read current facts later, its meaning would change as balances and contracts changed.

APP `snapshot` can also cover associated participants and collections that are declared explicitly. Queries then do not refill those snapshot parts through role or association chains, and current quantum balances do not overwrite the historical balances inside them. Ordinary live associations still load their current facts as usual. See the [bank snapshot verification](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md).

## Identity and Query Baselines

APP finds a participant by a key, a business credential or a combination of facts. The compiler adds technical entity keys that the business never sees. Real order numbers and membership numbers stay business facts (Chapter 13).

When a built-in query loads a participant, the runtime also keeps a hidden *baseline*: the revision of the row as it was read. A later save of that participant compares against this baseline, not against a fresh revision read just before the write. Example: you read a profile at revision 7 and change the phone number. Meanwhile someone else saves the address, so the row is now at revision 8. Your save sees that 7 is no longer current and reports a conflict instead of overwriting the new address. A missing baseline or a changed identity is also a conflict that must be handled explicitly. Chapter 19 explains the locking rules that use these baselines.

## Master and Detail

An order is a *master* record. Each order line is a *detail* that records quantity and agreed unit price. A cart and its lines have the same structure.

The runtime keeps the identity of each detail, and query metadata fills in the details and their related participants. Saving the master does not insert, change or delete details by itself. Each detail change is an explicit operation. When a buyer places an order, the scenario deletes the old cart lines, inserts the agreed order lines and saves the order and the cart, each as a visible step. Nobody treats the whole order with its lines as one blob that may be overwritten freely.

## Opening an Account Creates Zero Facts

Opening a wallet and putting money into it are different events. Opening creates the wallet's quantum position with the value zero, so that later transfers have somewhere to go. Funding is a conserved transfer from another position (Chapter 20).

Petstore registers a customer with ordinary inserts inside one transaction: `insertPerson(buyer)`, `insertBuyer`, `insertCart` and a receipt. The scenario writes nothing about the wallet. What happens next depends on where the facts are stored:

- **One database.** The Buyer row and the zero wallet position are written in one local transaction. They commit or roll back together.
- **Split storage** (the quantum store is a separate resource). The runtime commits the Buyer row together with a durable technical *recovery task* in the local database. After that commit it creates the zero position in the remote quantum store. If the local transaction rolls back, both the row and the task disappear. If the remote store is unavailable, or its answer is lost, the task stays and is retried. A retry creates only the missing zero positions. It never overwrites a value that transfers have already changed, and it writes no quantum journal entry, because no value moved.

![Figure 18.2 — Opening an account: one database versus split storage](../en/figures/part-04-consistency-and-execution/18-opening-at-zero.svg)

*Figure 18.2 — Opening an account: one database versus split storage.*

In both cases the scenario only calls the role insert. It does not split the opening into steps and does not write compensation. Opening counts as complete only when the zero positions exist. The current mechanism covers the built-in JDBC ordinary and quantum repositories; see [split zero-record recovery](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/quantum-opening-recovery.md).

The rule of this chapter in one line: every fact needs an owner, a way to locate it and one maintenance entry. See the [transaction and storage specification](../references/transaction-storage-v1.md).


---

<a id="section-22"></a>

# Chapter 19 — Transaction Boundaries, Locking and Failure Handling

"These changes must hold together" is a business requirement. Which database, which lock and which protocol make them hold together is implementation. S++ splits the two. SPP marks the boundary with `transaction { }`. APP chooses the strategy. PHY supplies the real resources. The compiler generates a plan that connects them.

Petstore's order payment shows a boundary:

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

Everything before `transaction` reads, checks and calculates. Nothing is written yet. Inside the boundary there are three changes: the quantum update `payOrderFunds` moves money from the buyer's wallet to the merchant, `updateShopOrder` marks the order paid, and `insertReceipt` stores a receipt. The business rule is simple: all three happen, or none of them does. The rest of this chapter explains how the runtime keeps that promise and what happens when it cannot.

## Ordinary Updates Use Optimistic Locking

When a query loads a participant, the runtime keeps its baseline revision (Chapter 18). After the scenario has calculated and checked, a built-in update writes only if the row still has that revision. If another request changed the row in the meantime, the update reports a conflict instead of overwriting it. APP decides whether to retry or how to recover.

Example: two requests read the same customer profile. The first changes the address and saves. The second changes the phone number, but it still holds the old address. Its save must detect the changed revision. Otherwise it would write the whole old profile back and silently undo the new address. This is *optimistic* locking: no lock is held while the scenario reads and calculates, and competition is checked only at the moment of writing.

The finds that load participants are plain snapshot reads, inside or outside a transaction. They take no row locks. Locks are taken later, once per transaction. So two scenarios that find the same positions in opposite order cannot deadlock in the database before they reach the quantum step.

|Queried Facts|What Protects Them|
|---|---|
|Ordinary participant|The write locks the row and compares the revision token read at the find. A concurrent change can produce `PERSISTENCE_VERSION_CONFLICT`. See the step retry rules below.|
|Quantum facts|No ordinary read lock. The transaction locks every position it moves in one sorted order, by attribute and then position key, and checks bounds at settlement|
|Participant with ordinary and quantum facts|Ordinary facts are protected by the revision compare at the write; quantum facts by the sorted settlement lock|
|Query the APP declares `locked`|Keeps its row lock, because the application asked for it; declare it only on one scalar key|

SPP has no `select for update`. The runtime locks at the write and at settlement, not at the find. Locking an ordinary record does not lock the wallet's quantum facts. The [transaction reads reference](../references/spp-transaction-reads.md) describes the earlier read-locking design; this chapter reflects the current rule.

## Bounded Automatic Retry

An eligible serial step reads from a repository and ends in a top-level `REQUIRED` transaction. The transaction makes a versioned write or a quantum transfer. There is no independent commit inside the transaction. On `PERSISTENCE_VERSION_CONFLICT` or `QUANTUM_BOUND_REJECTED` from the transfer's own bound check, the runtime can read the facts again, recompute the plan and run that step again. In native code the runtime restores the step inputs before retrying. Earlier commits stay in place.

A native retry requires a confirmed `ROLLED_BACK` outcome and no suppressed failures. A business check that raises `QUANTUM_BOUND_REJECTED` by name does not trigger a retry. The APP setting `@optimisticRetry` allows three retries by default. Zero turns them off. If the bound still fails when the retries run out, the caller gets the last rejection. See Appendix H for the keys.

## LOCAL: One Resource, One Commit

Petstore's develop environment selects the LOCAL mode in its APP:

```app
transactions {
    mode: LOCAL;
    resource: shopRecordsResource;
    ordinaryUpdates: PARALLEL;
}
```

LOCAL means that all domains of the application run in one JVM and share one database resource: the same database, schema and connection. The quantum positions and the ordinary tables live in that one resource. So in `payShopOrder` the wallet transfer, the order update and the receipt insert enter one local database transaction. If the receipt insert fails, the database rolls back the transfer and the order update too. Nobody has to write recovery code, because nothing was committed.

A LOCAL transaction that moves no quantum commits as a plain JDBC transaction on the shared resource. A quantum transfer in LOCAL also needs that shared resource.

Two cautions. The same database *name* does not prove a shared connection. And separate processes do not get LOCAL just because they reach one database. Compilation and startup check the actual resource identities and refuse a LOCAL plan they cannot honour.

## Quantum First Inside a Boundary

Inside a boundary the compiler schedules the quantum updates before the ordinary updates. In `payShopOrder`, `payOrderFunds` runs first. `updateShopOrder` and `insertReceipt` run after it, and with `ordinaryUpdates: PARALLEL` they may run at the same time.

This order is safe because of an S++ rule: built-in ordinary updates contain no query, calculation or check. They only write facts that the scenario has already prepared. Writing the order row cannot change how much money moves, and the transfer does not read the order row. The order is also useful: the step most likely to fail, a wallet bound, runs first. If the wallet is short, nothing else is attempted.

Quantum deltas may also be merged or reordered with each other, but only within the rules of one command and its settlement (Chapter 20). "Quantum first" describes the order of phases. In LOCAL, all phases still commit together at the end.

## Prepare Quantum Inputs Before the Boundary

Inside a boundary nothing is calculated before a quantum update. The compiler reports `CALC_BEFORE_QUANTUM` for a calculation that runs before a quantum update on the same path inside the transaction. It is a migration warning by default; `-Dspp.rule.CALC_BEFORE_QUANTUM=error` makes it a compile error, and new code should treat it as one. Reading reference or configuration data, such as a fee rate or an asset identifier, needs no lock and no calculation, so a query may stay inside the boundary ahead of the update. The reads and calculations that produce a transfer's amount run before `transaction {`, as in `payShopOrder` above, where `preparePayment` runs outside. A refund follows the same pattern:

```spp
Scenario refundShopOrder(Buyer, Merchant, ShopOrder, RefundAgreement) {
    findShopOrder;
    identify(shopOrder);
    findBuyer;
    identify(buyer);
    findMerchant;
    identify(merchant);
    calculateRefund;
    transaction {
        refundOrderFunds bounds {
            merchant.cash: [0, null];
        };
        updateShopOrder;
    }
}
```

The quantum positions are the most contended data in the system. Every step inside the boundary before the transfer would keep them waiting longer. So the boundary starts with the transfer, and the ordinary writes that must commit with it follow it.

Every bound is checked at settlement against the authoritative value. Stores that support balance-dependent amounts compute them during execution (Chapter 20). Suppose the merchant spends some of the cash after `calculateRefund`. If the refund would now take the cash below zero, the transfer is refused. After a clean rollback, an eligible step can read the facts and calculate the refund again within the retry limit. This retry takes place inside the original call.

A calculation followed by a quantum update on the same path within a transaction raises `CALC_BEFORE_QUANTUM`. The compiler treats this as a warning by default and as an error with `-Dspp.rule.CALC_BEFORE_QUANTUM=error`. Move input preparation before the boundary. A calculation that uses settled facts belongs after the final quantum update.

## Split Storage: Phases and Reverse Transfers

When quantum positions are held in QService and ordinary tables are held in an application database, the two resources commit separately. The plan runs in *phases*:

1. The quantum group settles and commits in QService. The money has moved.
2. The ordinary updates commit in their own database.

Suppose step 2 fails: the order database rejects `insertReceipt`. The transfer of step 1 is already committed, and a later ordinary rollback cannot undo it. For a compensable transfer the runtime attempts a reversal. It submits the opposite transfer, `merchant.cash -> buyer.wallet` with the same amount, under the original request’s identity. Check the outcome before reporting that the money is back. The scenario contains no code for this. There is no undo log of old balances; the reversal is just another conserved transfer (Chapter 21 explains why this keeps later activity intact).

![Figure 19.1 — One boundary, two deployments: LOCAL commit versus phases with a reverse transfer](../en/figures/part-04-consistency-and-execution/19-local-versus-phases.svg)

*Figure 19.1 — One boundary, two deployments: LOCAL commit versus phases with a reverse transfer.*

If several ordinary phases commit one after another, each in its own local transaction, the plan is a *saga*: a sequence of local transactions in which every committed step has a compensating step that undoes it. On failure the compensations run in reverse order. Chapter 21 shows how APP declares them.

A plan must state which recovery each phase has. A combination that has no recovery should be rejected at build or startup, not patched with invented compensation. Joint success across phases is weaker than an atomic commit in one resource, and the result reports which phases committed.

### Mixed transactions in S++ Community

In a single process, the generated plan settles quantum transfers first. A calculation such as `confirmPetReservation` can then prepare the next ordinary write. LOCAL and XA stages on the same JDBC data source share one local transaction that commits last. AT writes on that resource join it. Community rejects a LOCAL or XA group that would need a second data source. A single-resource AT or XA block uses a local JDBC transaction. If the AT or XA block requires writes through a second data source, the SDK reports `SPP_XA_MULTI_DATASOURCE`. This can surface during deployment validation when resources are known, or at the call that attempts the conflicting write. Use one data source for the block or configure an S++ Enterprise transaction coordinator such as Seata or DTM.

For each independently committed AT or SAGA stage, generated writes capture the stored row under lock before its first change and read it again just before commit. These images live only in the request. On a definite failure, the plan rolls back open work, restores committed stages and rows in reverse order, and attempts to reverse compensable quantum transfers. It leaves irreversible writes to business failure handling.

If another writer has changed a row since commit, recovery preserves that change and reports `AT_COMPENSATION_CONFLICT` or `SAGA_COMPENSATION_CONFLICT` with outcome `UNKNOWN`. An uncertain commit also requires reconciliation. Request-local images cannot recover a process crash. Chapter 21 describes the separate Enterprise compensation rules.

PHY selects the quantum execution mode. S++ Community runs in one process and keeps business data and quantum positions in the application database through the standard quantum store. Distributed deployments use QService in memory mode or Disk edition, or TCC when each domain must keep its own database. Chapter 20 describes these execution modes.

## Nested Boundaries

`REQUIRED` joins the boundary that is already open. Ending the inner block does not commit anything by itself. In `payShopOrder`, the inner `transaction REQUIRED { payOrderFunds ... }` marks a logical scope for the payment. The payment does not commit before the order update; it commits with the outer boundary.

`REQUIRES_NEW` opens an independent transaction that commits on its own. It does not join the outer recovery chain. Example: an account opening that must stay valid even if the rest of the request fails. If the outer transaction later fails, the opened account remains, and the business must decide what to do with it. Appendix E lists which propagation modes each example backend supports.

A `NESTED` quantum block has its own conservation boundary. It settles inside its savepoint and must conserve value within the block. A failed block reverses its own transfers. After a successful block, the outer transaction takes responsibility for reversing those transfers if the outer transaction later fails.

Two sibling boundaries in one scenario are independent too. The reservation example later in this chapter saves the acceptance in a first transaction, then reserves stock in a second one.

## Business Rejection and Technical Failure

SPP has no `try`, `catch` or `throw`. A business condition is an explicit check. A failing check leaves its enclosing block; at transaction level it rolls back the transaction. `breakTransaction` rolls back from any depth (Chapter 15). Technical failures, such as a lost connection or a timeout, follow a policy that APP defines and the runtime and PHY carry out.

Keep the two apart. A database error does not prove that an order is absent. A payment timeout does not prove that settlement failed: the money may have moved and only the answer was lost. APP must confirm an uncertain outcome before any retry or business decision. Generated Java and the runtime may use exceptions internally; SPP never sees them. See [participant execution](../references/spp-participant-execution.md).

## Business Failure: What Should Happen Next?

When a business condition turns out to be false after some results already exist, the business must decide what happens to those results. Different businesses choose differently.

Insufficient stock may lead to waiting for a restock, or to cancellation and refund. The framework can confirm what was reserved and what was paid, but it cannot choose for the parties. `transaction { ... } fail { ... }` states the business response. Technical rollback and recovery run first; then the `fail` block receives the facts of the failure. Any saves in `fail` use a new, explicit transaction.

|Failure|Decision Required from Business Developers|
|---|---|
|Admission rejects before changes|Reject with reason; do not refund a debit that never happened|
|Inventory held but later business validation rejects|Whether to cancel, releasing the actual reservation if canceled|
|Payment settled but fulfillment impossible|Keep payment for later handling, or cancel, refund and release holds|
|Application independently accepted but approval rejected|Keep for retry or mark rejected/canceled, and decide fee treatment|
|Goods delivered but later business cannot finish|Return, refund or another remedy; state changes do not return physical goods|

The runtime rolls back open work and can reverse a committed transfer in a split transaction. There is an exception in native code. Suppose a bound hosted push commits and the same block also runs another update. If the block fails, the push stays in effect. The trace records `HOSTED_PUSH_NOT_REVERSED`. The outcome is `UNKNOWN` and the recovery status is `RECOVERY_REQUIRED`. Check what the push changed before reporting a reversal.

The business still decides on cancellation, release or continued fulfilment. A later partial refund or fee is a new activity. It does not erase the original payment history.

The layers stay separate here too. Whether a refund is allowed, and for how much, is SPP. What to do when executing the refund times out is APP: confirm, retry, recover. A timeout is not a business rejection.

## Example: Keep an Accepted Reservation and Record the Rejection

Petstore saves the acceptance of a reservation before it reserves stock. With ten pets available and eleven requested, the acceptance exists but the reservation cannot settle. The scenario keeps the reservation number and records a rejection for insufficient stock. From the [actual scenario](../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp), without the first checks:

```spp
transaction { insertPetReservationAgreement; }
prepareReservationInventory; findStockLine; identify(stockLines);
transaction {
    reserveRequestedInventory bounds {
        stockLines.available: [0, null]; stockLines.reserved: [0, null]; };
    confirmPetReservation; updatePetReservationAgreement;
} fail {
    if (ResultInfo.failure.recoveryStatus == "ROLLED_BACK" || ResultInfo.failure.recoveryStatus == "REVERSED") {
        findStockLine; identify(stockLines);
        rejectPetReservation;
        transaction { updatePetReservationAgreement; }
    }
}
```

What happens, step by step:

1. The first transaction saves the acceptance and commits. A later failure does not delete it.
2. The second transaction tries to move 11 from `available` to `reserved`. The bound `available: [0, null]` fails, because 10 − 11 is below zero.
3. The runtime rolls back the uncommitted effects of that transaction. If a compensable quantum phase had already committed in split storage, recovery would require a confirmed reversal.
4. Before calling `fail`, the native runtime sets `ResultInfo.failure.recoveryStatus`. On confirmed rollback or reversal it restores the scenario participants in place to their transaction-entry values, except for `ResultInfo` itself. The handler can also run with `RECOVERY_REQUIRED`, when it cannot assume the participants were restored. This handler acts only on `ROLLED_BACK` or `REVERSED`.
5. Once recovery is confirmed, it reads the stock again, calls `rejectPetReservation` and saves the agreement in a fresh transaction, outside the failed one.

![Figure 19.2 — An accepted reservation survives a failed stock reservation](../en/figures/part-04-consistency-and-execution/19-reservation-fail.svg)

*Figure 19.2 — An accepted reservation survives a failed stock reservation.*

The [rejection calculation](../../demos/petstore/src/main/spp/petshop/reservation/petshop-35-reservation.spp) marks the reservation REJECTED. It uses the recovered stock and the requested quantity to tell INSUFFICIENT_STOCK apart from RESERVATION_NOT_COMPLETED. Ten available against eleven gives the same reservation number, the insufficient-stock reason and unchanged stock: 10 available, 0 reserved. If stock was sufficient but a later ordinary save failed, the reason is reservation not completed.

The `fail` block does not add the stock back by hand. Rollback or automatic reversal does that. `fail` only expresses the business choice: keep the acceptance and record a final rejection.

If the outcome is unknown, the status is `RECOVERY_REQUIRED`, and this example does not record a rejection. A `fail` block may record facts that are pending verification, but the technical failure still goes to APP. Running `fail` does not mean the failure is recovered. After successful handling the status stays FAILED with handled set to true; the original transaction does not turn into a success. Today `fail` is supported on an outer transaction in a serial scenario; with several input contracts, write `fail(targetContract)`. See [failure and system results](../references/spp-transaction-failure-handling.md).

## Technical Recovery and Actual Results

APP defines how the original request is confirmed, which retries are allowed, which recovery tasks are stored durably and when a case is escalated to people. A timeout alone never triggers a cancellation or a refund. Compensation follows the same rule: confirm the real effect and prevent duplicates before reporting it complete.

A failed request can mean three different things: nothing committed, some phases committed, or the outcome is unknown. Example: the front end sends `payShopOrder` and the HTTP call times out. The settlement and recovery records, looked up by the request's identity, tell which of the three happened. The HTTP error alone does not prove that everything rolled back.

Explicit boundaries and checked deployment capabilities turn "these changes hold together" into a promise the system can keep. Appendices D and F state the detailed support.


---

<a id="section-23"></a>

# Chapter 20 — Quantum Transfers, Bounds and Settlement Execution

Balances and stock change under heavy competition. "There was enough when I looked" is not enough: the check must hold at the moment the value actually moves. Quantum properties and quantum services make this explicit. This chapter covers how a transfer is written, how its limits (bounds) are checked, what one command means, and how the execution mode determines where transfers settle.

## Quantum Properties and Transfers

A *quantum property* is a stored amount that can change only by moving value from one position to another, such as a wallet balance or a stock count. Petstore declares the buyer's `wallet` as quantum (Chapter 18) and defines wallet funding:

```spp
quantum update transferWalletFunds(
    Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

The arrow moves one amount from the first position to the second. Whatever leaves one position arrives at the other, so the total is *conserved*. The compiler checks that both ends of a transfer belong to the service's conserved group. It does not compare currency or physical units, so keeping different dimensions apart is a modelling responsibility.

- The amount is evaluated once. A negative or null amount is rejected, and zero has no effect.
- The compiler rejects `=`, `+=` or any other direct change of a quantum field. A transfer is the only way to change one.
- Two roles of one entity can move the same attribute between different rows. Writing the same endpoint on both sides is an error. Two different endpoints that resolve to the same stored position at run time are rejected as well, with `QUANTUM_SELF_TRANSFER`, even for a zero amount.
- Several transfers in one service are several movements, each with its own amount. There is no multi-leg syntax: a payment with a fee is two lines.

The service states the relationship: *from where, to where, how much*. It says nothing about limits. Limits are given per call, as bounds (below), so one transfer service can serve wallets with different limits.

## One Update Is One Command

A `quantum update` is executed as one command. Every read inside it sees the positions as they were when the command started, whatever the order of the statements, so an earlier transfer of the same update does not change what a later statement reads. (A body that still holds statements other than transfers is reported as `QUANTUM_UPDATE_STATEMENT`, a migration warning by default, and keeps the earlier running reads until it is migrated; compute those facts in a calculate before or after the update.) The legs net as one group:

```spp
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.cash -> origin.hold : transfer.held;
}
```

With `transfer.amount` equal to 10 and `transfer.held` equal to 30, `dest.cash` gains 10 and loses 30 in the same command, and its bound is checked once, on the net change of -20. An amount or condition never reads a position, whether or not the update transfers it (see Amounts That Depend on a Balance below). To use the result of a transfer, read it after the update, in the scenario or in a later update. A top-level `check(...)` is the exception: it is evaluated after the update's transfers are staged and before they are booked, so it sees the staged result.

A transfer that sits in a branch the command does not take (`if (transfer.more > 0) { origin.cash -> extra.cash : transfer.more; }` with `more` equal to 0) is skipped as a whole, so only the players of the transfers that execute need an identity. In the example the third participant may be left unidentified when `more` is 0, and the same holds on the native runtime, the Spring target and the TypeScript target. Likewise, on the native runtime and the Spring target, when a position's key has several parts and the parts are not all known yet, the key names no row until the transfer that uses it executes; a skipped transfer therefore never looks the row up. A role player whose key has several parts works on every target, TypeScript included.

## Exchanging One Asset for Another

An exchange of two assets, such as a foreign-exchange deal or an exchange order, is two transfers, each within one asset. Conservation is checked per asset. The customer buys 100 EUR at 1.10: 110 USD go to the bank's USD position and 100 EUR come from the bank's EUR position. The amounts are computed before the transaction, because a calculate may not run before a quantum update inside it.

```spp
quantum update exchange(CustomerUsd, BankUsd, BankEur, CustomerEur, Deal) {
    customerUsd.balance -> bankUsd.balance : deal.usd;
    bankEur.balance -> customerEur.balance : deal.eur;
}
```

Both transfers are one command, so both happen or neither does. No transfer leaves one asset and arrives in another, and the rate does not appear in the quantum update. The debited positions take their limits in the scenario's `bounds` block, as for any transfer.

## Three Exchange Patterns

Before writing quantum fields, decide which exchange pattern a scenario follows. The pattern fixes the shape of the transfers.

**Free transfer.** One position gives to another, and nothing comes back in the same transaction: a top-up, a payment, a repayment. The points to settle are the bound (a lower bound of 0 forbids overdraft), the counterparty position, and the reversal, which is the opposite transfer.

```spp
quantum update payOrderFunds(Buyer, Merchant, Payment) {
    buyer.wallet -> merchant.cash : payment.amount;
}
```

**Matching (exchange).** Every purchase, sale or swap is two transfers in two different quantities, settled in one transaction: each side gives one asset and receives the other. The legs succeed or fail together. The price and both quantities are computed before the transaction, and a fee belongs in the same transaction, as a further transfer.

```spp
quantum update settleFill(Buyer, Seller, Fill) {
    buyer.cash -> seller.cash : fill.cashAmount;
    seller.units -> buyer.units : fill.unitAmount;
}
```

**In between: pre-hold.** One side first moves a quantity into a reserved (held) position and receives a right, then the hold is settled or returned according to what actually happened. It looks like matching, but the counterparty is a right or a service, not the same kind of exchange with another account. A card authorization hold is the typical case: authorization moves `available` to `held`; the final posting moves `held` to the merchant's settlement position for the actual amount and returns the remainder; expiry returns the whole hold.

```spp
quantum update authorize(Card, Authorization) {
    card.available -> card.held : authorization.amount;
}
quantum update capture(Card, Merchant, Posting) {
    card.held -> merchant.settled : posting.actualAmount;
    card.held -> card.available : posting.releasedAmount;
}
```

Keep the hold in its own quantum field. Settlement and release are ordinary transfers, so a timeout is also a transfer. The remainder `releasedAmount` is computed before the transaction, never inside it. A scenario that fits none of the three should state which one it is closest to and how it differs. Whatever the pattern, every position has an explicit counterparty, so each conserved quantity sums to zero.

## Transfers Stay in Quantum Services

The arrow appears only in a `quantum update`. A calculate computes amounts and a check decides admission; neither moves value. The compiler rejects a transfer inside a calculate with `QUANTUM_TRANSFER_IN_CALCULATE`, and a scenario cannot contain one at all. Scenarios only orchestrate: they call the quantum update inside `transaction { }`.

A quantum update may use locals, `if`, bounded `for`-each loops, `break` and `continue`. `while` is not allowed, so every service ends. Control flow may depend on values the update does not itself transfer. An amount or a condition that reads a balance the same update transfers is a compile error (see the next section). A service may create array elements with `new`, add them to a participant array and transfer into them in the same command. Non-quantum outputs, such as a match report, are ordinary participants. The S++ Exchange (rebuilt from the open-source OPEX exchange) order book in Chapter 38 uses these forms: one reconcile round is one quantum update with many transfers.

## Amounts That Depend on a Balance

Sometimes the amount depends on a balance: sweep half of a wallet into savings, or move whatever lies above a reserve. Inside a quantum update, an amount is a parameter or a result computed before the transaction. It does not read a balance that the same update transfers. The transfers of one update are unordered and every read sees the positions as they were when the update started, so such a read has two plausible meanings:

```spp
a -> b : a / 2;
a -> c : a / 2;
```

Read as a snapshot, `c` receives half of the original `a`. Read one transfer after the other, `c` receives a quarter. S++ does not choose. The compiler rejects the code with `QUANTUM_AMOUNT_READS_POSITION`. The check follows block-local variables too: a local assigned from a position cannot be used as an amount or in an `if` or loop condition. Reading any position in an amount or condition is an error, including a position the update does not transfer (`-Dspp.rule.QUANTUM_AMOUNT_READS_POSITION=warning` downgrades it for migration). Amounts and conditions use parameters and values computed before the transaction.

State the amounts instead. A calculate computes them before `transaction { }` and the scenario passes them in:

```spp
quantum update sweepHalf(Wallet, Savings, Sweep) {
    wallet.cash -> savings.cash : sweep.amount;
}
```

Here `sweep.amount` is a calculate result such as `(wallet.cash / 2).roundDown(2)`. The bound on `wallet.cash` is still checked at commit against the value the position then holds, so a stale amount that would overdraw the wallet is rejected and nothing moves. The compiler property `spp.rule.QUANTUM_AMOUNT_READS_POSITION=warning` turns the error into a warning while existing code is migrated.

An amount may use exact decimal arithmetic, the rounding methods, `min`, `max`, the numeric properties, comparisons and a conditional `c ? x : y`. Its operands are request values, prepared results and plain facts (not quantum positions), computed before the transaction. Anything else, such as text, an enum or a call of a calculate service, is the compile error `SPP_QUANTUM_AMOUNT_UNSUPPORTED`. At run time a negative amount is rejected with `QUANTUM_TRANSFER_INVALID_AMOUNT`. An amount with more decimals than the position stores is rejected with `QUANTUM_AMOUNT_SCALE`, so write the rounding explicitly, as above. A rejection fails the whole command.

### Prefab functions for longer rules

A rule that is too long for one amount, such as a fee with a minimum, is declared once as a *prefab function*, a pure function in SPP:

```spp
prefab decimal(18,2) feeWithMinimum(decimal amount, decimal rate, decimal minimum) {
    return max((amount * rate).roundHalfUp(2), minimum);
}

quantum update payWithFee(Origin, Dest, Bank, Payment) {
    origin.cash -> dest.cash : payment.amount;
    origin.cash -> bank.cash : feeWithMinimum(payment.amount, payment.rate, payment.minimum);
}
```

A payment of 1,000.00 at a rate of 0.002 with a minimum of 5.00 computes a fee of 2.00 and is charged the minimum, 5.00. A payment of 10,000.00 is charged 20.00.

The compiler holds a prefab to strict rules. The body is one `return`. It reads only its parameters: no field, constant or other function. Parameters and result are numeric. A prefab can be called only in a transfer amount or to initialize a numeric local. Reference data, such as the limits of a tier table, is passed in as arguments.

The generator compiles each prefab into a typed static method of the generated `<Domain>Prefabs` class, and a call in an amount runs as ordinary generated code. Nothing is deployed to a store and there is no prefab version to publish. A prefab is business logic, so it is declared in SPP; APP and PHY need no declaration for it.

## Bounds: Limits Stated at the Call

A *bound* is the allowed range of a position after the command, written `[lower, upper]`. `null` means "no limit on this side". The scenario writes the bounds where it calls the quantum update. Petstore's wallet funding:

```spp
transaction {
    transferWalletFunds bounds {
        settlementAccount.balance: [null, null];
        buyer.wallet: [0, null];
    };
}
```

The settlement account is the outside world here and may go negative without limit. The wallet must not end below zero.

Every position that a call can *debit* needs an entry in its `bounds` block, including the elements of a loop. An unlimited debit is written `[null, null]` on purpose; a missing entry is the compile error `SPP_QUANTUM_BOUND_REQUIRED`. Credit-only positions need no entry, but may have one, for example an upper limit.

The same holds for a debit source that is not a plain parameter attribute: an element chosen with `.one` (`slots[code == k].one`) and a longer graph path such as `desk.slot.pieces` or `asks.receive.balance` are debited positions too. The bound names the path from the parameter (`bounds { asks.receive.balance: [0, null]; }`) and applies to the position that path reaches. A bound on a path is enforced at run time like any other: an overdraft through it is rejected with `QUANTUM_BOUND_REJECTED` and nothing moves.

One physical position can be reached by more than one path in a call, for example as two roles of the same entity or as an element of two arrays. Each path may carry its own bounds. The runtime then intersects all the declared limits for that position: the highest lower bound and the lowest upper bound apply. If the net result falls outside the intersection, the command is rejected with `QUANTUM_BOUND_REJECTED`, whichever path declared the limit that failed and whatever the order of the declarations.

Bounds are not declared on the quantum field, because the right limit depends on the business case. A normal wallet may range from 0 to 10,000 US dollars; an account with an overdraft may go down to −500. The scenario reads the limit from wherever the business keeps it, a wallet's own limit fact or the contract of this transaction, and passes it. The claims demo takes its limits from the claim itself:

```spp
transaction {
    reserveFunds bounds {
        claimFunds.available: [0, claimCase.limitMinor];
        claimFunds.reserved: [0, claimCase.reserveMinor];
    };
}
```

A payment needs the source's lower limit; funding needs the destination's upper limit; a transfer between two customers may need both. Adding 300 to a wallet at 9,800 with a maximum of 10,000 violates the range and is rejected.

A limit is a settlement rule. A balance shown on a page is only for display or a first judgement. A bound that is `null` disables the check in that direction; it does not mean "unknown amount" and does not replace an eligibility check, which stays an explicit check.

## Bounds Are Checked at Settlement

Two requests both see a balance of 100, and each pays 80. Both early checks can pass, but at most one payment can settle without going below zero. So the bound is checked when the value actually moves, against the authoritative current value, inside the locked step. The second payment is rejected at that point, however fresh its earlier reading was.

![Figure 20.1 — Both early checks pass; the bound decides at settlement](../en/figures/part-04-consistency-and-execution/20-bound-at-settlement.svg)

*Figure 20.1 — Both early checks pass; the bound decides at settlement.*

The check uses the *net* change of the whole command. For each bounded position q, let x(q) be its authoritative value and Δ(q) the sum of incoming amounts minus outgoing amounts in the command. The command is admitted only if L(q) ≤ x(q) + Δ(q) ≤ U(q), leaving out a side that has no limit.

Example: a position at 100 with lower bound 0 sends 150 and receives 80 in one command. Its net change is −70 and its final value is 30, so the command is admitted. The intermediate value −50, which you would see if the legs ran one by one, is not a reason to reject. If any bound fails, the whole command is rejected and no leg is applied.

Separate commands do not share this netting. Two requests are two commands, each admitted on its own against the value it finds. Conservation and all other constraints always apply.

The transaction locks the positions it moves in one consistent order, by attribute and then by position key, so two commands can never wait for each other in a cycle.

## Transfers over a Collection

A delivery slip with several lines moves each line's units between two holders. The quantum update loops over participant collections. Each iteration is one conserved transfer, and the whole slip is all or nothing:

```spp
quantum update moveSlip(Slip, Giving[], Receiving[]) {
    for (SlipLine line : slip.lines) {
        for (Giving source : givings) {
            for (Receiving target : receivings) {
                if (source.kind == line.kind && target.kind == line.kind) {
                    source.pieces -> target.pieces : line.units;
                }
            }
        }
    }
}
```

The two collections can be two roles of one player, or one collection of the player. Each element is a separate position of the player's conserved attribute. A transfer endpoint must be a participant parameter or an element of a loop over a participant collection parameter; anything else fails with `SPP_QUANTUM_LOOP_ENDPOINT`. A position is one object: list it once in its collection, however many lines move it. A key that occurs twice is rejected with `QUANTUM_COLLECTION_IDENTITY_REQUIRED_OR_DUPLICATED`.

The nested loops have a weakness: a line with no matching holder silently moves nothing, and a line that matches two holders moves twice. Naming the two positions with a filter and `.one` is safer:

```spp
quantum update moveSlip(Slip, Giving[], Receiving[]) {
    for (SlipLine line : slip.lines) {
        Giving source = givings[owner == slip.giver && kind == line.kind].one;
        Receiving target = receivings[owner == slip.taker && kind == line.kind].one;
        source.pieces -> target.pieces : line.units;
    }
}
```

`.one` yields exactly one element of the collection parameter, and the local is that element, so it can be a transfer endpoint. A line with no match is `QUANTUM_MATCH_MISSING`; a line with two matches is `QUANTUM_MATCH_AMBIGUOUS`. Either rolls back the whole slip. The filter must cover the whole identity of a position, otherwise the compiler reports `PICK_KEY_INCOMPLETE`; fields that the find which loaded the collection already fixed may be left out. `.first` and `.last` say which of several matches to take. The same expression reads one element in a calculate or check. An empty slip applies no transfer and is rejected.

## Conserve the Real Relationships

A payment decreases the source and increases the destination by the same amount. A reservation moves stock from `available` to `reserved`; shipping moves it from `reserved` to `sold`. Each product is conserved separately: an increase of another product cannot hide a loss of this one.

Money and goods are different dimensions, not one equation. A purchase can still move both in one scenario, as separate conservation groups under one transaction or one recovery plan.

## Settlement Results

After settlement the framework fills the participants with the values of this transaction. They describe this transaction's facts, not a snapshot of the whole system at one instant; later transactions keep changing the values.

Ordinary prepared inputs stay as agreed. Quantum facts belong to quantum execution. Business code must never bypass it to save a changed balance as an ordinary value.

## Automatic Reversal

If a committed transfer has to be undone, for example because a later phase failed (Chapter 19), the runtime applies the opposite deltas to the same positions. It does not restore old balances, so changes made by later transactions are kept. The system owns the identity, the duplicate protection and the technical recovery of the reversal. Chapter 21 explains this with numbers and separates it from a business reversal.

## Where Transfers Are Executed

The PHY profile selects where the same quantum services settle. For distributed deployments, use QService in memory mode or Disk edition. Use TCC when each domain must keep its own database.

|Mode|Who applies the transfers|Idempotency and reversal|
|---|---|---|
|Single process (S++ Community)|Business data and quantum positions share the application database through the standard quantum store|Framework idempotency store|
|QService (memory mode or Disk edition)|A separate conservation executor receives each transaction's transfers as one command|Inside the service: request identity, audit evidence and reversal by negated deltas|
|TCC (S++ Enterprise)|Each domain keeps its own database and runs try, confirm and cancel on its own tables. APP names the reserved columns, the compiler generates the three phases and the open-source DTM server coordinates|DTM sub-transaction barrier in each domain database; reversal as the saga's compensating branch|

![Figure 20.2 — Single-process settlement and two distributed execution modes](../en/figures/part-04-consistency-and-execution/20-execution-modes.svg)

*Figure 20.2 — Single-process settlement and two distributed execution modes.*

*Idempotency* protects an operation from repeated execution under the rules of its protocol. A saved reply is one possible response to a duplicate (Chapter 26). *TCC* (try, confirm, cancel) is a distributed-transaction pattern: each participant first reserves the change (try), then makes it final (confirm) or releases it (cancel).

In S++ Community the standard JDBC quantum store keeps a journal of settlements. A retry with the same request key and the same request returns the saved receipt, even when the amount was evaluated inside the lock and the balances have since changed. The store recognizes "the same request" by a versioned SHA-256 fingerprint of the request, taken before any balance is read. If the key is reused with a changed amount expression, operand or bound, the retry is rejected with `IDEMPOTENCY_PAYLOAD_MISMATCH` and nothing is applied. Journal rows written before the fingerprint existed are compared by their deltas. The journal also records the limits each settlement was applied with, and an automatic reversal is checked against them. A journal row written before the limits were recorded cannot be reversed automatically: the reversal returns `BUSINESS_FAILED` with `ORIGINAL_BOUNDS_MISSING` and is left to recovery. A PostgreSQL journal created by an older release needs one `ALTER TABLE` migration (two nullable columns, no backfill) before the new store starts; the steps are in `docs/quantum-journal-postgresql-upgrade.md` of the Basic repository.

Check APP bindings and PHY profiles for the chosen mode. TCC needs reserved columns declared in APP. Verify the supported tests for each configuration. A distributed transaction coordinator, open source where possible, is likewise a PHY choice. S++ Community, the open-source edition, runs an application in one process with the standard central quantum store in the application database. Multi-process deployment and the distributed transaction engines are S++ Enterprise modules. Several application processes can use QService, each with a dedicated space coordinator or through a shared gateway.

With S++ Enterprise, several domains can share one QService. The application binds every domain's quantum store to the same endpoint and namespace. A consumer domain whose quantum roles are all played by other domains declares no store of its own. A single quantum group can reach the service as one command when all its stores share that endpoint and namespace. Stores bound to a different service are still reported as a distributed transfer, which is not yet supported. Each domain contributes its own quantum definitions to the shared store; an attribute declared by several domains must be declared identically, or deployment fails with `QUANTUM_DEFINITION_CONFLICT`, naming both domains. A play that moves no quantum needs no transaction coordinator in any transaction mode, because the consumer only reads the provider's record. The service enforces call bounds itself, inside the command, so no leg is applied when a bound is violated. The committed value of a position can also be read from the service without a transaction. The client reads the quantum facts of repository objects through that committed read, so a scenario sees its own settled commands. A position is opened, idempotently, once its owner object has committed.

## QService Spaces and Replication

Hosted QService groups can keep positions in several copies called *spaces*. A *space coordinator* sends commands to the group and collects the results. Separate processes and machines can provide independent failure domains.

In hosted memory mode, replicas hold positions in memory. The ordinal Ledger disk profile supports one space. Its in-process memory spaces share a failure domain. The public exchange demo runs one space in memory mode and resets on restart (Chapter 38).

### Fault tolerance needs two failure domains

A *failure domain* is everything that fails together: a process, a machine, a power supply. What QService guarantees after a crash depends on how the spaces are spread over failure domains, not on how many spaces there are.

|Deployment|After a crash|
|---|---|
|Hosted memory spaces in separate failure domains|Surviving spaces can retain a copy. Continued service depends on the live members and the group’s decision rules.|
|In-process memory spaces|A process failure stops all the spaces together. Restart creates fresh memory spaces.|

For example, one `kill -9` stops all three ordinal Ledger memory spaces in a gateway process. A hosted group can instead place spaces on separate machines.

### Replacing Hosted Memory Spaces

The *ledger core* applies conserved changes to balances and other positions. Each space in a hosted group holds a complete copy of that group’s positions. Additional copies provide redundancy.

For a managed hosted memory group, add a replacement space with a signed membership change. Wait until it has joined block by block and is serving before removing the old space with a second signed change. Chapter 27 shows the admin commands.

### Three deployment tiers

Many applications do not need QService at all. The tier depends on how much traffic must settle and what must survive a failure. The business model is the same in all three:

|Tier|What runs|What survives|
|---|---|---|
|S++ Community with PostgreSQL|One application process; quantum transfers settle in the application database in the application's own transaction|What the database survives: its own commit, replication and backup|
|Hosted QService memory mode (S++ Enterprise)|Separate machines, one space each, spread over availability zones where possible|A surviving replica can retain the state in memory|
|Hosted QService memory-mapped primary/follower ×2 (S++ Enterprise)|Two machines, each writing a memory-mapped log|Both members confirm durable writes before success, provided storage honours flushes|

These hosted configurations differ from the ordinal Ledger profiles. The disk profile uses a single space and replays a durable log at restart. The memory profile keeps its spaces in one process.

**The hosted memory-mapped primary/follower mode.** The primary sends decided transfer groups to the follower. Each writes a memory-mapped log. The primary batches rounds until the window closes (1 millisecond by default) or the batch fills. The hosted memory-mapped primary and follower both confirm durable writes before the service reports success. Storage must honour flushes. A missing receipt can leave the outcome unknown.

- If the follower is unavailable, check the business result before retrying the command with the original key after catch-up. An unacknowledged transaction may still be present.
- On restart each machine checks the chain of digests over its own log, then the two compare and copy only the missing records. A damaged flushed region or two different histories stop the recovery instead of guessing.
- A batch can cover several transactions in one flush on each machine.
- This tier suits small and mid-size companies: two ordinary machines and durable replies.

**Running on Kubernetes (guidance).** This is deployment guidance, not a packaged chart in this release. Run the spaces as a StatefulSet with pod anti-affinity, so no two spaces share a node and, where possible, a zone. Allow only one disruption at a time. Mark a space ready only after it has caught up: a space that is still joining takes no traffic and does not count as a confirmation. Kubernetes only restarts processes; it does not choose the primary. QService decides that from its own membership table and generation, so a process that Kubernetes believes dead but that is still running is fenced by QService, not trusted.

### What a space does, and what it does not do

A space does three things with each command: it checks the bounds, applies the transfers and returns its result. Everything else is left out on purpose:

- **No sequencer.** Commands are not put into one global order before they reach the spaces. Each space applies them as they arrive and changes each position with an atomic compare-and-set. Two spaces can therefore apply two commands on the same account in different orders. Additions commute, so both spaces end with the same balance. Only a bound decision can come out differently, and that is corrected afterwards (below).
- **Hosted memory mode.** Each space keeps positions in memory. The hosted mapped pair writes to disk on both members. The single-space ordinal Ledger disk profile uses its own durable log.
- **No vote.** Spaces do not talk to each other. The space coordinator compares their results.
- **No reservation.** A space has no reserve, freeze or escrow state. Reserving a change and confirming it later is the TCC pattern, which belongs to a transaction coordinator such as Seata or DTM.

Three kinds of record are kept, each in one place:

|Who|What it records|What for|
|---|---|---|
|Space|Nothing durable; in memory, a short window of recent results|Answering a resent command without applying it twice|
|Space coordinator|The technical log: each command's identity and result|Answering retries and recovering after a restart (below)|
|Application|The business log: receipts, movements and audit records, written by APP as business data|People, audits and business queries|

Take a wallet payment. The application stores the payment receipt in its own table. The space coordinator logs that the command with this identity was applied. The spaces hold only the new balances. The space coordinator log is a technical record of commands; the business history is what the application writes.

### Arbitration modes

Only the arbitration step, the choice of which result counts, differs between the two modes.

![Figure 20.3 — Vote mode: spaces check and apply, the space coordinator votes](../en/figures/part-04-consistency-and-execution/20-vote-mode.svg)

*Figure 20.3 — Vote mode: spaces check and apply, the space coordinator votes.*

![Figure 20.4 — Primary-space mode for order books: space A decides, the others apply its transfer groups](../en/figures/part-04-consistency-and-execution/20-primary-space.svg)

*Figure 20.4 — Primary-space mode for order books: space A decides, the others apply its transfer groups.*

|Mode|Which result wins|A space that differs|Used for|
|---|---|---|---|
|Vote mode|A majority vote. With two spaces, the first result wins|Corrected as a whole transfer group: reversed or redone in that space to match the authoritative result (below)|Ordinary spaces that are not hosted (not push groups), such as general quantum services|
|Primary-space mode|The primary space, called space A; there is no vote|Does not arise: the others apply what space A decided|Every hosted (push) group: vote mode is refused for it (`PUSH_GROUP_VOTE_REFUSED`). Order books (order entry and matching), where spaces would often conflict, are one use|

**When the caller gets a reply.** In vote mode, the space coordinator waits for each live space to return for the command, up to the dispatch timeout. With two spaces, the first returned result decides the outcome and the space coordinator still waits for the other return or its timeout. A space that times out sits out that command. A disagreement can add a correction round before the space coordinator replies.

**What the vote compares.** For every leg of a command, the vote compares its outcome in each space: applied, or refused by a bound. It does not compare the balances after the transfer, because those can differ legitimately. With several callers at once, each space applies the commands in its own order. Example: a wallet holds 100, and payment P takes 30 while payment Q takes 10. Space S1 applies P first and reports 70 after P. Space S2 applies Q first and reports 60 after P. Both applied P, so they agree, and both end at 60. The caller gets the balance reported by the winning space.

**Vote mode example.** Three spaces S1, S2 and S3 execute "pay 30 from a wallet". S1 and S2 apply it; S3 refuses it on its bound. The majority outcome is "applied", so S3 is the minority. The space coordinator corrects this one transaction in S3, as described next. Nothing else is copied.

**Correcting a minority: redo or reverse the whole group.** A minority space is never repaired by copying a whole space. With no sequencer, a difference comes from order, not from damage, and the fix is by whole transfer groups. Example: wallet W holds 100 with a lower bound of 0, and T1 pays 80 while T2 pays 50.

|Space|Order|T1|T2|W after both|
|---|---|---|---|---|
|S1, S2|T1, then T2|applied|refused (20 − 50 < 0)|20|
|S3|T2, then T1|refused (50 − 80 < 0)|applied|50|

The balance depends only on which groups were applied, not on their order. So S3 reverses the group of T2 and redoes the group of T1, in any order and with no bound checks in between. It ends with the same set as the majority, hence the same value, and that value is within the bounds because the majority reached it through legal steps. Every quantum value travels with its authoritative result; a position that does not match stays locked until a later result matches. A space that still differs shows a program defect and raises an alert.

**Why the reply waits.** A majority per transaction alone is unsafe. Wallet X holds 2 with a lower bound of 0, and three transactions each take 1. Each of three spaces happens to refuse a different one, so every transaction is applied by a majority and all three would succeed, yet X would reach -1. No space produced that set. So when spaces disagree, the reply waits for the correction, and if the corrected final state would break a bound, the transaction is rejected and decided again by dependency voting. When every space agrees, the initial dispatch completes the reply path.

**Why a primary for hosted groups.** Order books show the need. When many orders arrive at the same moment, two spaces that match them on their own could take them in a different order and produce different fills. Both results would be valid, and a vote would only show that they disagree. So for an order book one space decides and the others follow. Space A matches the orders and returns, with each round, the transfer groups it decided. The others apply them as they are and do not match, so corrections work as in vote mode. The order within one price level is not reconciled between spaces. In a replicated order-book group, success requires a receipt from a live follower that has applied the round and finished joining. Otherwise the answer is "in doubt". A round answered as success is therefore held by at least one space other than the primary. Losing the primary together with its space coordinator does not lose it: on takeover, the successor catches up from that space before it serves. The takeover seals the old generation at the end of the most advanced copy whose history it can verify, and a confirmed round is never left outside the seal. If no surviving space can prove where the old generation ended, the successor refuses to serve rather than guess. The PHY keys `hosted.replication` and `hosted.spaces` select the replication mode and the number of spaces of a push group.

### Joining a space and the space coordinator log

A new or recovered space joins by a block-by-block rolling snapshot. The positions are divided into blocks. The space coordinator assigns a source space, which handles one block at a time:

1. It freezes the block.
2. It forwards the operations it holds for that block and sends the block's contents.
3. It unfreezes the block. All other blocks keep working the whole time.

The source numbers nothing itself: it sends, with each block, the highest sequence number it had received from every space coordinator at the freeze. Every operation of a space coordinator at or below that number is inside the copy; every one above it is not. Number comparison is enough because each space coordinator numbers its own commands and reaches the source over one ordered channel. The joining space caches the decisions that the space coordinators broadcast while a block is not yet online. When the block arrives it drops cached decisions at or below the number, which the copy already contains, and applies the ones above it exactly once. The space coordinators need no gate and no pause for this. The source stops forwarding when the joining space says it has the block.

The joining space overwrites the block, applies the forwarded operations and answers for that block from then on. So it comes online partly before it is complete. Until all its blocks are synced it returns results only for synced blocks, and the space coordinator corrects any early result. If the source space dies, the join continues from another normal space.

![Figure 20.5 — A space joins block by block while the other blocks keep working](../en/figures/part-04-consistency-and-execution/20-block-join.svg)

*Figure 20.5 — A space joins block by block while the other blocks keep working.*

A space coordinator does five things: it dispatches commands to the spaces, counts their results, tells the spaces what was decided so that they stay in step, keeps the log, and runs the join of a new space. It does not decode business content. It sees a command as an opaque set of transfers, so it can serve any domain. A deployment may run any number of space coordinators, one per business domain or area (see Several Space Coordinators). Software does not elect one of them: its availability comes from a hot standby that the deployment supplies.

The space coordinator keeps a log for recovery. A deployment can supply a hot standby with the same identity. There is no space coordinator election and no lease between space coordinators. In memory mode the spaces hold no file of their own.

## Space Coordinator Log and Restart Recovery (S++ Enterprise)

The log is append-only. The space coordinator keeps recent results in a ring in memory. A background thread copies sender-sequence results to the log in batches. With a log directory set, another thread writes the segments to disk.

Suppose the client gets no answer. It keeps the original request key. What can the space coordinator tell it after a restart?

With `qservice.log.dir` set, only sender-sequence records from this log go to disk. The serial must fit `qservice.seq.serial`. This applies to both the typed lane and the generic path. The setting is off by default. An ordinary string key can identify a recent result in memory, but this log does not save that result to disk. Check the business outcome before resending such a request after a restart.

The ordinal Ledger profile `MAPPED_FILE` keeps sender numbers in its own image. It refuses to start if `qservice.log.dir` is also set.

|Key|Default|Effect|
|---|---|---|
|`qservice.log.dir`|empty (memory only)|Directory for the sender-sequence log. Use one directory per space coordinator. Files older than the idempotency validity period are deleted.|
|`qservice.log.flushMillis`|20|Delay between background writes in milliseconds. The actual delay can be longer. No request waits for a disk flush.|
|`qservice.log.memorySegments`|256|With a log directory, the typed lane keeps recent segments in memory. Older sealed segments stay on disk until expiry. The space coordinator uses an in-memory index to read a retained record from its file on retry.|
|`qservice.log.payloadCapBytes`|67108864|Size bound of the stored response payloads of order requests, so a retry returns the same fills. The oldest payloads age out; a retry of one of them is answered as in doubt and never executed again.|
|`qservice.seq.ring`|4096|Recent sender-sequence records in memory. The space coordinator looks in the log for older records. Give the log copier its own CPU core.|
|`qservice.seq.serial`|off|Layout of the requester serial (`sep:<c>` or `fixed:<n>`). With `sep:-`, `shop-47` has prefix `shop` and number 47. Keep the same layout for retained records.|
|`qservice.seq.standbyAck`|false (true in a space coordinator pair)|With `true`, the space coordinator appends the entry marker to the log stream the standby reads before sending the command to the spaces. In a pair with a standby in another process the default is `true`; `false` there means no automatic takeover.|
|`qservice.space.seqRing`|16384|Recent sequence numbers each space keeps per space coordinator on the generic path. Recovery scans at most this many numbers. The typed lane writes no such records.|
|`qservice.lane.groups`|true|Lets the typed transfer lane run groups of three or more plain legs; `false` sends every group through the generic path.|

If a retained record cannot be read from disk, the space coordinator can answer `IDEMPOTENCY_IN_DOUBT` without running the command again. Check the business state before taking further action.

With a log directory set, the space coordinator can answer a retry from a retained result in its files. It asks the spaces for their highest sequence numbers. A majority must answer. The next number is higher than any in the files or in the replies. The spaces can show which commands are missing from the files, but they cannot identify the sender of each one.

A hot standby can use an entry marker only after it reaches the log stream. If the standby is lost too, or there is only a local file, the last commands may be missing from disk. Recovery of this tail is best effort. The tail can be longer than the window a space keeps.

On the generic path, suppose recovery finds three records in the spaces that are missing from the files. For a sender the files know, the space coordinator checks the next three numbers after the last one it saved. It can answer `IDEMPOTENCY_IN_DOUBT` without executing the request. This can also catch a new request. The guard can cover at most three such numbers across all senders. If a sender's first requests were all in the missing tail, the guard cannot recognise that sender. A retry can then run again.

On QService main after 26.12.1, the hosted push endpoint carries an uncertain result in the response body even when the HTTP status is 200. For example, the response can be `{"error":{"code":"IDEMPOTENCY_IN_DOUBT"},"key":"c9-77"}`. `HOSTED_STALE_GENERATION` uses the same envelope and tells the caller to contact the new primary. Keep the original key for reconciliation. For a hosted push, inspect the business or group state, such as the order or balance, before deciding whether to submit another command.

## Several Space Coordinators

A QService deployment can have more than one space coordinator. This section explains why, how the work is divided, and why the space coordinators never disagree. A space coordinator is not a transaction coordinator. Transaction coordinators such as Seata or DTM run distributed transactions across domain databases (TCC mode). A space coordinator only sends quantum commands to the spaces and decides which result counts.

### Why there are several

A dedicated space coordinator can run inside the application process (topology T1) or as a sidecar next to it (topology T2). Several low-volume applications can also connect to one standalone space coordinator that serves as a shared gateway to a space group. The S++ PHY only says how to reach QService; the number and place of the spaces are QService's own deployment configuration.

With a dedicated deployment, two application processes can each use their own space coordinator to write concurrently to the same space group. With a shared gateway, both processes can use the same space coordinator. The work is divided by deployment, for example one application process per market or per business area. There is no assignment protocol, no leader and no election between space coordinators.

### What they share

All space coordinators of a space group share one fact: the *membership table*. It lists the spaces, the space coordinators allowed to connect, and an *epoch*, a number that goes up by one with every change.

- The spaces hold the table. A space coordinator reads it from the spaces at start, not from a local file. The startup configuration only creates the first table of a new group.
- Every command carries the epoch. A space refuses a command with an old epoch. The space coordinator then reads the table again and resends.
- A change, such as adding a space or admitting a space coordinator, must be signed with the administrator's key. Any space coordinator can relay it; none can sign it. A change based on an old epoch is refused, so two changes at once cannot both win.
- The shared gateway checks each application's bearer token and namespace allowlist. Remote spaces identify the space coordinator by mutual TLS and check the namespace of each business command against its admission in the membership table. For a space coordinator with a restricted entry, the space rejects commands with a missing or unauthorized namespace.

Everything else is local to each space coordinator: its numbering, its log, its requests in flight and its vote counts.

### How they stay apart

Each space coordinator decides only the commands it sent. It numbers them itself and keeps its own log. Each space keeps a separate short-term window of recent results for each space coordinator. The numbers of two space coordinators are never compared, so traffic from one can never push out the records of another.

The vote rule is the same everywhere: with an odd number of spaces the majority wins; with an even number the space that returns last does not vote. Two space coordinators that send commands touching the same positions do not need to agree on an order: each command takes the position's lock in every space, and each space coordinator judges its own results. If two spaces apply them in a different order and one result differs, that space is corrected like any other minority.

One rule decides when a space is dead. A space that misses the time limit sits out that command, and a late result is checked afterwards. After a number of consecutive timeouts, set by `qservice.spaces.deadAfterTimeouts` (default 3), the space is dead; any command that completes in time resets the count. A space that is completely silent is declared dead sooner: if it gives no answer to a command and does not take the pending mark within two time limits (2 x `qservice.spaces.timeoutMillis`), it is dead at once, so later commands do not wait for it. A space that lags behind the group's epoch leaves the vote; if it is still behind after one time limit it is dead too. The same key serves ordinary remote spaces and push groups. A broken link, a failed correction or a death reported by the shared liveness service also marks a space dead. Each remote space can be reached over several links: `qservice.spaces.connections` takes 1 to 64 (default 1). Link 0 carries control, ordered and non-dispatch calls and the other commands rotate over all links. A lost link closes all links to that space, and after it reconnects the space is first dead and rejoins by the block join.

When a space joins, every space coordinator that wrote to it confirms that all its earlier commands are decided, by sending a *drained* marker. The space comes online only after it has a marker from each of them. This also works across processes, which then run with `qservice.coordinator.alwaysOrdered=true`. Once all blocks are ready, the space coordinators in the other processes poll for the join (every `qservice.join.drainPollMillis`, default 100 ms), seed their recent entries and send their markers. The process that drives the join waits at most `qservice.join.drainWaitMillis` (default 30 seconds) and the join fails if a marker is missing. Space coordinators whose identity was removed from the membership table are not waited for. A deployment can supply a liveness function with `QServiceRuntimeProfile.setCoordinatorLiveness`, so the join marks a space coordinator that is confirmed dead as drained on its behalf. By default no death is inferred, and space coordinators do not yet register themselves with the liveness service, so a join with a dead space coordinator that nobody confirms waits until the timeout.

### When a space coordinator fails

For a sender-sequence request the space coordinator first registers an entry marker in memory. It links the sender's number to the space coordinator's number. With `qservice.seq.standbyAck=false` (the default for a single space coordinator), a background copier then appends the marker to the log stream, and a command can reach a space before the standby sees the marker. In a space coordinator pair, where the standby runs in another process, the default is `true`. With `qservice.seq.standbyAck=true`, the append finishes before dispatch. The disk write is still asynchronous.

If the whole process dies, it takes an in-process standby with it: a standby in the same process is not an independent failure domain. For a takeover, check which records the standby actually has. Suppose it has the mark for a command with a given conservation ID:

1. A retained result can answer a retry.
2. If the mark is still open, the deployment can resend the command with the same conservation ID.
3. A space that still has the command in its window answers without applying it again. A space that missed the command can now apply it.

A space coordinator that the liveness service has declared dead, or whose identity was removed from the membership table, is fenced. Every space refuses each operation from it that would change anything, so it cannot finish a transaction it started; for that space coordinator such a transaction can only end UNKNOWN. The next space coordinator that meets the transaction's claim on a position settles it from the spaces' own evidence: applied in every space, it stands; applied only in some, it is reversed. A restarted space coordinator always uses a new generation, never the fenced one.

Bringing the standby up is a deployment step; QService does not elect it. Without a standby, the space coordinator restarts from its log directory, as described in the previous section. The other space coordinators are not involved, because they never shared numbers with it. A log kept in a local directory, or replicated to a standby in the same process, does not survive the loss of that process. For an independent failure domain, run the space coordinator as a pair of gateway processes, one serving and one standby. Both members use the same `qservice.group.coordinatorId`, a shared `qservice.liveness` provider and `qservice.coordinator.standby.endpoints`, which lists the endpoint of both members (`<member>=<host:port>,<member>=<host:port>`). With only one endpoint the first failover completes, but the survivor then serves without a standby and the first member cannot start as the standby. The serving member streams its log to the standby over mutual TLS, and with `qservice.seq.standbyAck` (the default for a pair) a command waits for the standby's acknowledgement before dispatch. The standby takes over only when the liveness record shows the pair in sync. The serving member records "out of sync" before it dispatches a command the standby has not acknowledged, and "in sync" again only after a full catch-up. An out-of-sync standby does not serve: it answers 503 `COORDINATOR_RETIRED`, logs `HOSTED_TAKEOVER_UNPROVEN` and needs an operator. The pair covers the loss of one member at a time. Losing both members, or restarting the serving member while no in-sync standby exists, is outside what the pair promises.

### Order books: one primary, a successor order and generations

A hosted (push) group is different. Every one of them, an order book among them, runs in primary-space mode: one space, the primary, decides, and the others follow. So the group has one active space coordinator at a time, the one in the primary space's process.

The primary is chosen without an election:

- The deployment fixes a successor order, for example S1, S2, S3. Every process reads the same order.
- A pluggable liveness service decides whether a space is dead. That is a shared fact, not a guess by each space coordinator. The service is chosen with `qservice.liveness`: `none` (the default), `inprocess` for a single host, or `etcd:<endpoints>` for production (an optional module). Vote mode needs no liveness service.
- The primary is the first live space in the order. When it dies, the next one takes over and the *generation* goes up by one. When a follower dies, nothing moves.
- A space that comes back joins at the end of the order. It never takes primacy back.
- A space coordinator serves only its own generation. Once the generation moves, it is fenced for good: its callers get `HOSTED_STALE_GENERATION` and should check the command outcome, and it stops sending to other spaces.

The primary’s space coordinator waits for every live space to return that item or reach its timeout. A space that times out sits out that item and is corrected when it answers. A replicated order-book request still needs a follower receipt to succeed. Without one, the answer is "in doubt". Only a follower that the membership table shows as live, that has applied the round and that is not still joining counts. So an answered order is held by at least one space besides the primary, and the successor catches up from that space before it serves. After three timeouts in a row (`qservice.spaces.deadAfterTimeouts`) it is dead and later rejoins by the block join. Because it sat out the item, it may not hold that result when the caller is answered. Starting the successor's space coordinator is deployment wiring; QService does not start it.

The fence also lives in the spaces. Every command from the space coordinator to a space of a push group carries the generation. A space, local or remote, refuses a command with a generation older than the newest it has accepted, or older than the one in its membership table. The refusal is `HOSTED_STALE_GENERATION`; it changes nothing and is not a death. The old primary, even one cut off from the table, stops serving at the first refusal.

With a successor order configured, each follower keeps the answer it received for each request key, with the command or the decided round. After a failover, check the retained command receipt at the new primary. A recovery image can carry retained answers, including rejections. An answer that the new primary inherited is returned only once another space holds the same state; until then the retry is answered "in doubt". One limit applies: with three or more spaces in vote mode, the winner is not known when a follower is dispatched, so followers do not keep the answer.

### Worked example

Two markets, East and West, each have an application process with its own space coordinator, CE and CW. Both use the space group S1, S2, S3 for ordinary quantum commands.

1. **Start.** CE and CW read the membership table from the spaces: S1, S2, S3, epoch 7. They read the same table, so they cannot see different groups.
2. **Normal work.** CE sends command 500 and CW sends its own command 500. The spaces keep the two in separate windows. Each space coordinator counts its own votes: two equal results out of three decide.
3. **CE fails.** CE sent command 501. The standby has the mark for 501 and is still running. S1 applied the command. S2 and S3 had not received it. CE's standby takes over with CE's identity and resends 501 with the same conservation ID. S1 answers from its window for CE without applying it again. S2 and S3 apply it. The East client retries and gets one answer. CW notices nothing.
4. **A space is added.** The administrator signs "add S4", and CW relays it: epoch 8. CE's standby sends its next command with epoch 7, which is refused. It reads the table again and resends with epoch 8. S4 joins block by block and comes online after the drained markers.

The East order book is a push group with its own three spaces, B1, B2 and B3, in that successor order. Its space coordinator runs in B1's process:

5. **A slow space.** B3 does not return one item in time. The caller is answered once B1 and B2 have returned, and B3 is corrected when it answers. When this happens three times in a row, B3 is dead and later block-joins.
6. **The primary dies.** The liveness service declares B1 dead. B2 becomes the primary at generation 2, and the deployment starts a space coordinator in B2's process. The old space coordinator is fenced, by the generation in every command and by the spaces themselves, and callers check the outcome at the new one. B2 uses the most advanced copy it can verify to seal generation 1. When B1 returns, it joins at the end: B2, B3, B1.

### Who decides what

|Question|Who decides|
|---|---|
|Which spaces are in the group, and the epoch|The table held by the spaces; changed only by an administrator-signed operation that any space coordinator relays|
|Which space coordinators may connect|The same table: a key per space coordinator, checked with mutual TLS|
|Which space coordinator an application uses|The deployment gives an application its own space coordinator or connects several applications to a shared gateway|
|Which result of a command wins|The space coordinator that sent it, by the shared vote rule|
|Whether a command was already applied|The sending space coordinator's log and each space's window for that space coordinator. The shared gateway uses application ID, namespace and request key to distinguish retries, receipt queries and linked reversals. Accounts in the same namespace can still be shared.|
|Which space is the primary of an order book, and its generation|The liveness service, by the fixed successor order|
|Whether a space is dead in primary-space mode|The liveness service, as one shared fact|
|Whether a space is late for one item|The space coordinator that sent it; three timeouts in a row (`qservice.spaces.deadAfterTimeouts`) make the space dead|


---

<a id="section-24"></a>

# Chapter 21 — Rollback, Inverse Transactions, Reversals and Compensation

"Undo" is one word for several different jobs. Keeping them apart explains what a failure actually leaves behind and who must act.

|Kind|What it does|Who writes it|Example|
|---|---|---|---|
|Rollback|Removes the effects of a transaction that has not committed|Nobody: the resource does it|The receipt insert fails, so the uncommitted wallet debit disappears|
|Automatic inverse transaction|Undoes a *committed* quantum transfer by moving the same amount back|Nobody: the runtime does it|The order save failed after the payment settled, so the runtime moves the money back|
|Version-guarded restore|Undoes a committed ordinary write, if nobody changed the row since|Nobody: the runtime does it, when the backend supports it|Put the old address back, unless a newer address was saved|
|Technical compensation|Runs a declared compensating service for a committed saga step|APP declares the pair; the runtime calls it|`releaseCredit` after `reserveCredit`|
|Business reversal|A new business activity that cancels or refunds an earlier one|The business developer, in SPP|A refund for a returned item|

The first four are technical recovery: they make a failed activity look as if it did not happen, as far as that is possible. The last one is business: it is a new activity with its own history.

## Rollback Undoes an Unfinished Transaction

Rollback removes the current transaction's uncommitted effects. Evidence of the failure stays, and so do other results that were committed independently. What a rollback can cover depends on the resource. In LOCAL mode (Chapter 19) one database transaction holds the wallet transfer, the order update and the receipt, so one rollback removes all three.

Rollback cannot reach anything that already committed. In a saga, each step is its own local transaction. If the third step fails, its own uncommitted effects roll back, but the first two steps are already committed and need separate recovery: inverse transfers or compensation, described next.

## Automatic Inverse Transactions for Quantum Transfers

Petstore pays an order with this quantum update:

```spp
quantum update payOrderFunds(Buyer, Merchant, PaymentAgreement) {
    buyer.wallet -> merchant.cash : paymentAgreement.paymentAmount;
}
```

Suppose the quantum store is separate from the order database. The payment of 30 settles and commits. Then saving the order fails. The runtime now applies the *inverse transaction*: it moves 30 from `merchant.cash` back to `buyer.wallet`, using the same positions as the original. Nobody writes this inverse; it is derived from the original transfer. There is no undo log of old balances and no two-phase "pending" state.

Why not simply restore the old balance? Because other activity may have happened in between. A wallet starts at 100. Request A adds 50, giving 150. Request B adds 20, giving 170. Now A must be undone.

- The inverse transaction subtracts 50: the wallet is 120, and B's 20 is still there.
- Restoring a snapshot of 100 would also erase B's 20, which nobody asked to undo.

![Figure 21.1 — An inverse transaction keeps later activity; restoring a snapshot erases it](../en/figures/part-04-consistency-and-execution/21-inverse-versus-snapshot.svg)

*Figure 21.1 — An inverse transaction keeps later activity; restoring a snapshot erases it.*

The system keeps the identity of the original request, so the inverse is applied once even if recovery is retried, and it confirms the result. APP handles technical confirmation. If the inverse request itself fails or times out, that does not prove the inverse did not settle; it must be confirmed like any other uncertain outcome.

## Ordinary Updates Can Be Restored by Version

Built-in ordinary updates contain no calculation or query. They save facts the scenario already prepared. So the system can keep the facts before the write and the version after it, and undo the write without a reverse service that recalculates anything.

Example: an address changes from A at version 8 to B at version 9.

- Recovery may restore A only if the row is still at version 9, the version this write produced. The restore creates a new version, 10. Setting the version back to 8 would be wrong: a stale request that read version 8 would then be accepted.
- If another request has meanwhile written C at version 10, recovery must not overwrite it. Even if someone later wrote B again, the row's version has moved on, and that is what counts.
- The version check and the restore must be one atomic conditional write, not a check followed by an unconditional write.

![Figure 21.2 — Restoring an ordinary write only if no later version exists](../en/figures/part-04-consistency-and-execution/21-version-guarded-restore.svg)

*Figure 21.2 — Restoring an ordinary write only if no later version exists.*

So quantum recovery and ordinary recovery behave differently. A quantum inverse negates one delta and keeps all later deltas. An ordinary restore puts the old facts back only if no later write exists. If one does, the result is a recovery conflict that APP must handle; later results are never overwritten.

## Technical Compensation Is Declared in APP (S++ Enterprise)

When ordinary steps commit one after another in separate local transactions, the plan is a *saga*. Each committed step needs a compensating step that undoes it. Take a sale with three steps:

1. `reserveCredit` reserves credit on the buyer's wallet.
2. `deductInventory` takes the goods out of stock.
3. `openSalesOrder` opens the sales order.

If step 3 fails, the saga runs `restoreInventory` and then `releaseCredit`: the compensations of the committed steps, in reverse order.

![Figure 21.3 — A saga runs the declared compensations of committed steps in reverse order](../en/figures/part-04-consistency-and-execution/21-saga-compensation.svg)

*Figure 21.3 — A saga runs the declared compensations of committed steps in reverse order.*

Restoring committed steps is technical work. The scenario does not orchestrate it and the front end does not drive it. APP names the compensating service for each step. The following APP block is an S++ Enterprise example: the S++ Community build refuses compensation rules as an Enterprise feature. A compensated service and its compensation both declare the resource they run in and the argument snapshots that serve as recovery evidence (the image at call time before the change, and the image after):

```app
at resource(shopRecords) snapshot(before, wallet.credit) snapshot(after, wallet.credit) compensate(releaseCredit) reserveCredit;
at resource(shopRecords) snapshot(after, wallet.credit) releaseCredit;
at resource(shopRecords) snapshot(before, stock.available) snapshot(after, stock.available) compensate(restoreInventory) deductInventory;
at resource(shopRecords) snapshot(after, stock.available) restoreInventory;
at resource(shopRecords) snapshot(before, salesOrder.total) snapshot(after, salesOrder.total) compensate(cancelSalesOrder) openSalesOrder;
at resource(shopRecords) snapshot(after, salesOrder.total) cancelSalesOrder;
```

The compiler checks that each target is a registered local update with recovery evidence (an after-image snapshot of its arguments), and that a compensation does not itself have a compensation. With `sagaImplementation = SEATA_SAGA` in PHY, the scenario's transaction group is compiled to an Apache Seata state machine. Seata runs the steps and, on failure, calls the declared compensations in reverse order. A missing transaction coordinator or state store fails at startup instead of falling back silently. Compensation rules are generated by S++ Enterprise; the Community native target reports them as an Enterprise feature. Pure quantum services take no compensation of this kind: their reversal is the inverse transaction handled inside the quantum service.

## Recovering Mixed Cross-Domain Transactions

One SPP boundary may update several domains, processes and databases. It states a joint business requirement; it does not promise one shared database transaction. The APP plan and the PHY capabilities decide how restoration works.

Consider a purchase with four updates:

|Update|Effect|Domain|
|---|---|---|
|Q1|Buyer wallet −100, merchant funds +100|Payment roles' domains|
|Q2|Available stock −1, order hold +1|Inventory|
|U1|Save order and agreed lines|Order|
|U2|Save processing receipt|Receipt owner|

Q1 and Q2 conserve different dimensions, money and goods. Their roles can belong to separate domains while one quantum execution handles all deltas. The ordinary repositories may be remote. Current non-LOCAL plans settle the quantum group first, then run the ordinary phases and keep commit records. What happens when something fails depends on where it fails.

**The quantum group does not settle.** Ordinary execution stops. A balance or stock bound can reject the whole group. Its resource removes the uncommitted effects, and U1 and U2 never run. So a purchase cannot debit money without stock, and cannot save a success receipt without settlement. If it is unknown whether the quantum group committed, that must be confirmed; it is not a definite rejection.

**The quantum group settles, but an ordinary commit fails.** Suppose Q1 and Q2 settle, U1 runs and U2 reports a definite conflict. If U1 and U2 belong to a supported XA or Seata AT scope (transaction coordinators that hold several ordinary writes open and commit or roll them back together), that transaction coordinator first rolls back their writes. Then the mixed plan reverses the quantum group automatically. That U1 ran does not mean it committed on its own; its status follows its phase.

```text
Q1 + Q2 settled
  → Execute U1 and U2
  → U2 definitely fails
  → Undo unfinished ordinary transaction
  → Automatically reverse settled quantum group
  → Confirm every recovery result
```

**Ordinary phases committed independently.** Under a saga, U1 may commit before U2 fails. U2's unfinished transaction rolls back, but that cannot remove U1. So U1 is restored next (committed phases in reverse order), and then the quantum changes are reversed. The restore of U1 uses its before facts and the version it wrote. If no later version exists, it can restore without any business recalculation; otherwise a recovery conflict is kept under the APP policy.

**A phase outcome is unknown.** A remote U2 timeout may mean the receipt committed, or that it never ran. Current mixed plans keep the recovery pending instead of reversing earlier commits at once. APP looks up the original request and then completes or restores according to the actual records. Reversing blindly could take back funds and stock for an order and receipt that were in fact saved.

**Recovery itself fails.** If restoring U1 fails or the answer to the quantum reversal is lost, the original evidence and the recovery evidence are both kept. The current implementation records the failed recovery phase and still attempts the others, so the result can be a partial recovery. Every result must be checked: "recovery started" is not "fully undone". APP defines later confirmation, retry and handling. Duplicate protection on quantum inverses prevents a refund being paid twice, and what business is allowed during recovery follows explicit policy.

These capabilities need before facts, versions, records and backend protocols. A shared database does not imply a shared connection, and naming XA, Seata AT or a saga does not prove that a deployment provides it. Multi-process deployment and the distributed transaction engines (DTM, TCC, Seata) are S++ Enterprise modules; S++ Community runs in one process. See [environments](../references/deployment-environments-and-physical-defaults.md) and [storage contracts](../references/transaction-storage-v1.md).

## Local Rollback and Split-Storage Recovery in the Bank Case

The bank case in Part VII, Chapter 33 gives a concrete comparison. A cash reversal has already applied the reverse fund movements when saving the reversal postings fails.

|Deployment and Failure Point|Actual Funds and Ordinary Facts|System Outcome|
|---|---|---|
|Shared local transaction resource; reversal postings fail to save|Funds, the original-transaction flag and reversal contract roll back together; the original remains unreversed|`ROLLED_BACK`|
|Separate quantum and ordinary storage; posting save fails after some ordinary stages commit|Quantum inverse transactions restore funds; ordinary flags or reversal contracts may remain|`RECOVERY_REQUIRED`, `handled=false`|
|Saving the failure-disposition record also fails|Preserve the original failure, actual recovery state and secondary disposition failure|Entering `fail` does not establish successful disposition|

The case's split-storage repository does not yet restore committed ordinary stages automatically. The principle of version-guarded restore is unchanged, but this shows that a backend protocol must actually be implemented and verified before anyone relies on it. Recording reconciliation facts is failure disposition; restoring funds and ordinary records is transaction recovery. They are different things.

The tests also change an original contract's version after it was queried, and verify that the reversal cannot overwrite that later change. Even when split-storage funds are restored, earlier ordinary stages may remain. The system keeps the pending-recovery result instead of letting a direct retry hide it. The [case verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) documents the persisted outcomes.

## Business Reversal Is a New Activity

A business reversal undoes a *completed* activity for a business reason. It is not recovery from a technical failure. Petstore's return refund is written in SPP as its own quantum update, with the arrow pointing the other way:

```spp
quantum update refundReturnFunds(Buyer, Merchant, ReturnRefundAgreement) {
    merchant.cash -> buyer.wallet : returnRefundAgreement.refundAmount;
}
```

The refund has its own contract (`ReturnRefundAgreement`), its own eligibility checks, its own amount, which may be partial, and its own transaction and failure handling. The original payment stays in the history; the refund is added next to it.

A bank reversal works the same way. It finds the original transaction, checks eligibility and forms a new result. The original principal and interest components are restored as they were, not recalculated under today's rates. Cross-day rules, later dependent transactions, funds already paid out and external effects may limit eligibility. None of this applies to a technical rollback before the original commit.

## Compensation Requires Business Decisions

Some effects cannot be undone by a database. Goods that were consumed or shipped, or a message sent to another company, need a remedy that the parties agree on: what it contains, what triggers it and when it counts as done. Systems then execute, record and retry the agreed rules.

Automatic inverses and version-guarded restores do not decide on physical returns or substitute delivery. Database restoration cannot erase external effects, and a later version forbids forcing old values back.

## APP Converts Definite Technical Failures into Business Failures

A technical failure may become a business failure only when its outcome is definite and its business meaning is agreed. A unique-key write that was definitely rejected may become "number already taken". An optimistic-locking conflict may become "the information has changed; please confirm again". SPP then handles the result without seeing database error types. APP defines these mappings one by one, instead of turning every error into one rejection.

A timeout, a disconnection or a lost commit confirmation can happen after the commit. They mean that no definite answer arrived, not that the business failed. APP confirms the outcome before it returns success or rejection. Until then the uncertainty stays a technical recovery case, and no business compensation starts.

So the separation still lets failure information cross layers: definite, meaningful failures become business failures; uncertain ones are confirmed first.

## Evidence and Coverage

When a confirmation is lost, a stable request identity and a way to look up its result are essential. Appendix F separates the recovery paths that are implemented from the coordination and compensation cases that are still open.


---

<a id="section-25"></a>

# Chapter 22 — Code Generation, Interfaces and Target Runtimes

SPP, APP and PHY files describe what the system must do and how it is deployed. The compiler turns them into a program that runs: Java or TypeScript code, REST interfaces, database schemas and runtime configuration. This chapter covers what is generated, what is checked on the way, how interfaces are declared, and the three runtimes the same source can target. Reading the generated output is also a good way to see what a declaration actually does.

## From Models to Runtime Artifacts

The compiler reads the models, the service calls, the role relationships and the transaction boundaries from SPP, and the mappings and resources from APP and PHY. For Petstore it generates, among other things:

- Java classes for the roles, entities and contracts, such as Buyer and PaymentAgreement;
- a service for each scenario and atomic service, such as `payShopOrder` and `payOrderFunds`, with the transaction plan of Chapter 19 built in;
- repository mappings and the DDL that creates tables such as `SHOP_ORDER_LINES`;
- an OpenAPI description of the scenarios that the front end may call;
- runtime catalogs that list the resources, plays and quantum attributes the process needs at startup.

![Figure 22.1 — From SPP, APP and PHY to running artifacts](../en/figures/part-04-consistency-and-execution/22-compiler-pipeline.svg)

*Figure 22.1 — From SPP, APP and PHY to running artifacts.*

The same input always gives the same output. Chapter 12 explains why that helps review.

Change rules in the source files and configuration, never in the generated Java under `target`: the next build overwrites direct edits.

## Generation and Startup Checks

Generation stops with an error on undefined facts, ambiguous parameter binding, illegal calls (for example a scenario calling a scenario), unsupported transaction propagation and contradictory resources. Startup then checks what only the running environment knows: override parameters, the selected environment, resource identities (for example whether a LOCAL plan really has one shared connection), provider contracts and readiness.

Resolution does not depend on file names. All domains are validated before any is generated, and APP files are compiled in two passes (tables first), so a provider may sort before or after its consumers, two domains may play each other's roles, and one domain's tables and scope may be split over several APP files. A table or service declared twice is reported with both declaring files.

Each check gives different evidence. A clean build does not prove that a remote settlement service is reachable and capable today, and a clean startup does not replace concurrency or fault tests.

## Build and Local Demonstration

Run at repository root with the documented JDK 25, Maven and dependencies:

```bash
mvn -pl :petstore-demo -am package -DskipTests -Dspp.environment=develop
SPP_PETSTORE_JDBC_URL='jdbc:h2:file:/tmp/spp-book-petstore' \
  ./demos/petstore/run-demo.sh web
```

The web demo defaults to 8086. This uses an independent experimental database; reusing the path retains old data. Appendix E provides variables and multiprocess commands.

## Interface Declarations in APP and PHY

Interface technology never appears in SPP. A scenario is business behavior; its HTTP method, path, query parameters, wire names and the HTTP status of a business rejection are deployment choices declared in APP:

```app
@parameter(path="{id}/Deposit/Initiate", method="POST")
@payload(request  = "order.facilityId=path.id, order.amount=body.Deposit.Amount",
         response = "Reference=deposit.depositId, Deposit.Amount=deposit.amount")
{ initiateDeposit; }

@rejectionStatus(FACILITY_NOT_FOUND="404", FACILITY_NOT_ACTIVE="409", fallback="400") { }
```

`@parameter` selects the method (GET, POST, PUT, PATCH or DELETE; PUT without it), `@payload` maps path, query and body names to participant fields and back, and `@rejectionStatus` maps the rejection codes of a domain to statuses, with an unclassified technical failure answering 500. An infrastructure failure answers 503 `SPP_INFRA_UNAVAILABLE`: the failed step had no effect, but earlier commits of the request stand. A result that may or may not have taken effect answers 503 `SPP_OUTCOME_UNKNOWN`: check the business receipt first, and resend only with the same caller, serial and input. Names are checked at compile time. The generated OpenAPI carries the declared methods, query parameters and statuses, and a runtime dispatcher serves them. For the other direction, a PHY `remote` declaration with `adapter openApiClient` calls another REST service while the remote atomic stays unchanged in SPP and APP; business outcomes such as an absent party are mapped from status codes. Money travels as a plain decimal with its scale preserved (120.00 stays 120.00) in requests, responses and path or query values.

### The generated OpenAPI contract

Every target describes the operations the front end may call: the native runtime writes `openapi/<domain>.spp.yaml`, the Spring target serves `/v3/api-docs`, and the Nest target writes a static `openapi.json` without a Swagger runtime dependency.

- **Tags.** Operations are grouped by SPP domain. `@parameter(tag="Deposits") { initiateDeposit; }` overrides the group of one operation without changing its verb, path, payload or service name; the key may sit beside `method` and `path`. A blank tag keeps the domain.
- **Errors.** A rejected request is returned as `application/problem+json` with a stable `code`. The documented responses are listed by status, and each description names the codes that the reachable checks can produce (a dynamic enum contributes its possible members; without static codes the codes of the `@rejectionStatus` table are used). The list is an approximation: a scenario can catch a rejection, and an external provider can answer another code. A malformed body or path value is `400` with `MALFORMED_REQUEST`.

- **Technical failures.** The server can return `500 INTERNAL_ERROR` for an unclassified failure. Both infrastructure failures and uncertain outcomes can return `503`. With `SPP_INFRA_UNAVAILABLE`, the failed step had no effect, but earlier independent commits can stand. With `SPP_OUTCOME_UNKNOWN`, the work may already have succeeded or still be completing. Check the business result and the service's request protection before resending. Keep the original caller, `X-SPP-Request-Serial`, target and input. A serial alone cannot prevent a second execution.
- **Parameters, required fields and descriptions.** Query parameters are declared per operation. Field descriptions come from `business("...")` first, then from the adjacent `/** ... */` comment, and the operation description from the scenario's own comment. Fields are marked required unless they are nullable (`int?`, `long?`, `decimal(...)?` or an APP `nullable` declaration). This is documentation only: default values and calculation rules are unchanged.
- **Request bodies are grouped by participant (a change in this release).** For a derived route the JSON body holds one object per participant, named by the participant's wire name: `{"debit":{"amount":5},"credit":{"amount":5}}`. Path keys, facts loaded for an identified participant, and scalar facts that a rule assigns before they are read stay out of the body, and a participant with nothing left to send is omitted. Replies keep their flat names.
- **Reads.** A read-only operation with only path keys (or no input) is a `GET`; with further inputs it is a `POST` with a participant body. On Spring the earlier `GET` with query parameters stays callable as a compatibility route but is hidden from the OpenAPI document; the Nest document omits it.
- **Resource names.** Spring and Nest write kebab-case plural names (`BillingTerms` becomes `billing-terms`, `Analysis` becomes `analyses`). `@parameter(path="...")` pins an irregular name or an earlier spelling and always wins over the derived route.

**Migrating existing clients.** A client that sent the earlier flat body must either move its values under the participant names or keep the original wire mapping: an explicit `@payload(request = "...")` on that scenario retains the mapping you wrote. A `GET` read with query parameters can be moved to the `POST` form one operation at a time (`GET /transfercase/preview-payment?gross=10` becomes `POST /transfercase/preview-payment` with `{"payment":{"gross":10}}`). A route whose plural changed needs the new path, or a `@parameter(path=...)` that pins the old one.

### Several routes for one scenario

A scenario may appear in more than one `@parameter`/`@payload` block. Each block is its own operation with its own path, method, tag and request and response projection, so one behavior can be served under several resources without touching the SPP:

```text
@parameter(path="Member/{memberId}/Loan/{loanId}/Retrieve", method="GET", tag="Member")
@payload(request="Loan.memberNo=path.memberId, Loan.loanNo=path.loanId", response="LoanReference=Loan.loanNo")
{ viewLoan; }

@parameter(path="LoanDesk/{loanId}/Retrieve", method="GET", tag="LoanDesk")
@payload(request="Loan.loanNo=path.loanId", response="LoanRecord.LoanReference=Loan.loanNo")
{ viewLoan; }
```

- The first block is the primary operation. It keeps the scenario name as operation id and handler name, and its response projection is the one applied to in-process replies and `.spptest` replies.
- A further block becomes operation `viewLoan_2`, then `viewLoan_3`, and so on. The native OpenAPI file marks each with `x-spp-scenario`, and the generated interface catalogue lists every block.
- On the Spring and Nest targets a further block is emitted as a projected route, so it must state its `path` and a `@payload` request. Without them the target reports the block as unsupported.
- Two blocks of one scenario that resolve to the same method and path are a compile error (the names of the placeholders do not matter). Earlier compilers ignored the second block silently. A block that declares only a `tag` is grouping, not an operation, and does not count.

### Routes to scenarios with collection participants

An explicit projection may target a scenario whose participants include a collection, such as `Scenario listOverdue(Member, Loan[])`. Request entries address single participants only. The route starts each collection participant empty and the scenario fills it with its own `find ... into`, exactly as on the native target. Without a response mapping the reply is the whole result, collections included. This works on the native, Spring/MyBatis and TypeScript Nest targets.

### Exposing a standard API as a technical service

Industries publish API catalogues of their own: resource-style paths, fixed wire names and a fixed grouping. S++ treats such a catalogue as a technical service, not as business logic. The route, the field mapping and the status mapping are all bound in APP, which intercepts the business scenario from outside (every business service is a `b*p`, and a technical service is another `b*p` placed around it). Three consequences follow:

- The business `.spp` files do not change. The scenario keeps its business names and its rules; only APP knows the catalogue's vocabulary.
- A catalogue that offers the same behavior under several resources is served by several blocks on the same scenario, as above, and a catalogue that returns lists is served by the collection routes above.
- The catalogue's wire shapes come from `@payload` projections and its error statuses from `@rejectionStatus`, so the generated OpenAPI describes the catalogue's shapes while the logic underneath stays the one that the rest of the application uses.

A facade built this way implements the catalogue's semantic API shapes for the operations it lists; it makes no claim of certification or conformance. Publish the list of covered operations next to the facade so that clients can see what is and is not served.

## Sharing PHY Settings Across Domains

An application of several domains usually runs them on the same facilities: one database, one quantum store, one transaction engine. Instead of repeating those settings in every domain's PHY, declare them once in a *shared environment* and let each domain inherit it:

```phy
phy {
    shared environment bank {
        repository records { adapter jdbcObjectRepository; config default = true; config table = "records";
            config datasourceUrl = "jdbc:h2:mem:bank;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
        backend database { adapter localJdbc; at bankRes; repository records; quantumStore ledger;
            config datasourceUrl = "jdbc:h2:mem:bank;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
        quantumStore ledger { adapter jdbcQuantum; config journalTable = "journal"; config valueTable = "vals";
            config datasourceUrl = "jdbc:h2:mem:bank;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver";
            config journalStore = "com.servpp.service.transaction.JdbcQuantumJournalStore"; }
    }
}
```

Each domain's PHY then needs one line, `environment develop inherits bank;`, plus whatever is really its own. The payments domain keeps its records in its own table:

```phy
phy {
    environment develop inherits bank {
        repository records { config table = "payments"; }
    }
}
```

The domain gets everything from `bank`, but its repository uses the table `payments`. A restated block replaces only the items it restates; the other inherited items stay. The generated configuration is the same as if every item had been written out in the domain.

The rules are deliberately strict:

- Nothing is inherited unless the environment says `inherits`. A shared environment is never selected by itself.
- An item is identified by its kind and name, for example `backend database` or `quantumStore ledger`, and inside a block by its own key, such as `config datasourceUrl`. Everything a PHY environment can hold can be shared: datasources, quantum stores, transaction engines, remote endpoints and their defaults, technical services.
- If two parents define the same key, the build fails and names both places. The inheriting environment resolves it by declaring that key itself; nothing else does.
- A cycle, an unknown parent and a duplicate shared name are build errors.

## Hosted Pushdown into QService

Normally the application process runs a service and sends only the resulting transfers to QService. Some quantum services, however, read and change a structure that lives next to the balances, such as an exchange order book. Each new order must look at the resting orders, match, and move money and goods. Doing that from the application would cost a network round trip for every look at the book. APP can therefore declare such services a *push group*: they execute inside QService (an S++ Enterprise module), next to the data, and the application sends one command per request. From the S++ Exchange (rebuilt from the open-source OPEX exchange) case:

```app
push group OrderBook services recordBuy, recordSell, matchBooks, settleBooks, closeOrders, cancelOrder;
check pushdown strict;
group value OrderBook Market on MarketAccount.symbol;
schedule matchBooks(config, market, report) after recordBuy, recordSell;
schedule settleBooks(market, report) after matchBooks;
schedule closeOrders(market) after settleBooks;
```

Services that share a non-quantum structure move together; the compiler warns when a group is incomplete and `check pushdown strict` makes that an error. The scenario sends parameters in one command and receives the report or ticket in the reply; configuration, logs and history stay in the application. `schedule` declares the steps that follow each entry (match, settle, close) and their order; a scheduled calculate may be a group member; S++ source itself contains no endless loop.

![Figure 22.2 — Normal execution versus a push group hosted in QService](../en/figures/part-04-consistency-and-execution/22-hosted-pushdown.svg)

*Figure 22.2 — Normal execution versus a push group hosted in QService.*

The publish build reads the checked S++ bodies and generates the group's Java methods. The hosted loader verifies the signed archive, links the group and runs signed smoke vectors before registering it. No server code is written by hand for the group, and without QService the same services run through S++ Community's general translation with the same semantics, though without the same efficiency. Chapter 38 reports the parity checks and measurements.

## One Source, Several Runtimes

The business source stays the same when the runtime changes. The compiler takes the same SPP, APP and PHY and emits one of three things.

|Target|Command|Emitted project|
|---|---|---|
|Native S++ Community runtime|The Maven build above|The generated Java application of this book's demos|
|Spring Boot and MyBatis|`spp build --target spring-mybatis`|A standalone Spring Boot 3.5, MyBatis, Java 21 project: controllers, services, mapper XML, schema, OpenAPI and JUnit tests translated from the `.spptest` files|
|TypeScript on NestJS and Kysely|`spp build --target ts-nest`|A standalone Node 22 project: Nest controllers and services, typed Kysely repositories, PostgreSQL schema and Vitest tests|

**Choosing a target.** Take the native runtime when the application needs several domains in one process, role performers, hosted services or the native test runner. Take `spring-mybatis` when the maintainers will own a plain Spring Boot and MyBatis project, and `ts-nest` when they will own a Node 22 and PostgreSQL project; both emit ordinary code that needs no S++ runtime library. Anything distributed is S++ Enterprise whatever the target. Technical settings that are not business rules, such as implementation bindings, 64-bit decimal storage, hosted keys and the concurrency mode of a table, are APP declarations and never compiler switches; [Appendix H](#section-54) lists them with the commands.

Two practical notes. On the Spring target a MyBatis query mapper named in APP (`query tots using mybatis "mappers/x.xml#totals" totalsFor;`) must live under the `--source` directory (for example `<source>/mappers/x.xml`); a mapper elsewhere stops the build with "unreadable APP MyBatis query mapper". The generated Vitest suite of the Nest target runs with four workers, because every worker holds PostgreSQL schema locks and more workers exhaust the shared lock table.

The message is that **S++ is the source and Spring or Nest is a target**. The emitted project is ordinary code in a widely used stack, and it needs no S++ runtime library. Leaving S++ is therefore always possible; that is a statement of trust, not a recommendation. Rules still change in the S++ source, never in generated files.

Every `check`, `calculate`, `query`, `update`, quantum update, role projection, enum, date and decimal operation is lowered independently for each target, so the target never reinterprets the business meaning. A construct a target cannot yet express is a build error that names it; the build never publishes a half-translated project. A quantum update becomes one local database transaction: rows are locked in a fixed table and key order, the legs are staged, each position's final balance is checked against its declared bounds, and only then are the writes and the transfer journal committed. A bound violation rolls back and returns the same business rejection as the native runtime.

### Community runs in one process; Enterprise distributes

S++ Community emits and runs a single process with LOCAL transactions on one database. Distribution is S++ Enterprise. Asking a target for a distributed deployment without it fails with a diagnostic (`SPRING_TARGET_ENTERPRISE_REQUIRED` or `TS_TARGET_ENTERPRISE_REQUIRED`) and never falls back silently. The compiler reads the unchanged business source; PHY chooses the technology, and an Enterprise module emits the deployment, wiring and migrations.

Two decisions are kept apart, and the transaction coordinator and space coordinator each handle one.

- The **transaction coordinator** decides whether a source transaction completes or compensates across its participants. Enterprise uses established open-source engines (Seata, DTM) rather than a home-made one, and the generated code carries the fences and the compensation that such engines require: reserved columns and Try, Confirm and Cancel for TCC, undo images for ordinary rows with Seata AT, saga steps with their inverses.
- The **space coordinator** decides the outcome of one quantum group across the replicated spaces of QService. It stays in Java. The generated TypeScript client contains no voting or correction logic: it encodes a command, sends it with a stable idempotency key, receives the receipt and subscribes to pushes.

|Deployment|Spring Boot + MyBatis|NestJS + Kysely|
|---|---|---|
|LOCAL (S++ Community)|Supported source shapes|Supported source shapes|
|Seata TCC and AT; DTM TCC (S++ Enterprise)|Implemented for the Petstore slice; reverse-transfer TCC planned|Seata has no Node client and is not offered; DTM is in development|
|QService, topology T2 (S++ Enterprise)|Planned generated wiring|Available in 26.12: the target emits the Nest client and the sidecar configuration from PHY; a Java space-coordinator sidecar runs on the same host over loopback TLS 1.3. One application and memory spaces in this release|
|SAGA with the unified QService store (S++ Enterprise)|Implemented: APP declares `transactions { mode: SAGA; } quantum { system: UNIFIED_SERVICE; }`; one application instance per domain when collections are resident|Planned|
|Temporal|Planned|Planned|

![Figure 22.3 — Where the space coordinator runs: inside the application or as a sidecar (T2)](../en/figures/part-04-consistency-and-execution/22-coordinator-topologies.svg)

*Figure 22.3 — Where the space coordinator runs: inside the application or as a sidecar (T2).*

Topology T2 has three process roles: the application, the Java space-coordinator sidecar and the independent space servers. The two hops are mutually authenticated TLS 1.3. Durability comes from replicated in-memory spaces, not from a disk write per transaction, so the spaces belong in independent failure domains. A focused proof ran the Petstore payment and refund through a Java client and through a generated-style TypeScript client against the same sidecar and two space servers. Both clients, each with an identically seeded wallet, saw the same steps:

|Step|Receipt|Wallet (cents)|Merchant (cents)|
|---|---|---:|---:|
|Pay 3.75 from a 10.00 wallet|SUCCESS|625|1375|
|Resend the identical payment|SUCCESS, original receipt|625|1375|
|Try to pay 99.00|BUSINESS_FAILED (bound rejected)|625|1375|
|Refund with a new reversal key|SUCCESS|1000|1000|

This proof covers one journey over the existing Java boundary. It is not generated wiring, a full application or a physical-host failure test, and it carries no performance claim.

### Recorded tests by target

Recorded test runs use different suites across targets. CardDemo passed 4,404 native tests, GENAPP passed 842 and bank deposit passed 90. Petstore ran 42 native tests with one skipped. See the individual run records for target-specific coverage.

> **Case: an open credit card platform.** [spp-credit-card](https://github.com/lidonge/spp-credit-card) is an issuer-side credit card platform mapped to BIAN 14.0. At 79f6e73, the Community credit card project contains 24 domain packages and 230 scenarios. Its repository reports 635 passing cases from 62 test files on each of native Java, Spring Boot with MyBatis and TypeScript with PostgreSQL. The Enterprise adapter package is separate.

## Numbers and Environments

SPP states the precision and rounding of a number, for example `decimal(15,2)`, or `decimal(15,0,DOWN)` with an explicit rounding mode. APP and PHY choose how it is stored and held in memory. An application may declare the in-memory decimal representation in APP, for example `decimal default (32,14) as long128;` (Chapter 24). If a representation cannot hold a value exactly, the conversion must fail with an error; it must never silently change the amount.

One scenario can run with different plans in different environments. Petstore's develop environment uses LOCAL with all four domains in one process; its testing environment deploys two domains and a unified quantum store. A test that passed in one environment proves nothing about the other. To know what ran, compare the selected environment, the generated catalog and the startup arguments.

## Verify That Declarations Are Honored

A successful build proves that the source passed the generation checks. It does not prove that the business works. Run the scenarios and check the results: the native `.spptest` tests and the parity runs above do exactly that. Part VI follows Petstore from requirements through fund and stock movements to show the whole architecture working as one system.


---

<a id="section-26"></a>

# Part V — Separating Business and Technology

Business scenarios describe participants, calculations, settlement and failure handling. We now examine the technical capabilities surrounding them: performance, security, reliability, observability, governance and evolution.

One shop order serves as the running example. Chapter 23 shows the two mechanisms of separation: interceptors, which wrap a service from above, and implementers, which replace the data structure below a declaration. Chapters 24 to 27 apply them to performance (caches and on-demand data), security (encryption, fingerprints, access control), reliability (idempotency and duplicate guards) and operations (observation, throttling, safe change). In every case APP selects the strategy and where it applies, and PHY binds the Java technical services, resources and protocols. SPP contains no technical calls. Chapter 27 builds a custom service hook step by step.


---

<a id="section-27"></a>

# Chapter 23 — Separating Business and Technology: Interceptors and Implementers

A technical capability, such as tracing, encryption or a faster data structure, should be added or replaced without touching the business source. Chapter 12 defines the layer boundaries. This chapter shows the two mechanisms that make the separation work in practice: the *interceptor*, a wrapper above a service, and the *implementer*, a replaceable implementation below a declaration. APP chooses where they apply, and PHY binds the Java classes.

## What Separation Gives You: Review, Replacement and Reuse

Separation decides who reviews a change. A new discount rule changes SPP, so business reviewers read it. A new endpoint for a partner changes APP and PHY, so technical reviewers read it, and the discount rule is not touched.

It also makes replacement safe to judge. Suppose the product catalogue moves to a new provider. The new provider must deliver the same facts with the same effects and the same failure meaning, not just the same Java types. For example, a timeout of the new provider must stay a technical failure; it must not turn into "product not found", which is a business answer.

And it allows reuse. Request identification, encryption, tracing and throttling are written once and applied to orders, reservations and wallet funding alike, instead of being coded again in each. Configuration selects where a capability applies; its implementation and its tests establish what it guarantees.

## Bind Java Technical Services Through APP Interception

Capabilities need not all be built into the compiler. Technical developers can implement Java services and bind them around scenario or atomic calls. SPP remains business; APP chooses targets and stages; PHY chooses classes and parameters.

To record durations for shop scenarios and selected atomic calls, Petstore's [technical APP](../../demos/petstore/src/main/spp/petshop/technical-services.app) declares:

```app
technical services {
    invocationTrace;
}

intercept scenarios {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}

intercept findBuyer, rejectPetReservation, insertPetReservationAgreement {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}
```

`intercept scenarios` binds the hook to every scenario in the domain. The named list also binds it to three atomic services. `intercept services` matches every generated service in the domain, including CRUD. If the match reaches a quantum update or its delegate, the compiler raises `SPP_QUANTUM_INTERCEPT` by default. To observe those calls, compile with `--allow-quantum-intercept` (or set the JVM property `-Dspp.allowQuantumIntercept=true`) and use a noncritical `QUANTUM_OBSERVER` hook. The Petstore bindings compile with the default setting.

Its [PHY](../../demos/petstore/src/main/spp/petshop/technical-services.phy) specifies:

```phy
phy {
    technical service invocationTrace {
        implementation: "com.servpp.service.technical.InvocationTraceService";
        config logger = "spp.petstore.invocations";
    }
}
```

The basic CLI accepts this declaration and reports when the optional trace implementation is unavailable. Custom hooks implement `TechnicalService` and must be on the runtime classpath. APP declares name and scope; PHY binds class and configuration. Chapter 27 builds a slow-call observer.

|Stage|When|Typical Use|
|---|---|---|
|before|Before business invocation|Technical access control and start recording|
|after|After normal return|Duration, validation result and completion recording|
|failure|When technical error propagates|Diagnostics and alerts|

`after` means normal method return, not validation acceptance or outer transaction commit. A reservation rejected and handled by fail can return normally and trigger after. Recording after alone cannot certify successful payment.

![Figure 23.1 — The stages of a service hook](../en/figures/part-05-business-and-technology/23-hook-stages.svg)

*Figure 23.1 — The stages of a service hook.*

The event a technical service receives exposes the service name and kind, trusted headers, duration, validation result and technical error. Through `event.call()` it can also read copies of the participant facts, and in `before` it can answer the call with a saved response (below). It never receives the mutable participants themselves. So it directly supports observation, identity-based control and answering from a cache. Rewriting data or changing a response needs suitable adapters. Java capability can evolve while business ownership stays explicit. See the [interception lifecycle in Chapter 27](#interception-scope-and-failure-meaning).

## Serial Numbers Are a Technical Service

A transaction serial number, a log number or a generated reference is a technical value. SPP never allocates it and never mentions the field that holds it. APP declares the rule and the field; PHY chooses the generator. A number with business meaning, such as a voucher number the customer quotes, stays in SPP.

```app
technical services { movementSerialEngine; }

serial movementSerial using movementSerialEngine {
    scope branch, businessDate;
    range 1..9999 wrap;
    format "{branch}{businessDate:yyyyMMdd}-{seq:4}";
    gapless;
}

tables contracts {
    table MOVEMENTS(CashMovement) {
        primarykey(CashMovement.movementCode);
        auto CashMovement.serialNumber serial movementSerial;
    }
}
```

There is one counter per value of the scope, and a date in the scope counts as its calendar day, so the numbers start again every business day. The 42nd movement of branch B01 on December 12, 2026 gets `B0120261212-0042`. The field is filled on insert. An SPP assignment to it is a compile error, but SPP may read it afterwards.

The engine that produces the raw numbers is an ordinary technical service, bound in PHY:

```phy
phy {
    technical service movementSerialEngine {
        implementation: "com.servpp.service.serial.GaplessCounterEngine";
    }
}
```

Every engine is bound the same way; none has its own keyword. The SDK ships a database-sequence engine, the gapless counter used here, which allocates inside the business transaction so that a rollback leaves no gap (the rule says `gapless`), an in-memory engine for tests and an optional engine based on the open-source CosId library. A team can implement the `SerialEngine` interface instead; S++ still applies the range, wrap and format. To replace the whole value, attach any technical service that produces a field value to the insert with `intercept CashMovement { insert: bankSerial -> serialNumber; }`. The built-in serial uses this same mechanism, so a replacement takes the same path.

## Two Ways to Separate Business from Technology

A service hook wraps a business call from above. APP selects the call and the stage, and PHY names the technical class. A collection implementer works below a declaration. APP selects the data structure that will hold the collection.

### Interceptor: A Wrapper Above

An interceptor leaves the service's internals unchanged and adds technical behaviour at its input and output boundary. The design covers four uses:

- **Transform input or output**: encrypt a field, mask a card number.
- **Route**: send reads to a replica and writes to the primary, or choose a shard.
- **Short-circuit**: answer from a cache, or refuse a call that exceeds a rate limit.
- **Observe**: record metrics, audit trails and traces.

Why can any business service be intercepted? S++ describes all business as *b\*p*: a behaviour (b) applied to a participant (p). "Debit" applied to "wallet" is one; "reserve" applied to "stock line" is another. A technical concern has the same shape. "Answer from memory" applied to the product query is a behaviour applied to a participant, and so is "record the duration" applied to the payment service. Putting a technical b\*p around a business b\*p gives a new, separate technical b\*p; the business b\*p itself is not edited. So sharding, read/write splitting, caching and metrics are compositions of this kind, not special language features.

The wrapper must preserve the business result. With the service hooks shown above, a read-cache handler can check for a hit in `before`. On a hit it can call `event.call().complete(cachedResponse)` to return the saved response. On a miss it lets the read run.

A scenario hook observes the scenario only. It gains no access to the quantum updates the scenario calls. A hook bound to a quantum update (see the compiler opt-in above) can observe the boundary but nothing else: `complete` and read-source selection fail with `QUANTUM_OBSERVATION_ONLY`.

### Choose a read source for one query

Suppose a fee lookup can use a slightly older amount. A ledger lookup after a posting must see the new entry. Keep both queries in SPP and bind their existing names in APP. An implicit `find` is already a query service.

```app
technical services {
    entryPrimary;
    feeReplicas;
}
intercept findEntry {
    before: entryPrimary;
}
intercept findFee {
    before: feeReplicas;
}
```

Bind the classes in PHY.

```phy
phy {
    technical service entryPrimary {
        implementation: "com.servpp.service.technical.PrimaryRead";
    }
    technical service feeReplicas {
        implementation: "com.servpp.service.technical.postgres.ReplicaRead";
    }
}
```

Regenerate the native Java services after changing either file. Each selector applies to all calls of its named query. Use `PrimaryRead` for lock reads, write decisions and any service with mixed consistency requirements. It retains the original repository and reuses its transaction connection, so an uncommitted posting is visible. Writes keep their original resource.

`ReplicaRead` uses the primary in a transaction. Outside one it borrows from a read-only HikariCP pool. Put pgJDBC on the application classpath and provide `pgreplica.properties` on the classpath, or set `-Dpgreplica.hikariConfig=/path/to/pool.properties`. The URL must carry `targetServerType=secondary`. Supply credentials through deployment configuration. An example pool file contains

```properties
jdbcUrl=jdbc:postgresql://replica1:5432,replica2:5432/ledger?targetServerType=secondary&loadBalanceHosts=true
maximumPoolSize=12
connectionTimeout=1000
```

pgJDBC balances physical connections. Pooled requests can reuse the same standby. An absent pool file or a failed borrow sends the read to the primary before SQL runs. SQL errors propagate without a retry. Both repository hydration and MyBatis bindings keep the original parameters and result mapping.

For tables with `readCache: caffeine` or `readCache: valkey`, a replica query can use a shared primary-key hit in the current table epoch. On a miss, the replica returns its own row without caching it, since it may still be behind the latest commit. `PrimaryRead` and fallback to the primary bypass both caches and reuse the open transaction connection when present.

A custom selector declares `TechnicalService.Capability.SELECT_READ_SOURCE` and calls `event.call().useReadSource(ReadSource.primary())` or supplies `ReadSource.of(dataSource)`. Only one selector may bind to a query, in `before`, and it cannot also call `complete`. Using a pooled source inside a transaction that already holds a connection fails. The implementation owns the consistency decision.

### Accept a write now, commit it later

Some writes may be acknowledged as soon as they are safely recorded and committed a moment later: an audit entry, a usage record, a notification row. The S++ does not change. Which service runs this way is a technical decision, so APP names it. A compiler switch could not tell a business journal from any other write; an interception names the exact service.

A scenario records an entry:

```spp
Entity Entry { String ref; long amount; }
Contract Report short report { String ref; long amount; }
atomic calculate prepareEntry(Report, Entry) {
    entry.ref = report.ref;
    entry.amount = report.amount;
}
Scenario record(Report, Entry) {
    prepareEntry;
    transaction { insertEntry; }
}
```

Run as it stands, `insertEntry` commits inside the scenario's transaction. To accept the insert on local disk and commit it in the background, APP declares a technical service and intercepts the implicit insert before it runs.

```app
technical services { backgroundWrites; }
intercept insertEntry { before: backgroundWrites; }
```

PHY binds the class.

```phy
technical service backgroundWrites {
    implementation: "com.servpp.service.technical.DurableAsyncService";
}
```

The hook appends the call's arguments to a persistent log owned by the application, hands the call to a worker pool and lets the caller continue. The worker commits the insert in its own transaction and marks the log entry done. After a restart the unfinished entries run again without waiting for another call. Remove the binding and the same S++ runs again, with the insert committing in the caller's transaction. The hook changes when the row appears, never what the business means.

Know what you accept. The caller's acknowledgement means "recorded", not "committed". A later rollback or retry of the scenario cannot cancel an accepted call, and a read right after the call may not see the row yet. Delivery is at least once, so choose a key that is stable across business retries; a duplicate key is acknowledged as an insert that is already committed. The row must be self-contained: no quantum updates, no participant projections, no state that belongs to the caller. The portable binding covers a direct single-row insert with one serializable argument. Thread count, log directory and whether log writes are forced to disk are properties of the component (`spp.async.threads`, `spp.async.dir`, `spp.async.fsync`), not of APP. The log holds the arguments in plain text, so protect its directory like the database. Generated test fixtures wait for the background writes after each request, so the next assertion sees the row; production calls never wait.

This is the pattern for any change of execution: asynchronous, routed, answered from a cache. A technical service intercepts the one business service concerned, and nothing in S++ or in the compiler decides which service that is.

### Implementer: A Wrapper Below

An implementer is the opposite shape. The S++ declaration is the outward interface and its appearance is fixed; only the inner implementation is swapped. The declaration states the semantics, and whatever sits inside must honour them.

In this order book, each bid price has one queue. Orders within a queue are sorted by acceptance number.

```spp
domain orderbook;

Entity MarketAccount {
    String symbol;
    BookQueue[] bids ordered by price unique;
}

Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
}

Role QueueItem {
    long acceptNo;
}
```

The default collection is a ring. To change the storage, keep the S++ file and add these bindings to APP.

```app
domain orderbook;

bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" {
    step: "0.01";
    low: "50.00";
    slots: "10000";
};

bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" {
    capacity: "64";
};
```

`SteppedOrderedMap` stores prices on a grid. Here, 50.00 uses slot 0 and 50.01 uses slot 1. Prices outside the 10,000 slots or between ticks go into a sorted fallback. `MonotonicFifoRing` starts with room for 64 orders and grows as needed. Use it when acceptance numbers arrive in nondecreasing order. It rejects an insert whose key is lower than the last one.

A collection binding can be used on the quantum path. Run the same business tests with and without the APP bindings. To compare the library implementations with the default ring, run this test from the `spp-basic` checkout.

```sh
mvn -pl appframe -am -Dtest=SppLibCollectionsTest -Dsurefire.failIfNoSpecifiedTests=false test
```

### Choosing Between Them

| | Interceptor | Implementer |
|---|---|---|
| Position | Above the service, at its boundary | Below the declaration, inside |
| Changes | What goes in or out, where it runs, whether it runs | Only how the declared semantics are realised |
| Adds behaviour | Yes, a technical b*p | No |
| Quantum path | Observation only, with explicit compiler opt-in | Allowed |
| Correctness shown by | The technical b*p leaves the business result unchanged | Same business tests pass on default and bound implementation |

![Figure 23.2 — Interceptor above the service, implementer below the declaration](../en/figures/part-05-business-and-technology/23-interceptor-and-implementer.svg)

*Figure 23.2 — Interceptor above the service, implementer below the declaration.*

Use an interceptor when a technical concern must be added around a service; use an implementer when the declared semantics are right but the default representation is not the fastest for your workload.

With full separation, the contract between business and technology is the S++ declarations together with the business tests. Whether a swapped technical implementation is still correct, whether an implementer or an interceptor that must not change results, is decided by those tests. Test sufficiency therefore matters more than a quality metric: when every mutant of the business logic is caught by the tests, a technical swap that passes them cannot have altered the business, and that is the guarantee of decoupling.

## Optimization Must Honor Business Agreements

Display names may tolerate caching; payment cannot overwrite balances based on caches. Lists may return summaries, while returns need eligibility facts.

Business defines fact purposes and results; technology chooses strategies. It cannot omit checks or relax quantum bounds for speed or success rate. Freshness, recovery and outputs must honor agreements.

The next chapters discuss performance, security, reliable execution and governance. Facilities may reside in runtime, integration or adapters, without each becoming a remote microservice.


---

<a id="section-28"></a>

# Chapter 24 — Performance: Caching, On-Demand Data and Optimisation Layers

Performance work in S++ never edits the business source. This chapter covers four techniques: observing where time goes, caching repeated reads, loading and returning only the facts that are needed, and the three layers where optimisations may live. Chapter 11 explains why the size of business services does not have to change for any of them.

Not everything here is finished. Observation and answering from a cache work today. General response projection, compiler pruning of unused role facts and multilevel caches are designs; each section says which is which.

## Observe Performance Before Choosing an Optimization

Measure first. A slow order may be slow because of product reads, stock settlement or saving. A technical service bound in APP to the `after` and `failure` stages (Chapter 23) records each query's and scenario's name, duration and faults, and shows which one dominates. No timing code enters SPP. A Java collector can feed an existing metrics system through PHY. Chapter 27 builds such an observer.

Interceptors can read copies of participant facts, and in `before` they can answer a call with a saved response, which skips the call (Chapter 23). They cannot modify participants. Field selection and response projection therefore belong in query, repository or output adapters.

## Caches Reduce Repeated Access

A cart with ten lines may need the same product facts several times, and the product domain may be in another process. Caches avoid repeating those reads. There are three scopes:

|Cache|Lives for|Saves|
|---|---|---|
|Request cache|One call|Repeated reads of the same product inside one scenario|
|Process cache|Many requests in one application instance|Reads of slowly changing facts, such as product names and categories|
|Shared cache|Many application instances|Reads of the source domain across the whole deployment|

The scenario does not change. It still calls the role query, for example the product find. When the cache has the facts, it completes them; when it does not, the query runs. Nobody writes "cache first, database next" in a scenario.

Three rules keep a cache honest:

- **The key covers identity, loaded fields and version.** A cached entry that has a product's name does not necessarily have its price and status.
- **Freshness follows purpose.** A product name shown on a page may be a few minutes old. A price used to settle an order must come from an authoritative source.
- **Balances are never settled from a cache.** A cached balance may be shown, or used to prepare a request, but the settlement checks the real value (Chapter 20).

![Figure 24.1 — Three cache scopes around an unchanged role query](../en/figures/part-05-business-and-technology/24-cache-scopes.svg)

*Figure 24.1 — Three cache scopes around an unchanged role query.*

## Cache a Table by Key in APP

A table that is read by primary key far more often than it is written, such as rates, fees or product facts, can name a cache in its APP mapping. The scenario still calls the same find. The generated code answers from the cache when it can.

```app
tables entities {
    table FEE(Fee) {
        readCache: caffeine;
        primarykey(Fee.code);
    }
}
```

The default is no cache. The value names where the rows are kept: `invocation` (the rows one scenario call has already read), `caffeine` (all calls of this process) or `valkey` (all processes that share one server). Size, time-to-live and server address stay in the cache component's own configuration. The rules that keep it honest are the ones above, made mechanical:

- **A commit invalidates what it wrote.** On the native target the table gets a new epoch, so a row read before the commit is never found after it. On Spring the commit evicts the primary keys the transaction wrote, and other keys of the table stay cached; the table's cached queries are dropped, and a write whose key is not known (bulk SQL, or an insert whose generated key the driver did not return) drops the whole table. A rollback invalidates nothing.
- **A transaction sees its own writes.** Until it commits, it neither reads from the cache nor fills it for a table it has written.
- **Locked reads never use the cache, and quantum values are never cached.** A `for update` read goes to the database. A table that owns quantum fields can cache its ordinary columns, but the quantum values are always read through the quantum store, also on a cache hit.
- **Only S++ writers are tracked.** A row changed by hand or by another system appears after the time-to-live, so such a table should not be cached.
- **A per-process cache sees only its own process's writes.** An invalidation reaches the instance that wrote. A cache that also remembers absent keys can hide a row that another process or hand-written SQL inserted until the time-to-live ends, and a transfer from this process may meanwhile fail with `PERSISTENCE_NOT_FOUND`. Do not put a per-process `caffeine` cache on a table whose rows other processes insert and this process must see at once.

The table needs a primary key and the default version-column concurrency.

## On-Demand Queries Reduce Read Sets

A role can expose many facts while one service needs only a few. Because the compiler sees every service that uses a role, it can work out which facts are actually needed, and the query can fetch only those. This is a design (Appendix C13), not a finished feature.

Example: Buyer has a name, an avatar, an address and a tier. The discount calculation needs only the tier; placing an order also needs the address. The role stays Buyer, but each scenario loads less.

Retain identity, internal baselines and loaded-property markers. An unloaded address must not become an empty saved address. Partial loading and saving need a protocol, not merely shorter SQL.

## On-Demand Responses Reduce Output Sets

What a calculation needs and what a page should show are different. A quotation may use the address and all pricing facts, but the page shows only names, quantity, unit price and total.

APP can define output sets per entry: order summaries, detailed lines, or payment receipt and system result. Roles and contracts retain meaning; output adapters select allowed needed fields.

Queries determine retrieval; response selection determines disclosure. Internal sensitive facts need not reach the page. Selection must cooperate with permissions, masking and replay.

Today the generated web interfaces mainly return the completed input objects and the result information; APP `@payload` mappings (Chapter 22) already choose the response fields of an endpoint. General projection, role-use query pruning and multilevel caches still need implementation and verification. Appendix C13 states the conditions they must meet.

## Batching and Execution Paths

Reads of independent goods can be batched or run in parallel (`parallel { }` in a scenario). Quantum services can merge requests into one command. Ordinary updates that are ready can save at the same time (`ordinaryUpdates: PARALLEL`, Chapter 19).

Calculations and checks normally run in the scenario's own process, so small work costs no network call. Compressing large payloads saves bandwidth but costs encoding time; decide by measurement.

Measure the whole request: total time, how much is read and returned, cache hits and calls to the source domain. A list that becomes faster by returning less may cause many detail reads later, and then the data sets need adjusting. Appendix C describes experiments.

## What Limits Throughput

Most of a business system can be scaled out by adding machines. Queries can run on read replicas or a distributed database. Ordinary writes, such as orders, authorization records and logs, are partitioned by key. One part cannot be split this way: the conserved update of a quantum group. Bounded transfers on a shared position must be decided against its one current value.

Take a card authorization:

1. Read the card and its limits (a read replica can answer).
2. Check the rules (any instance can do it).
3. Move the amount from available credit to a hold (a quantum update).
4. Store the authorization record (a partitioned table).

Steps 1, 2 and 4 grow with more instances and more partitions. Step 3 sets the ceiling for the whole system. The authorization record stays an ordinary business entity; it is not folded into the quantum log, so it can be partitioned like any other table.

Two consequences follow. A single-node benchmark of one business service does not measure the system's throughput, because its scalable parts were not scaled. And performance work belongs first to the quantum core, such as the standard quantum store in the application database or QService, while the rest is a deployment choice made in APP and PHY: partitions, replicas and instance counts.

## Optimisation Layers

Performance work never edits business source. It happens in three places:

|Layer|What it may do|Example|
|---|---|---|
|Compiler, general|Lowerings that S++ semantics already grant to every program|Decimals by declared precision: up to 18 digits as a scaled `long`, up to 38 as an exact 128-bit value, wider as BigDecimal; overflow is an error, never a wrap|
|APP selection|Representation and structure choices for one application|`decimal default (32,14) as long128;`, `bind BookQueue.items : ring;`, a push group (Chapter 22)|
|Platform library referenced from APP|A general structure supplied by the platform (QService platform libraries are S++ Enterprise components), loaded by a versioned identifier|`sink orderPool using "qservice.order-book/1" { ... }`, an order-book index for an ordered row pool|

![Figure 24.2 — Where an optimisation may live; the business source never changes](../en/figures/part-05-business-and-technology/24-optimisation-layers.svg)

*Figure 24.2 — Where an optimisation may live; the business source never changes.*

The compiler applies only what the language grants. A field that is too wide for a fast path is reported, not narrowed: precision is a business or APP decision. A structure the language does not imply, such as a columnar layout, is not introduced by the compiler; it must be selected in APP or supplied by a platform library. A platform library is general: the order-book sink serves any pool whose named queries read an ordered collection by partition, side, status and price, and the same checked queries run on the general index when the library is absent.

Hand-written versions are useful as lower bounds for estimating what remains, not as published results. Chapter 38 reports generated-code measurements together with the hardware they ran on.


---

<a id="section-29"></a>

# Chapter 25 — Security Services: Encryption, Fingerprints, Access Control and Audit

Security protects requests, stored facts and results. It is technical work, and it does not replace business rules: proving who a caller is does not prove that the caller may have a refund. This chapter places each security task in its layer.

## Protect Data in Transit and at Rest

A customer's address may travel between domains and be stored in several databases. Two different protections apply:

- **Transport encryption** (for example TLS) protects the address while it travels.
- **Field encryption at rest** protects it in the database and in backups.

Neither replaces the other. Both are chosen in APP and PHY. The business never handles ciphertext, never chooses keys and never calls a decrypt function; the scenario sees the plain address. Keys live in a dedicated key-management facility, and PHY supplies its endpoint and configuration. When keys are rotated or an algorithm is upgraded, the adapters change and the business meaning stays the same.

Order matters at the edges. Authentication and decryption happen before the business runs; output encryption happens after it. These steps depend on each other, so they cannot be reordered freely just because some business atomics may run in parallel.

![Figure 25.1 — Security tasks along one request; business eligibility stays in SPP](../en/figures/part-05-business-and-technology/25-security-layers.svg)

*Figure 25.1 — Security tasks along one request; business eligibility stays in SPP.*

## Fingerprints Identify Content; Integrity Protection Verifies It

A *content fingerprint* is a digest computed over a normalized form of a request, used to detect that its content changed. Example: a client sends request number R-17 to transfer 100. Later the same number R-17 arrives asking for 200. That is not a retry of the first request; it is a conflict. Comparing the stored fingerprint with the new one detects it (Chapter 26 uses this for idempotency).

Two rules make fingerprints useful:

- **Cover all relevant content**, including the parties, not just the amount. Otherwise "100 to Alice" and "100 to Bob" look the same.
- **Normalize consistently**, so that the same fields in a different order, or with different spacing, give the same fingerprint.

The request identity says *which* call this is; the fingerprint checks that its content matches the original.

A plain digest does not prove who sent the request. An attacker who can replace the content can also replace the digest. When the origin matters, use an authenticated check such as an HMAC or a digital signature. The integration layer verifies it, and SPP receives facts that are already verified.

Biometric fingerprints are a different thing: a means of authentication. If the business requires a verified identity, for example for a large withdrawal, that requirement and its result are business facts in SPP. The biometric check itself stays in the technical layer.

## Authentication, Permissions and Business Eligibility

Three questions, three answers:

|Question|Answered by|Example|
|---|---|---|
|Who is calling?|Authentication (technical)|The caller is the logged-in buyer M-1001|
|May this caller use this entry and see this data?|Access control (technical)|Buyers may call the refund entry, and only for their own orders|
|Is this activity allowed?|Business validation (SPP)|The order belongs to this buyer, was delivered, and the return deadline has not passed|

APP supplies the trusted identity and the technical protections. SPP expresses the relationships and qualifications. Petstore checks order ownership in SPP:

```spp
atomic check checkOrderOwner(Buyer, ShopOrder) {
    require(shopOrder.buyer == buyer, RejectionCode.ORDER_NOT_FOUND);
}
```

This check is only meaningful if `buyer` really is the caller. A Buyer object sent in the request body is not proof of identity, and a duplicate-click marker set by the browser is not authentication. The integration layer verifies the caller first and binds the trusted identity to the participant before the business runs. Note also the rejection code: a stranger's order is reported as not found, so the answer does not reveal that the order exists.

## Technical Access Control in `before`

Some entries are internal and may be called only by certain verified systems. A Java technical service can enforce this in the `before` stage (Chapter 23): it reads the trusted headers and rejects an unauthorized call before the business starts. APP selects the entries, PHY selects the implementation, and SPP contains no technical identity code.

A failure in `before` prevents the call. The call then goes to the `failure` stage with the original technical error. The trusted headers must already have been set by authentication; a value typed by a user can never become a credential. Ownership and payment eligibility stay SPP checks.

The event metadata contains no addresses, amounts or message contents. Field encryption, content fingerprints and masking therefore need data or communication adapters, not an interceptor. Interception can audit *calls*, but evidence that a transaction committed must come from the transaction and storage records.

## Output Control and Audit

An order detail page may show a full telephone number while an order list shows a masked one, such as `***-***-1234`. APP combines permissions, selected fields and masking. The same rules must apply to logs and replays, not only to normal responses.

There are two kinds of records:

- **Technical audit** records callers, entries, verification results and traces.
- **Business contracts** record parties, amounts and processing results.

A shared correlation identity links them, so a security inquiry and a business inquiry can each find what they need without exposing keys or unnecessary sensitive facts.

One facility can serve many scenarios. But algorithms, key management, authentication and permissions each need a real implementation and verified scope. This chapter does not claim that all security infrastructure is built into S++.


---

<a id="section-30"></a>

# Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution

A repeated request must not repeat its business effect. Four different problems hide behind "repeated", and each has its own protection:

|Problem|Example|Protection|
|---|---|---|
|The same request arrives twice|The page retries a payment whose answer was lost|Idempotency: request identity|
|Two requests do the same thing by accident|A double click sends "add to cart" twice|Duplicate guard: a time window|
|Two different requests compete|Two clerks edit one profile|Optimistic locking (Chapter 19)|
|Nobody knows whether a request committed|A timeout|Confirmation before retry|

## Idempotency Identifies the Same Request

A payment of 100 dollars settles, but the answer never reaches the page. Before sending the payment again, the page needs to know how the service recognises a retry.

A remote update is identified by three things. Keep the same caller, the same serial and the same target service. Check that request protection is enabled for this call and that the record is still within its retention period. Here is how a backend that saves replies and checks the input handles the payment.

1. The first request with serial S-501 claims that identity. The service runs and saves the completed result.
2. A retry with the same identity and the same input gets the saved reply while the record is retained.
3. With the same identity but a different amount or payee, the input no longer matches. The service rejects the request (see Chapter 25 on fingerprints).
4. If the outcome is still uncertain, check the original payment. Keep its identity for recovery.

![Figure 26.1 — A protected request with a backend that saves the reply](../en/figures/part-05-business-and-technology/26-idempotency-outcomes.svg)

*Figure 26.1 — A protected request with a backend that saves the reply.*

With DTM a retry under the same key after a successful saga can return `SPP_REQUEST_ALREADY_COMPLETED`. Look up the receipt.

While the earlier saga is still unresolved, DTM can return `SPP_OUTCOME_UNKNOWN`. Keep the original request identity for recovery.

Without a request coordination provider, native code runs the call directly. The payment can run twice even with the same serial. If the client omits `X-SPP-Request-Serial`, the native web server generates a fresh serial for each call.

The serial number is not the order number. One order goes through many activities, such as payment, shipping and refund, and each call has its own serial. A retry must reuse the serial of the original call. A client that creates a new serial on every retry makes the same payment impossible to recognize.

## Duplicate Guards Identify Repeated Operations

Idempotency recognizes one request sent twice. A duplicate guard recognizes two *different* requests that look like one accidental action. A double click on "add to cart" produces two requests with two serials; idempotency treats them as different, but the buyer meant one.

APP declares which facts identify such a duplicate and for how long, for example "same buyer, same goods, same quantity within 2 seconds". After the window ends, the same addition can be legitimate again: the buyer may really want two. So the rejection must never be permanent.

Whether an order can be paid again is SPP business eligibility. Expired technical windows do not make it payable or imply no previous settlement. Both protections cooperate.

A scenario can also declare an APP `idempotency key(...)` for a business identifier such as a delivery reference. The runtime checks it on entry. A completed duplicate within the window gets a result code, by default `REQUEST_DUPLICATE`, or a configured acknowledgement. An unresolved claim can return `REQUEST_RECOVERY_REQUIRED`. A known key past its deadline returns `REQUEST_EXPIRED`. These responses leave the original payload out of the reply.

For quantum settlement in S++ Community, the JDBC journal compares a versioned SHA-256 fingerprint of the request: the same key with the same request returns the saved receipt, and a changed expression, operand or bound is rejected with `IDEMPOTENCY_PAYLOAD_MISMATCH` (Chapter 20).

Remote request protection and UI guards are separate. A local call has no separate remote registration. The quantum store has its own rules for retries. Queries do not replay through the update protocol. Query caches are distinct. See [call idempotency](../references/app-call-idempotency-and-duplicate-guard.md).

## Optimistic Locking Protects Competition Between Different Requests

Two legitimate edits of one profile are not duplicates, but they can still collide when both start from the same old facts. Conditional updates compare the query baseline and reject a write after a newer version (Chapter 19). Quantum services apply deltas and check the real bounds at settlement (Chapter 20).

So three mechanisms protect three different things: deduplication protects against repeated calls, versions against competing overwrites, and quantum settlement against wrong amounts under competition. One duplicate key cannot do the work of all three.

## Confirm Outcomes Before Retrying

A timeout may mean the work never committed, or that it committed and only the confirmation was lost. APP looks up the original execution by its identity, or keeps it in recovery status. Repeating a whole uncertain scenario with a new identity can debit twice or accept twice.

A retry is safe when the system has confirmed that everything was restored and no independent stage committed. If completion is partial or unknown, the original request's recovery continues instead. The runtime attempts to reverse compensable transfers; ordinary restoration follows version contracts; business handling follows rules. Part IV, Chapter 21, distinguishes them.

Retries need deadlines, limits and backoff. Exhaustion does not create a compensation policy; preserve evidence and enter defined technical handling.

## Interceptors Observe; Execution Protocols Confirm

Java services can correlate request identity, target and failures. Scenario entry events may include idempotent replay; if replay does not execute atomics, it produces no repeated atomic execution events.

Two entry events do not prove two debits; atomic after does not prove outer commit. Registration, journals and receipts establish actual duplication.

Current after/failure are observation stages, and failures do not replace original results/errors. There is no arbitrary retry, result mutation or independent commit callback. failure must not simply rerun payment. Execution protocols retain confirmation and reversal responsibility; interception supplies diagnostics.

## Durable Records Survive Restart

Memory-only registration can forget requests after restart. Required update recovery uses durable identities and results coordinated with actual settlement.

The framework supports two stores for request registrations: a memory store, which is fast but forgets on restart, and a JDBC store, which survives restarts. Unknown or partially committed records cannot expire into brand-new requests. Split zero creation also uses durable technical tasks rather than new business compensation. Central strategies keep scenarios focused on results rather than rewritten retry protocols.


---

<a id="section-31"></a>

# Chapter 27 — Observability, Resource Protection and Safe Technical Change

A running system must show where it is slow or failing, protect its resources when a dependency misbehaves, and accept technical changes without changing business meaning. This chapter covers all three: traces and a custom observer, throttling and degradation, and how to verify a technical change.

## Traces and Metrics Locate Problems

Slow ordering may reflect product queries, stock settlement waiting or ordinary-save conflicts. “Order failed” alone identifies none.

So trace scenarios, calls between domains, transaction phases and recovery. Measure duration, errors, cache hits, version conflicts and pending requests. Keep apart the states that matter after a failure: quantum work that settled, ordinary work that failed, and inverse transactions that are not yet confirmed (Chapter 21).

Contracts and traces answer different questions. Contracts say what was bought, paid and processed. Traces say which path a request took, where it failed and how far recovery has come. A correlation identity links the two, so technical details such as connections or threads never have to appear as business state on a page.

## Add a Slow-Call Observer in Java

Suppose calls over 200 ms need a separate record. Implement `TechnicalService` and read each `TechnicalInvocation` to record the service name, phase and elapsed time. The SDK sample uses the same interfaces in [CallCounter](https://servpp.com/tutorial/files/sdk-tools/samples/custom-services/src/main/java/example/technical/CallCounter.java/).

```java
package example.technical;

import java.util.Map;
import java.util.logging.Logger;
import com.servpp.service.technical.TechnicalInvocation;
import com.servpp.service.technical.TechnicalService;

public final class SlowCallObserver implements TechnicalService {
    private long thresholdNanos;
    private Logger logger;

    public SlowCallObserver() {}

    @Override
    public void configure(Map<String, String> config) {
        long millis = Long.parseLong(config.getOrDefault("thresholdMillis", "200"));
        if (millis < 0) throw new IllegalArgumentException("Negative threshold");
        thresholdNanos = Math.multiplyExact(millis, 1_000_000L);
        logger = Logger.getLogger(config.getOrDefault("logger", "spp.slow"));
    }

    @Override
    public void handle(TechnicalInvocation event) {
        if (event.elapsedNanos() > thresholdNanos) {
            logger.warning("service=" + event.serviceName()
                + " phase=" + event.phase()
                + " elapsedMicros=" + event.elapsedNanos() / 1_000);
        }
    }
}
```

A public no-argument constructor is required. Registration calls configure; execution calls handle. Instances can receive concurrent calls, so do not store a request's start time or identity in shared fields. This example initializes threshold and logger once, and uses each event's data.

Put the class on the runtime classpath, then observe scenarios in APP:

```app
technical services { slowCall; }
intercept scenarios {
    after: slowCall;
    failure: slowCall;
}
```

Bind implementation and parameters in PHY:

```phy
phy {
    technical service slowCall {
        implementation: "example.technical.SlowCallObserver";
        config thresholdMillis = "200";
        config logger = "spp.slow";
    }
}
```

The same structure integrates metrics, traces and alerts; identity-based controls or throttling can choose before. Thread-pool isolation, cancellation and message transformation still need runtime or communication adapters, not observation alone.

## Interception Scope and Failure Meaning

**Scope.** `intercept services` matches only the services of the domain that declares it. When the shop calls the product domain, the shop's proxy call and the product provider's own service are two separate calls; to observe the provider's internals, configure interception in the product domain. Observers run in the order of the declarations and of the stage lists. The same service, stage and technical service matched twice is a compile error.

![Figure 27.1 — Interception is per domain: a cross-domain call is two calls](../en/figures/part-05-business-and-technology/27-interception-scope.svg)

*Figure 27.1 — Interception is per domain: a cross-domain call is two calls.*

**What a fault in an observer means.**

|Stage|If the technical service fails|
|---|---|
|`before`|The call does not run; this is the one stage that can block|
|`after`|The fault is recorded as a diagnostic; later observers still run; the business result stands|
|`failure`|The fault is attached to the original error without replacing it; later observers still run|

So a broken logger can never change a business result that already returned normally.

**Return is not commit.** `after` fires when a method returns. A quantum update can return before the outer transaction settles, and a scenario with several sequential transactions returns once, after all of them. There is no separate commit callback today. Whether something settled, and what recovery did, is read from the execution records.

Technical services are not registered as SPP atomics, avoiding recursion under all-service matching. Business completes activities; technical services surround calls with facilities.

## Throttling and Isolation Protect Resources

A slow external catalog can occupy connections and threads until other business suffers. Limits, deadlines and isolated pools reduce propagation.

Throttling limits admission rate, isolation separates resources, and circuit breaking pauses access to persistently failing dependencies. These improve handling but cannot interpret unavailable dependencies as missing goods or guarantee whole-business success.

Timeout ending page waiting does not stop background updates. Confirmation and execution status must cooperate with response-time policy.

## Degradation Must Preserve Meaning

Unavailable recommendations can be omitted and failed images replaced. Display adaptation can handle these.

Unavailable price sources cannot silently cause old-price settlement, nor payment faults mark orders paid. Agreements define optional output, acceptable cached facts and mandatory suspension. Technical methods honor business-approved outcomes.

Async notification is similar. Queues may carry notices, but an order-success promise cannot silently precede confirmed stock and funds. If business accepts now and processes later, SPP explicitly defines phases and contract states.

## Operating QService (S++ Enterprise)

A QService space coordinator offers a small operations surface next to its business endpoint:

|Path|Use|
|---|---|
|`GET /health/live`|The process is up|
|`GET /health/ready`|Enough spaces are serving to reach a decision; answers 503 otherwise, with the reason|
|`GET /metrics`|Prometheus metrics: space states, requests in flight, votes, log progress|
|`GET /admin/status`|The state of each space (normal, adjusting, dead) and of the space coordinator|
|`POST /admin/drain`|Stop taking new requests and wait for those in flight to finish|
|`POST /admin/resume`|Take requests again|

On a dedicated space coordinator, the metrics and admin paths need the same client authentication as business calls (mutual TLS and a bearer token). The `qsvc-admin` command calls them. A shared gateway, which serves several applications with their own tokens, is different: it registers only the health and readiness checks. Metrics and admin paths are not available to applications, and an application credential does not open `/admin/drain`. To restart a shared gateway, stop routing requests to it upstream, wait for the requests in flight to finish, then restart it. The generated Spring client cannot use a bearer-protected shared gateway; a Spring application uses a dedicated space coordinator. A planned restart of one dedicated space coordinator process looks like this:

```text
qsvc-admin --url https://qsvc-1:8443 <tls and token options> drain --timeout 60
# restart or upgrade the process
qsvc-admin --url https://qsvc-1:8443 <tls and token options> health
qsvc-admin --url https://qsvc-1:8443 <tls and token options> resume
```

`drain` returns once nothing is in flight; if the timeout passes first, it reports how many requests remain and the command exits with status 1. `health` exits with 0 only when the space coordinator is ready.

### Before restarting an embedded Ledger

In Spring QService, check the account database and the Ledger image together. An account row keeps the number of its position in the space. Empty spaces start numbering again at zero. An old account could then point to a new account's balance.

If the database already holds these numbers, the application refuses to start in either of the following cases.

- `QSERVICE_VOLATILE_ORDINALS` means the spaces would start empty. This happens with `memory` or with `ledger` and no `spp.qservice.file`.
- `QSERVICE_IMAGE_MISSING` means the configured image is missing or empty. Check the file setting or restore the matching image from backup.

In both cases, open intents or saved book members from the previous run can also block startup. Draining requests does not restore the image.

Use the group management endpoint on the separate admin port (`qservice.admin.port`) for space membership. It binds to the local address by default. The administrator signs membership changes locally. The space coordinator relays them.

To scale up a managed space group, start the replacement space on the larger machine. Use `qsvc-admin group op --key <admin-key> add-space <new-space-spec>`, with the group admin URL and token file. Use `qsvc-admin group status` to wait until the new space has finished joining and is serving. Then use `qsvc-admin group op --key <admin-key> remove-space <old-space-id>`. The space coordinator that relays the operation waits for its in-flight commands when switching to the new membership. Other space coordinators refresh their membership when they encounter the new epoch. The deployment configures the space group. The application PHY specifies how to reach QService.

## Conversion and Environment Adaptation

External systems name and format things their own way. Adapters translate their field names, date formats and number representations into the agreed facts. Example: a supplier's catalogue switches from XML with `prodNm` to JSON with `product_name`. Only the adapter changes; the Goods role still receives `name`. Date handling, serialization and compression can be shared by many adapters. Localized text comes from resources (next section).

Be careful with money. Currency conversion and rounding change business amounts; they are business rules in SPP, not formatting in an adapter.

PHY supplies each environment's endpoints, storage, caches and keys. Operators configure capabilities that exist; writing the name of an unimplemented option in PHY does not make it work.

## Localized Text: Identifiers in SPP, Words in Resources

Text shown to people is a technical concern. SPP produces facts and names; APP turns them into words in the reader's language after the scenario completes. A message is declared once with a name and placeholders, and the name is all the code refers to:

```app
i18n {
    defaultLocale "en-US";
    supportedLocales "en-US", "zh-CN";
    presentation "zh-CN" { number: "0.00"; date: "yyyyMMdd"; }
}

template LOAN_ISSUED = "Loan {account} disbursed: {amount}";

@parameter(path="loans", method="POST")
@payload(response="text=receipt.text")
{
    issueLoan;
    format receipt.text = LOAN_ISSUED(account: receipt.accountNumber, amount: receipt.amount);
}
```

PHY names the directory of resource files, `i18n { resources: "i18n"; }`, and each non-default language has one file there. `zh-CN.properties` holds:

```text
LOAN_ISSUED=贷款 {account} 已发放 {amount} 元
```

A request with `Accept-Language: zh-CN` for account A-42 and 1250.00 gets "贷款 A-42 已发放 1250.00 元"; any other request gets "Loan A-42 disbursed: 1250.00". The text in the declaration is the default. Enum labels are localized the same way, keyed by the enum and value name, and a `String` constant can serve as a message without placeholders: `format receipt.text = FORM_TITLE();`.

Every supported language must have every key with the same placeholders, or the build fails (`APP_I18N_MISSING_KEY` names the missing one). `spp-basic i18n extract --locale zh-CN --source src/main/spp` appends the missing keys, with the default text as a comment, and keeps existing translations. A test fixes the language with `locale "zh-CN";` before the request.

Text built by concatenating strings in a calculation cannot be translated, and the lint rule `SPP_DISPLAY_CONCAT` reports it. Join words in a template, not in business code.

## Verify Evolution

Every technical change needs a stated goal and tests that cover what it could break:

|Change|What its tests must cover|
|---|---|
|A new cache|Freshness and invalidation: does a changed price reach settlement?|
|A durable duplicate guard|Concurrent requests and a restart in the middle|
|A new transaction deployment|Commits, inverse transactions and unknown outcomes|
|A security change|Trusted identity and protection of every output, including logs|

Technical tests check the capability's own contract. The unchanged business tests check that calculations, qualifications and agreements still hold (Chapter 23). When both pass, the technical and the business reviews meet at the same requirements. Part VI now connects roles, services, scenarios and integration in the complete Petstore practice.


---

<a id="section-32"></a>

# Part VI — Complete Petstore Practice

The first five parts introduced the models, how services cooperate, the language, consistency and the separation of business from technology. This part applies all of them to one buyer's complete journey in the Petstore demo, through its models, scenarios, APP and PHY. The journey covers opening accounts at zero, funding a wallet, receiving stock, quotation, ordering, payment and shipping, and then cancellations, returns and failures.

The amounts and quantities are illustrative, so you can check every step by hand. Each snippet links to the real file. The text says clearly what the demo implements and has evidence for, and what is only proposed, such as caching, on-demand data loading and a full security and governance setup. Experiments and detailed arguments are in the appendices.

## A Code-Size Comparison with Java

The comparison below uses the recorded source baseline described in Appendix F7. Later expanded formatting and English/USD presentation change physical line counts; these historical figures are not counts of the current downloadable files.

The four-domain, 34-scenario example covers membership, goods, cart, orders, payment, fulfillment, returns and reservations. Its source generated the following Java:

|Content|Files|Code Lines|
|---|---:|---:|
|SPP business models, services and scenarios|63|999|
|Business enums|2|18|
|APP and PHY configuration|8|331|
|Maintained S++ source total|73|1,348|
|Tool-generated Java|962|100,151|

Counts exclude blank lines and comments but include brace-only lines. About one thousand business lines plus three hundred configuration lines expand into about one hundred thousand Java lines, including models, request/response types, interfaces, implementations and integration. Business specialists mainly maintain SPP; tools deterministically produce expanded models, calls and persistence.

Appendix F records the measured Petstore source and generated-code sizes. A comparable hand-written implementation was not measured.

## Connecting to the First Five Parts

|Practice|Principles Applied|
|---|---|
|Identify roles, contracts and responsibilities|Part I completeness and polymorphism; Part III models and services|
|Arrange queries, calculations, validations and saves|Part II dependencies and concurrency; Part III scenarios|
|Settle money/inventory and handle failure|Part I quantum services; Part IV transactions, conservation and recovery|
|Configure storage, requests, security, performance and deployment|Part III layers; Part IV guarantees; Part V technical capabilities|

For each chapter, ask four questions. Is the activity complete? Are the inputs of each step ready when it runs? Do settlement and storage agree? Do the technical choices honor the business rules?


---

<a id="section-33"></a>

# Chapter 28 — Identifying Roles, Behavior and Services from Requirements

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

![Figure 28.1 — Petstore: four domains, and the shop's roles played by other domains' entities](../en/figures/part-06-petstore/28-domains-and-roles.svg)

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

![Figure 28.2 — The payment scenario, step by step and by kind of service](../en/figures/part-06-petstore/28-payment-steps.svg)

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

To read the real code, start with the [requirements](../../demos/petstore/docs/implementation-path.md). Then open the [payment scenario](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp) and look up each service it calls. For every step, ask three questions: what facts does it use, what does it produce, and what must finish before it can start?

Then read the [APP file](../../demos/petstore/src/main/spp/petshop/petshop.app) and the [PHY file](../../demos/petstore/src/main/spp/petshop/petshop.phy). They hold storage, duplicate guards, transactions and resources. The source is split into folders by function (order, payment, returns and so on). The folders only organize files. They do not change which domain a model belongs to, and they do not decide which machine runs it.

The next chapter creates the participants and their resource sources, then follows one set of amounts and quantities.


---

<a id="section-34"></a>

# Chapter 29 — Opening at Zero, Funding and Stock Receipt

Before anyone can buy, three things must happen. Accounts and stock records are **opened**: they get an identity and start at zero. The buyer's wallet is **funded**. The shop **receives stock**. Opening creates identities only. Funding and stock receipt move value from a named source to a named destination.

## Opening Creates Identities, Not Value

A quantum property is a balance that can change only by a transfer from one property to another (Part I, Chapter 5). In the Petstore these are the buyer's wallet, the merchant's cash, the settlement source, and four stock figures per goods item: available, reserved, sold and the supply source.

When a buyer registers or a goods item is listed, each of these properties starts at zero. Opening is not a transfer. It writes no non-zero entry to the transaction journal, because no value moved. There is one more rule: if the opening request is sent again, for example after a timeout, it must not reset a wallet that has been funded in the meantime. A retry of “open” must never act as “set to zero”.

The business source only says which identities exist. Technology prepares the records and the storage addresses of the quantum properties. When ordinary records and quantum balances live in different stores, the runtime confirms the zero creation with a durable task and recovers it if a step fails, so each scenario does not need its own database retry. Part IV, Chapter 18, and Part V, Chapter 26, explain this lifecycle.

After opening but before funding, the buyer exists with a zero balance. That is a valid state you can query and explain: “registered, nothing paid in yet”.

## Funding Moves a Conserved Pair

Funding 500 USD increases `buyer.wallet` by 500 and decreases `settlementAccount.balance` by 500. Both start at zero, so the results are 500 and −500. The sum is still zero. This is conservation: money moved, nothing was created.

![Figure 29.1 — Funding and stock receipt each move a conserved pair](../en/figures/part-06-petstore/29-conserved-pairs.svg)

*Figure 29.1 — Funding and stock receipt each move a conserved pair.*

Why may the settlement source go negative? Inside the demo, it stands for “money that came from outside the shop”, such as a card payment. A negative balance there means “the shop owes this amount to the outside world”, which is exactly what happened. In a real integration, the funding source, the incoming payment and the settlement must be confirmed before this transfer. The negative source does not allow anyone to create wallet money for free.

The [funding source](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-fundShopWallet.spp) contains the transfer:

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

The [receipt scenario](../../demos/petstore/src/main/spp/petshop/catalogue/petshop-scene-receiveShopStock.spp) checks the goods and the quantity, prepares the stock line and supply, loads both in parallel and calls `receiveInventory`. The shop declares only the signature of `receiveInventory`; the transfer itself lives in the [inventory domain](../../demos/petstore/src/main/spp/inventory/inventory.spp), which owns stock:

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

<a id="section-35"></a>

# Chapter 30 — Quotation, Ordering, Payment and Shipping

The buyer now has 500 USD in the wallet, and ten units are available. As a VIP, the buyer orders two units at 60 USD each. This chapter follows four stages: quotation, ordering, payment and shipping. Each stage has its own condition for being complete.

## Quotation Produces Candidate Terms

The quotation for this order is:

- subtotal: 2 × 60 = 120;
- VIP discount of 10%: 12;
- after discount: 108, which reaches the free-shipping threshold of 100, so shipping is 0;
- total: 108.

The rule is in the [calculations file](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp). The discount and shipping part reads:

```spp
    shopOrder.discount = 0;
    if (buyer.tier == MemberTier.VIP) {
        shopOrder.discount = (shopOrder.subtotal * 0.1).roundHalfUp(2);
    }
    shopOrder.shipping = 8;
    if (shopOrder.subtotal - shopOrder.discount >= 100) {
        shopOrder.shipping = 0;
    }
    shopOrder.total = (shopOrder.subtotal - shopOrder.discount + shopOrder.shipping).roundHalfUp(2);
```

A quotation is a **candidate**. It is computed from the prices, quantities and tier that were just queried, and nothing is stored or settled yet. Each order line keeps the name, quantity, unit price and amount. The order keeps the discount, shipping and total. The price of a product is an ordinary descriptive fact, not a quantum property: it is never transferred, so it does not need conservation.

If the shop changes the price tomorrow, existing orders keep the old price. The business requires the agreed terms to be kept. The APP snapshot setting (Chapter 32) is how the system saves and reads them.

## Ordering Links the Terms to a Stock Reservation

The [order scenario](../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp) runs in four phases. Each phase needs the results of the one before:

1. Prepare the product selection. Load the buyer and the catalog at the same time.
2. Find the buyer's cart, check it and calculate the quotation.
3. Work out which stock lines the order needs, load them, and check that enough is available. Prepare the changes to the order and the cart.
4. Inside one transaction, save the order lines, the order, the cart and the receipt, and reserve the stock.

The two lookups in phase 1 do not depend on each other, so they run in parallel. The stock lookup in phase 3 cannot join them. It needs to know which goods are in the order, and that is only known after the quotation in phase 2.

![Figure 30.1 — Placing an order: four phases, each waiting for the one before](../en/figures/part-06-petstore/30-order-phases.svg)

*Figure 30.1 — Placing an order: four phases, each waiting for the one before.*

The reservation moves two units from available to reserved. The stock figures become 8 / 2 / 0 (available / reserved / sold). The supply source stays at −10, and the four figures still sum to zero.

The check in phase 3 reads availability before the transaction. That check gives a clear rejection message, but it cannot stop a competing order that arrives a moment later. This is why the reservation also carries bounds: `stockLines.available: [0, null]` makes the transfer fail if available stock would fall below zero at the moment it runs.

Inside the transaction, the compiler orders the work by what each step needs. Quantum transfers can run first, because nothing they use is produced by the saves. `preparePurchaseReceipt` is a calculation inside the transaction. It runs before `insertReceipt`, which saves its result. So not every statement in a transaction runs at once: a save waits for the calculation that prepares its data. The built-in saves never compute anything themselves.

## Payment States the Amount and the Parties

Payment works from the saved order. It does not reread the cart and it does not recompute the discount. It checks that this buyer owns the order and that the order can be paid, prepares the amount of 108 and the receipt, then transfers and saves. The checks are:

```spp
atomic check checkPaymentEligibility(Buyer, ShopOrder) {
    require(shopOrder.status == OrderStatus.UNPAID, RejectionCode.ORDER_NOT_PAYABLE);
    require(buyer.wallet >= shopOrder.total, RejectionCode.INSUFFICIENT_FUNDS);
}
```

The second `require` gives the buyer a clear “insufficient funds” message. The bound on the wallet at settlement still protects against a payment that changed the wallet in between.

The settlement part of the [payment scenario](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp):

```spp
transaction {
    transaction REQUIRED {
        payOrderFunds bounds {
            buyer.wallet: [0, null]; merchant.cash: [0, null];
        };
    }
    updateShopOrder;
    insertReceipt(paymentAgreement.receipt);
}
```

The wallet goes from 500 to 392, and the merchant receives 108. The quantum update moves the money with conservation. The ordinary updates save the paid status and the receipt. All their inputs are ready before the transaction starts, so with a suitable configuration the two saves can run in parallel.

The inner `transaction REQUIRED` does not start a separate commit. `REQUIRED` means “join the transaction that is already open”. The funds and the saves therefore belong to one logical transaction. Whether that becomes one physical database commit, or a sequence of phases with recovery, is decided by APP and PHY. If wallets and orders are in two different databases, the SPP text alone does not make them share one database transaction. Chapter 32 shows both deployments.

## Shipping Moves Another Inventory Pair

The [shipping scenario](../../demos/petstore/src/main/spp/petshop/fulfillment/petshop-scene-shipShopOrder.spp) loads the buyer and the order, works out the stock lines, checks that the order is paid and that two units are reserved, then prepares the shipment agreement and receipt.

The transfer moves two units from reserved to sold. The stock figures become 8 / 0 / 2. Ordinary saves store the shipping status, the tracking number and the receipt.

Payment and shipping both use conservation, but for different things. Payment conserves money between wallet and merchant. Shipping conserves units between reserved and sold. Each has its own completion condition.

## Check Each Stage

|Stage|Wallet|Merchant Change|Available / Reserved / Sold|Ordinary Facts|
|---|---:|---:|---|---|
|Ordered|500|0|8 / 2 / 0|Lines, total 108, unpaid|
|Paid|392|+108|8 / 2 / 0|Paid status, receipt|
|Shipped|392|+108|8 / 0 / 2|Shipping status, tracking, receipt|

![Figure 30.2 — Where money and units sit at each stage of the journey](../en/figures/part-06-petstore/30-value-flow.svg)

*Figure 30.2 — Where money and units sit at each stage of the journey.*

These are the expected results for the illustrative numbers. Running the demo and comparing is what proves them. One case needs care: if the payment request times out, the result is **unknown**. The page must not show it as failed or as successful. APP first confirms what really happened to the transfer and the saves. The next chapter separates this kind of technical recovery from new business activities such as refunds.


---

<a id="section-36"></a>

# Chapter 31 — Cancellation, Returns, Reservations and Failure Handling

This chapter covers what happens after, or instead of, a normal purchase. Two very different things can look alike here:

- **Cancellation and return are new business activities.** The buyer asks for something, the shop decides, and the result is recorded with its own contract and receipt.
- **Automatic recovery is technical.** It undoes an activity that failed while it was running, so that the failed attempt leaves no partial effect (Chapter 21).

Keeping these apart is the main lesson of the chapter.

## Start from the Facts Already Established

The rows below are alternatives. Each one starts from a different state of the same kind of order; they are not steps of one order.

|Starting Point|Activity|Money|Inventory|
|---|---|---|---|
|Ordered, unpaid|Cancel the unpaid order|None|Two reserved units become available|
|Paid, not shipped|Cancel the paid order|Refund 108|Two reserved units become available|
|Delivered, return allowed|Request a return|None|None; the request and reason are recorded|
|Request meets the approval rules|Approve the return|Refund the agreed amount|The returned sold units become available|

![Figure 31.1 — After an order: cancellations and returns are new activities](../en/figures/part-06-petstore/31-after-the-order.svg)

*Figure 31.1 — After an order: cancellations and returns are new activities.*

A [return request](../../demos/petstore/src/main/spp/petshop/returns/petshop-scene-requestShopReturn.spp) needs the buyer, the original order and the request. The [approval](../../demos/petstore/src/main/spp/petshop/returns/petshop-scene-approveShopReturn.spp) also moves funds and stock. Some shops refund only after the goods arrive back at the warehouse. Such a policy needs that fact (“goods received”) and its own eligibility check. The demo's rules are an example, not a universal policy.

Always use the confirmed amounts and quantities of the original order. Never restore an old snapshot of the wallet or the stock. Other business may have happened since, and a snapshot would erase it.

## Business Refund Versus Automatic Undo

Compare two situations with the same 108 USD payment.

**Situation 1: the payment succeeded, and the buyer cancels the next day.** This is a refund. It is new business. It needs its own eligibility rule (for example, “not yet shipped”), its own contract (`PaidCancellationAgreement`) and its own receipt. The refund amount is computed by a calculation, here the order total, and then moved back by a quantum update with the arrow reversed: `merchant.cash -> buyer.wallet`.

**Situation 2: the payment failed while it was running.** Suppose the wallet debit ran and saving the order then failed. In one uncommitted LOCAL transaction the database rolls back both operations. In split storage a transfer may already have settled. Recovery then attempts a reverse transfer for the committed amount. A successful reversal preserves later wallet activity.

![Figure 31.2 — The same 108 USD: a business refund versus an automatic reversal](../en/figures/part-06-petstore/31-refund-versus-reversal.svg)

*Figure 31.2 — The same 108 USD: a business refund versus an automatic reversal.*

For ordinary (non-quantum) saves, Part IV, Chapter 21, describes undo that protects later versions of a record. Be careful about what is implemented today. Simple save logic is not proof that every deployment can already undo ordinary saves automatically and safely. The compensation capability must exist in the configured backend.

Suppose the funds settle in the quantum store, but the order save in another database fails. APP then recovers the phases that had already committed. Only when recovery is fully confirmed may the result be reported as reversed. If recovery is only partial, the state remains “pending recovery”. SPP code never asks a remote system for results or retries database calls itself; that is the job of APP and the runtime.

## Reservation Deliberately Keeps the Request

The [reservation scenario](../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp) has two transactions on purpose:

1. The first saves the reservation request and its number. From now on the buyer can look it up.
2. The second reserves the stock and confirms the reservation.

The second transaction can fail when other buyers take the stock first. The saved request survives that failure. Once recovery is confirmed, the buyer can see “your reservation number R-17 was rejected: insufficient stock” instead of an error page.

Example: ten units are available and the buyer asks for eleven. The quantum bound on `available` rejects the transfer. The runtime rolls back the second transaction. Once the rollback is confirmed, the scenario records the rejection and keeps the reservation number for later queries.

The second transaction and its failure handler:

```spp
transaction {
    reserveRequestedInventory bounds {
        stockLines.available: [0, null];
        stockLines.reserved: [0, null];
    };
    confirmPetReservation; updatePetReservationAgreement;
} fail {
    if (ResultInfo.failure.recoveryStatus == "ROLLED_BACK" ||
        ResultInfo.failure.recoveryStatus == "REVERSED") {
        findStockLine; identify(stockLines);
        rejectPetReservation;
        transaction { updatePetReservationAgreement; }
    }
}
```

`fail { ... }` runs when the transaction fails. `ResultInfo` is a participant the runtime fills in for every scenario run. It describes this execution, including `failure.recoveryStatus`, which says what the runtime did about the failure. The handler acts only when the status is `ROLLED_BACK` (nothing was committed) or `REVERSED` (committed transfers were reversed). In both cases it is certain that no stock is held.

The handler then reads the stock again and picks a reason. The [model and calculation](../../demos/petstore/src/main/spp/petshop/reservation/petshop-35-reservation.spp) define the choice:

```spp
atomic calculate rejectPetReservation(StockLine[], PetReservationAgreement) {
    petReservationAgreement.status = ReservationStatus.REJECTED;
    petReservationAgreement.rejectionReason = ReservationRejectionReason.RESERVATION_NOT_COMPLETED;
    for (StockLine item : stockLines) {
        if (item.goods.sku == petReservationAgreement.goods.sku
            && item.available < petReservationAgreement.quantity) {
            petReservationAgreement.rejectionReason = ReservationRejectionReason.INSUFFICIENT_STOCK;
        }
    }
}
```

If current stock is too low, the reason is “insufficient stock”. Otherwise the reservation failed for another reason, for example a competing reservation that is not finished yet, and the reason is the more general “reservation not completed”. The business code never catches a database exception. It handles an accepted request after the runtime has confirmed the recovery.

## Three Different Failure Paths

|Situation|Facts|Handling|
|---|---|---|
|Invalid quantity (for example, zero)|Nothing settled|A check rejects it before the stock transaction|
|Reservation fails; recovery confirmed|Request kept, reservation undone|`fail` saves the business rejection and the reason|
|Reservation or recovery outcome unknown|Resource changes not confirmed|APP confirms and recovers; no rejection is recorded yet|

The runtime writes `recoveryStatus` before calling `fail`. It can call the handler even when the status is `RECOVERY_REQUIRED`. The guard above then skips the stock check and the save. The request stays on file while APP checks the outcome. A timeout alone gives no reason to reject the reservation or try it again. The runtime sets `Handled` to true only after recovery is confirmed and the handler finishes.

If saving the rejection also fails, do not pretend it was saved. Keep the evidence and let confirmation continue. Two different things are being recorded: `ResultInfo` describes this one execution, while the stored status and reason describe the reservation request itself.

## Test Completion by Injecting Faults

Test three faults on purpose:

- **Insufficient stock.** Check the stock figures, the request status and the reason.
- **An ordinary save fails after the quantum transfer.** Check the same three things, and that the transfer was reversed.
- **Unknown outcome.** Check that recovery records exist and that the reservation was not attempted a second time.

See the [failure evidence](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/reservation-failure-handling.md). Tests in a single local database (LOCAL mode) do not prove every recovery path across real domains and processes. The next chapter checks the resources and the evidence together.


---

<a id="section-37"></a>

# Chapter 32 — Technical Configuration, Deployment and Integrated Verification

Chapters 29–31 described the business. This chapter checks it against the technical side: the APP and PHY configuration, the two deployments of the demo, and the stored results. It also marks clearly which technical capabilities exist in the demo today and which are only proposed.

## Put the Layers Together

|Layer|Payment Content|Files|
|---|---|---|
|SPP|Eligibility, amount, transfer, order and receipt|Scenario, models, calculations and checks|
|APP|Storage mapping, duplicate guards, bindings, transactions and environments|petshop.app|
|PHY|Database, quantum storage, routing, timeouts and adapters|petshop.phy|

Each group of people reviews its own layer. Business experts review the parties, the amount, the eligibility rules and the failure handling. Developers review storage and calls. Operators review resources. AI tools can help each group. Nobody needs to read all the generated Java and drivers to understand payment. Runtime tests are still needed to prove that the configured guarantees hold.

The snippets below come from the [APP](../../demos/petstore/src/main/spp/petshop/petshop.app) and [PHY](../../demos/petstore/src/main/spp/petshop/petshop.phy) files.

## Keep Agreed Facts Through Mapping

Chapter 28 required an order line to keep the name and price the buyer agreed to. This is the APP table mapping for order lines:

```app
table SHOP_ORDER_LINES(OrderLine) {
    primarykey(OrderLine.lineNumber);
    auto OrderLine.lineNumber prefix "ORDER-LINE";
    foreignkey(OrderLine.goods) references Goods;
    snapshot(OrderLine.name, OrderLine.unitPrice);
}
```

Line by line: `primarykey` names the key column; `auto ... prefix` generates line numbers that start with `ORDER-LINE`; `foreignkey` links the line to its goods; `snapshot` stores the name and unit price in the line's own row. The goods table, by contrast, maps the name with `current(Goods.name)`, which always reads the live value.

To test it: save an order, then change the product's name and selling price, then read both the goods and the old order. The goods show the new values; the old order still shows the old name and price. This one test checks the mapping rules of Part III and the ownership rules of Part IV together.

## Protect Against Repeated Requests

A payment request can arrive twice. The buyer may click twice, or a network client may resend a request after a timeout even though the first one succeeded. Charging twice would be a serious error. The APP file guards against this at two levels.

The global rule keeps a record of every processed request:

```app
requests { idempotency retention 3 days; duplicateWindow 5 seconds; }
```

The APP requests three days of retention for remote updates. Check which provider claims these requests and whether it can replay a saved reply during that period. The five-second `duplicateWindow` guards against repeated actions such as double clicks.

The payment entry adds a business identity for duplicates:

```app
duplicate key(Buyer.membershipNumber, ShopOrder.orderNumber)
    facts(ShopOrder.orderNumber) payShopOrder;
```

This says: two `payShopOrder` requests with the same membership number and order number are the same payment. PHY stores the records with `config requestIdempotencyAdapter = "jdbc";`, that is, in a database, so they survive a restart.

The guard does not replace the business rules. `checkPaymentEligibility` still rejects an order that is already paid.

What to verify:

- Repeated clicks produce one payment, not two.
- With a replay provider enabled, resend within the retention window using the same caller, serial, target and input. Verify the original result and a single payment.
- With the same provider, change the amount under the same identity and verify a conflict. Test a local business key separately (Chapter 26).

Calls inside one process (LOCAL calls) do not pass through remote request registration, so they cannot replace tests of the remote path. The [protocol reference](../references/app-call-idempotency-and-duplicate-guard.md) gives the details. Also check that the records are in a durable data source and survive a restart. When the three-day retention ends, an old request whose outcome is still unknown must not suddenly be treated as a new payment. Unresolved recovery needs its own explicit handling.

## Compare Single-Process and Split Deployment

The demo has two environments, both built from the same SPP.

The **develop** environment runs all four domains in one process:

```app
transactions {
    mode: LOCAL;
    resource: shopRecordsResource;
    ordinaryUpdates: PARALLEL;
}
```

`mode: LOCAL` means one local database transaction covers ordinary records and quantum balances. `ordinaryUpdates: PARALLEL` lets independent saves whose inputs are ready run at the same time. Steps whose inputs are not ready still wait, as the scenario's order requires.

The **testing** environment splits the system. Customer and product each run in their own process; inventory and shop share a third. Ordinary records and quantum balances are in separate databases. PHY supplies the network routes and timeouts. APP chooses one unified quantum store and the recovery method for ordinary records.

![Figure 32.1 — The same Petstore SPP in two environments](../en/figures/part-06-petstore/32-develop-versus-testing.svg)

*Figure 32.1 — The same Petstore SPP in two environments.*

The domains are the same in both environments; only the paths and resources change. This has a consequence for failures. In develop, a failed save rolls back everything in the one database. In testing, a LOCAL rollback no longer covers both stores. If the quantum transfer commits first and an ordinary save then fails, the system must confirm each phase and recover. The answer is not to relax the consistency rules.

Appendix F holds the evidence for web flows, restarts with conservation checks and failures. These recorded runs cover specific paths. They are not a proof against every fault and they are not a performance benchmark.

## Query Performance: Proposed Methods, Not Yet in This Example

Part V, Chapter 24, describes two ways to make reads cheaper. Neither is implemented as a general feature in this example; this section shows how they would apply.

- **Caching.** Browsing goods could cache names, descriptions and other display facts, because they change rarely.
- **Reading only what is used.** The compiler knows which fields each step reads. A quotation needs only price and eligibility facts; a product list needs only display facts. Loading the complete object graph for each is waste.

Order pages are a concrete case. The order list needs the number, status and total of each order. The order detail page also needs the lines. Measure on-demand reads and the response sizes for each page separately. Never save a partly loaded object as if it were complete: the fields that were not loaded would be overwritten with defaults.

To build either method properly you need cache keys, invalidation, permission checks and a rule for saving objects with unloaded fields. Fewer queries in the scenario text is not enough.

Caches can also show wallet balances and stock levels on screen, but they never replace the bounds at payment or reservation time. A page that says “2 in stock” cannot promise that a purchase of two will succeed.

## Logging Through Technical Services

Logging is already implemented in the example, without a single logging call in SPP. The [technical APP file](../../demos/petstore/src/main/spp/petshop/technical-services.app) attaches the trace hook to every shop scenario and three named atomic services:

```app
technical services {
    invocationTrace;
}

intercept scenarios {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}

intercept findBuyer, rejectPetReservation, insertPetReservationAgreement {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}
```

The [technical PHY file](../../demos/petstore/src/main/spp/petshop/technical-services.phy) supplies a generic Java logger for `invocationTrace`. For each matched call it records entry, normal return or a propagated technical failure.

Business reviewers look at payment, status and rejection reasons. Technical reviewers look at these events. Note one detail: a reservation whose `fail` handler recorded a rejection returns normally, so the log shows an `after` event even though the reservation failed as business. The logs record which service ran and how it ended, not the customer's or the order's contents.

To write a custom Java hook and bind it through APP and PHY, see [the slow-call observer in Chapter 27](#add-a-slow-call-observer-in-java).

## Security and Governance: Work Still Needed for Production

The testing environment protects calls between domains with a shared token. That is not a complete system for authentication, authorization and data protection. A production deployment would add:

|Capability|Where|What to Verify|
|---|---|---|
|Authentication and access control|Web pages and domain entry points|The caller is trusted; one buyer cannot act as another|
|Encryption and masking|Network transfer, addresses, logs and output|No sensitive data reaches unauthorized readers|
|Content fingerprints|Request registration|A changed request under the same identity is detected|
|Tracing and metrics|Queries, settlement, saves and recovery|Delays can be located; the result of each phase is known|
|Throttling, isolation and circuit breakers|Browse and update entry points; remote resources|Faults stay contained, while accepted updates are still confirmed|

These are design tasks, not a claim that they all exist. A content fingerprint and an ownership check do not authenticate the caller (Part V, Chapter 25).

Some features may degrade under load, such as recommendations or images. Payment may not: after a timeout it must never falsely report success or rejection. To find out what happened, correlate the original request, the transfer journal, the ordinary saves and the recovery records. SPP code does not catch network errors itself.

## Produce an Integrated Record

Bring everything together in one test record:

1. Check the number tables of Chapters 29 and 30.
2. Run the cancellation, return and reservation branches of Chapter 31.
3. Verify states, receipts, conservation sums, duplicate requests, stale versions, insufficient stock and unknown outcomes.

If you compare performance, keep the comparison narrow. For example, compare serial with parallel independent queries, with the same business and the same resources. Record time per request, how much the branches overlapped, throughput, errors and resource use. Compare caching or field selection separately, and only once they are implemented. Appendix C describes the method.

Record the source version, the APP strategy, the PHY resources and what the tests covered. The practice is complete when three things hold together: the business is correct, the configuration is honored, and the deployed results can be confirmed.


---

<a id="section-38"></a>

# Part VII — Advanced Cases and Architectural Methods

This part moves from the Petstore to harder material.

- Chapter 33 applies the method to bank deposits, where repayment allocation, interest and reversal make the rules complex.
- Chapter 34 explains how to migrate an existing system, first object-oriented code and then legacy languages such as COBOL.
- Chapter 35 separates three questions: what role-oriented modeling can express, what this service architecture is designed for, and what the current language implements. A hash table shows how simple concepts compose into a complex algorithm. The chapter ends with a review checklist.
- Chapters 36–38 report conversions of three public systems: AWS CardDemo, IBM GENAPP and, partially, S++ Exchange (rebuilt from the open-source OPEX exchange).
- Chapter 39 checks the project's claims against scenarios from those cases.

Together, the cases give reusable methods for identifying participants and behavior, assigning ownership and collecting execution evidence.


---

<a id="section-39"></a>

# Chapter 33 — Bank Deposits, Repayment Allocation and Reversal

The Petstore showed the method on a simple shop. The bank deposit case tests it on harder rules: who may deposit (admission), who must approve (authorization), how a deposit pays off debts (repayment allocation), interest, accounting entries and reversal.

This chapter uses the repository's [bank deposit case study](../../demos/bank-deposit/README.md). All business logic is written in SPP, APP and PHY; the tools generate the production Java code. The tests only prepare inputs, call the generated services, check the outcomes and inject technical faults. The business rules and the demo configuration come from different sources, and the case does not claim to cover every policy of the original bank system.

## Two Cores in a Bank: the Ledger Core and the Service Core

A bank core system does two different jobs, and S++ separates them.

- The **ledger core** holds balances and applies every movement of value. It is made of quantum positions and quantum transfers, backed by the standard quantum store or by QService. It has one task: keep conservation and the bounds right, quickly. It knows only numbers. Currencies, exchange rates and the rule that a transfer stays within one currency belong to the service core; each currency of an account is a separate position in the ledger core.
- The **service core** holds everything else: customers, product terms, the contract life cycle, interest and fee calculation, rule checks and queries. Its services correspond to the service domains of a bank architecture such as BIAN. Because they only read facts and write ordinary records, they can run in parallel and scale out.

A deposit or a repayment is a scenario in the service core that ends in one quantum update on the ledger core. The chapters on quantum execution (Chapter 20) describe the ledger core; this chapter's rules about admission, authorization and allocation live in the service core.

## Facts That Look Alike but Mean Different Things

Many facts take part in a deposit: accounts, debts, product policies, the business date, authorization evidence, funding sources, processing plans and original transactions. Several of them are amounts:

- the **account balance**: money the customer has;
- the **interest-bearing amount**: the part of the balance that earns interest;
- **interest owed** and **principal owed**: what the customer owes the bank on an overdraft;
- **overdraft exposure**: how much credit the bank has extended.

They are all numbers in the same currency, but they answer different questions. Putting them into one field would make the rules impossible to check.

Different layers of the bank can also have different rules for the same amount. The front office may refuse a cash deposit of zero. The core calculation may still need to handle a zero amount on its repayment path. A rule in one layer is not a reason to delete a path in another. Service contracts must keep these differences between callers.

The case is organized into capability folders: accounts, eligibility, calculations, fees, accruals, postings, deposits and reversals. Each scenario has its own file and calls its queries, checks, calculations and updates directly. No single umbrella scenario hides all the steps. The [source guide](../../demos/bank-deposit/docs/language-tour.md) lists the capabilities.

## Repayment Allocation and Where the Money Actually Goes

When a customer with an overdraft deposits cash, the deposit first pays off what the customer owes. Calculations split the deposit into explicit components: how much pays overdraft interest, how much pays collection interest (interest charged on overdue amounts), how much pays overdraft principal, and how much is left to add to the customer's interest-bearing balance. The scenario then applies the account changes and the accounting entries (postings). Eligibility and authorization checks are visible in the scenario; APP and PHY connect the queries and the storage.

The transfers are in one quantum update, `settleCashDeposit`:

```spp
quantum update settleCashDeposit(
    DepositAccount,
    CashSettlementAccount,
    InterestIncomeAccount,
    CollectionInterestIncomeAccount,
    CashDepositAgreement
) {
    if (cashDepositAgreement.interestBaseDelta >= 0) {
        cashSettlementAccount.balance -> depositAccount.interestBase : cashDepositAgreement.interestBaseDelta;
    } else {
        depositAccount.interestBase -> cashSettlementAccount.balance : -cashDepositAgreement.interestBaseDelta;
    }
    cashSettlementAccount.balance -> depositAccount.overdraftInterest : cashDepositAgreement.interestPaid;
    cashSettlementAccount.balance -> depositAccount.collectionInterest : cashDepositAgreement.collectionPaid;
    cashSettlementAccount.balance -> depositAccount.overdraftPrincipal : cashDepositAgreement.principalPaid;
}
```

The amounts owed are stored as negative quantum balances on the customer's account: an overdraft interest debt of 10 is `overdraftInterest = −10`. Paying it is a transfer from the cash settlement account into that position, which brings it back towards zero. The scenario's bounds make sure a payment never overshoots: `depositAccount.overdraftInterest: [null, 0]` means the debt position may never rise above zero, so the bank can never end up owing the customer through a debt field.

Take a cash deposit of 100 US dollars by a customer who owes 10 US dollars of overdraft interest. The calculation assigns 10 to interest and 90 to the interest-bearing balance. The transfers give:

```text
Cash settlement account          −100
Customer interest-bearing balance  +90
Customer overdraft interest owed   +10   (from −10 to 0: the debt is paid)
Total movement                       0
```

The cash arrived, and every unit of it went somewhere visible: 90 to the customer's balance and 10 to paying off the debt. Nothing was created or lost, and the debt is not counted twice, because paying the debt is the transfer itself.

![Figure 33.1 — A 100 USD cash deposit pays the debt first, then the balance](../en/figures/part-07-advanced-cases/33-deposit-allocation.svg)

*Figure 33.1 — A 100 USD cash deposit pays the debt first, then the balance.*

Recognising the 10 as the bank's interest income is a separate accounting step. This transfer does not do it. The deposit contract records the amounts paid and the internal accounts involved, and the postings provide the accounting evidence for the income.

Components need enough precision. If interest is computed to three decimal places by the agreed business formula, the database columns must not silently cut it to two. Any rounding must be a written business rule. Demo parameters must also be kept apart from rules traced to original sources.

## Prepare with Queries and Calculations, Then Settle in the Transaction

The [cash-deposit scenario](../../demos/bank-deposit/src/main/spp/bankdeposit/deposit/bankdeposit-scene-depositCash.spp) first loads, in parallel, the customer account, its eligibility, the internal counterparty accounts and the accrual facts. It then checks ownership, eligibility and authorization, and calculates fees, repayment components, postings and accruals. Updates that must succeed or fail together are placed inside one explicit `transaction`.

Opening an account creates only zero balances; a cash deposit creates real movements. The cash settlement account and the bank's internal accounts that the contract refers to must also be opened before the first deposit.

Inside the transaction, quantum settlement comes first. Further calculations then prepare accrual and processing facts for the ordinary saves, which store the account details, the deposit contract and the postings. These calculations depend on each other, and the serial order of the scenario keeps those dependencies. Ordinary saves that may run in parallel still wait for the facts they need. The scenario states the complete business boundary; APP and PHY implement it on the real resources.

## Authorization Checks and Resuming After Approval

A large deposit may need a supervisor's approval. “Pending authorization” is a business outcome, not a technical error. The current case checks eligibility and decides whether authorization is required. It does not yet store pending requests, choose which domain handles authorization, or resume a request in another process.

A complete resumption flow would work like this: when the approval arrives, read the account again, check eligibility again (it may have changed while waiting), then run the deposit against the current facts. The existing checks are not yet that complete workflow. The case's [known issues](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/known-issues-latest.md) record this gap.

## Reversal Driven by the Original Transaction

A reversal cancels an earlier deposit, for example one entered by mistake. The [cash-reversal scenario](../../demos/bank-deposit/src/main/spp/bankdeposit/reversal/bankdeposit-scene-reverseCash.spp) loads the original contract, the postings it produced and the current account facts. It checks who owned the original, which internal accounts the original contract recorded, whether reversal is allowed, and the posting evidence. It then derives the reverse movements from the components that were actually settled. If policies or the loan status changed since, the original amount must not be allocated again under the new rules.

Example: 100 US dollars is deposited, and later another 5 US dollars arrives. Reversing the first deposit must keep the later 5. It must not reset the account to its old snapshot. In the same way, the original contract records the fee and the internal accounts. The reversal uses those, not today's rates or today's account routing.

The contract keeps a snapshot of the postings that were settled. Before reversing, the system compares the actual postings with that snapshot. If an account, an amount or a record has been damaged, the reversal is rejected with a clear reason. Totals that happen to balance are not enough to proceed. Reversals on a later business day, accruals and current eligibility have their own checks and calculations.

A separate [read-only reversal preview](../../demos/bank-deposit/src/main/spp/bankdeposit/reversal/bankdeposit-scene-previewCashReversal.spp) runs the same queries, checks and candidate calculations, but settles and stores nothing. It may show eight candidate posting lines; no accounting fact has changed. The real reversal checks the current facts again.

## The Same Failure Under Two Deployments

The case runs in two environments, as the Petstore does (Chapter 32).

In **develop**, all updates share one local database transaction. If saving the reversal postings fails, the quantum and ordinary changes roll back together. The original deposit stays unreversed, and the reversal can be retried once the outcome is confirmed.

In **testing**, quantum balances and ordinary records are in separate stores. The ordinary saves are run as a **Saga**: a sequence of separately committed steps, where a failure is handled by undoing the steps already done. After quantum settlement, some ordinary steps may already have committed. If a later posting save fails, the runtime can reverse the quantum funds, but ordinary facts that were already committed may remain. The case reports this honestly as `RECOVERY_REQUIRED` with `handled=false`. Getting the money back is not proof that the whole business activity was undone.

This is the implementation boundary discussed in Part IV, Chapter 21. The architecture allows automatic, version-guarded undo of ordinary updates, but not every repository and deployment supports it yet. The case's `fail` block saves a failure-disposition record. It records “this transaction moved no money” only after the system confirms `ROLLED_BACK` or `REVERSED`. A reconciliation record cannot replace real recovery.

The disposition record keeps the contract and the system failure information as they were at that moment. Later queries must still show the original cause, phase and recovery status, not current balances or links that changed since. If saving this record also fails, the original failure and the real recovery state must still be available.

## From Web Operations to Verification Evidence

The [Chinese-language deposit workbench](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/web-workbench.md) supports opening accounts, cash deposits, reversal previews, real reversals and accounting queries. The page only submits participants and shows results; it does not compute fees or repayment allocation itself. When the connection is lost, the page shows the outcome as unconfirmed. It does not resend the update automatically, and it does not present the entered balances or candidate postings as settled facts.

Verification covers real JDBC storage, rule test vectors, failures in both environments, concurrent contention, duplicate requests, restarts of independent processes and browser flows. See the [latest verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) and Appendix F for configurations, batches and limits. Three items remain open and are documented in the [completion audit](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/completion-audit.md): Saga recovery of ordinary saves, complete authorization resumption, and automatic resolution of unknown settlement outcomes.

Complex business becomes manageable when rules, facts, processing plans, settlement and recovery are each written down separately and then connected through scenarios. The existing evidence supports the paths it tested. Running the original COBOL program and results confirmed by a bank are stronger, separate levels of evidence. Test counts alone cannot prove business equivalence.


---

<a id="section-40"></a>

# Chapter 34 — Migrating an Existing System: Object-Oriented and Legacy Code

Do not migrate a whole system at once. Migrate one complete activity at a time, one you can verify, and start from the result it promises. The first half of this chapter applies this to an object-oriented system, such as a Java application. The second half applies it to legacy-language systems such as COBOL, which have no classes to start from.

## Choose a Business Line You Can Verify

Pick an activity with clear inputs, durable results and known failure rules, such as wallet funding or order payment. Collect the cases the old system already handles: the normal case, rejections, duplicate requests and two requests competing for the same balance. These cases become your acceptance tests. The existing databases and interfaces can stay in place as technical infrastructure.

Each migration unit needs a definition of “done”. If you move only the discount formula but the old system still settles the payment, you have migrated a calculation, not the payment. Say so in your progress reports.

## Find the Roles Hidden in the Classes

Read the requirements and follow the calls. A `User` class is usually several roles at once: the buyer of an order, the payer of a payment, the owner of an address, the recipient of a shipment. A `Product` class may be both catalog goods and an inventory item. For each scenario, list which role it needs, which entity plays it, which facts are borrowed from the player and which facts the role owns.

DTO fields are clues, not ready-made roles. A `PaymentDTO` may carry an order ID, a version number and a user ID. Ask of each field: what is it used for, who owns it, and how long does it live? Business facts go into roles and contracts. Technical keys and row versions go into APP.

## Make Hidden Cooperation Visible

In an object-oriented service, one method often does many things in an order that only the code shows. Here is a typical Java payment method:

```java
@Transactional
public Receipt pay(String userId, String orderId) {
    User user = userRepo.findById(userId).orElseThrow();
    Order order = orderRepo.findById(orderId).orElseThrow();
    if (!order.getUserId().equals(userId)) throw new NotFound();
    if (order.getStatus() != UNPAID) throw new NotPayable();
    if (user.getWallet().compareTo(order.getTotal()) < 0) throw new InsufficientFunds();
    user.setWallet(user.getWallet().subtract(order.getTotal()));
    merchant.setCash(merchant.getCash().add(order.getTotal()));
    order.setStatus(PAID);
    return receiptRepo.save(new Receipt(order));
}
```

It works, but every responsibility is mixed into one body: lookups, ownership, eligibility, the amount, the money movement and the saves. The wallet update is a read-then-write, so two concurrent payments could both pass the funds check.

To migrate it, separate these responsibilities into atomic services, then let a scenario state the order. The Petstore payment from Chapter 30 is the result:

```spp
atomic check checkPaymentEligibility(Buyer, ShopOrder) {
    require(shopOrder.status == OrderStatus.UNPAID, RejectionCode.ORDER_NOT_PAYABLE);
    require(buyer.wallet >= shopOrder.total, RejectionCode.INSUFFICIENT_FUNDS);
}
```

```spp
atomic calculate preparePayment(ShopOrder, PaymentAgreement) {
    paymentAgreement.paymentAmount = shopOrder.total;
    shopOrder.status = OrderStatus.PAID;
}
```

```spp
quantum update payOrderFunds(Buyer, Merchant, PaymentAgreement) {
    buyer.wallet -> merchant.cash : paymentAgreement.paymentAmount;
}
```

The lookups become `findBuyer` and `findShopOrder`, which every entity has. The ownership check becomes `checkOrderOwner`. The two `set` calls on balances become one transfer with a bound (`buyer.wallet: [0, null]`), which is checked when the transfer runs, so the race is gone. The scenario then lists these steps in order, and a reviewer can read the whole activity in one short file.

![Figure 34.1 — One Java method, split into visible services](../en/figures/part-07-advanced-cases/34-java-to-services.svg)

*Figure 34.1 — One Java method, split into visible services.*

Migrate pure calculations first, such as pricing or interest. Compare old and new on the same inputs. Then migrate facts and identities, and finally settlement. Use expected results from an independent source or from history. If you copy the same formula into both systems, they will agree even when the formula is wrong, so agreement proves nothing.

## Control the Deployment

At first, run the new services next to adapters for the old system, in the same deployment. This limits how many things change at once: models, protocols and resources. Split the deployment later, when capacity or team ownership requires it.

Data migration needs its own design. Roles, detail records and snapshots may be shaped differently from the old tables. Decoding old records correctly does not prove that identity and ownership are correct. During the transition, decide for each fact which system is the one that writes it. Two systems writing the same fact at the same time will conflict.

## Legacy-Language Systems

COBOL, RPG and C systems have no class model to start from. The method above is applied per program instead, with the original system as the answer key. A few terms first: an **oracle** is a trusted way to compute the correct answer, here the original program itself; a **differential test (difftest)** runs the original and the new code on the same inputs and compares the outputs.

1. **Oracle.** Run the pinned original version. Our conversion toolkit converts COBOL/CICS programs into executable Java for this purpose. Where it cannot yet handle a program, the original is compiled with GnuCOBOL, with OCESQL and PostgreSQL for embedded SQL. A C program can be run natively. Stand-ins for missing runtime services, such as a date service or a subset of IMS calls, are called **shims** and are labelled as such in the evidence.
2. **Fragments.** Tools that read the program's syntax tree (AST) split each program into paragraphs and sections. For each, they produce a rule card (SPEC) and an S++ skeleton. The lead engineer designs the interface first: participants, roles and contracts.
3. **Drafting.** A specialised AI model drafts the S++ for each fragment. Whole programs are never drafted in one piece.
4. **Gates.** First the compiler must accept the draft. Then the difftest runs the original and the generated S++ service on the same inputs and compares, byte by byte: output records, file or table contents after the run, communication areas, exit status and abend class (the category of an abnormal end).
5. **Review.** The lead corrects drafts and classifies every remaining difference as intentional, converter defect, approved, or environment limit. Defects in the original source are kept unless a decision says otherwise, because the goal is the same behavior.
6. **Hand-over.** Export supported difftest cases as `.spptest` suites and document any gaps. The delivered S++ can then be tested without the old system.

![Figure 34.2 — The legacy-language route: the original program is the answer key](../en/figures/part-07-advanced-cases/34-legacy-route.svg)

*Figure 34.2 — The legacy-language route: the original program is the answer key.*

Migration adapters, such as record codecs and file and screen boundaries, are counted as scaffolding. They are counted separately from both the legacy source and the S++ business code. Chapters 36 and 37 apply this route to two public COBOL samples. At the time of writing, no RPG or C case is published.

## Advance with Evidence

Keep versions, examples, durable outcomes and fault tests for every step. Report progress at the right level. “It generates” is less than “it calculates correctly locally”, which is less than “it settles real balances”, which is less than “it recovers across processes”.

The migration of an activity is complete when its acceptance conditions hold: the model is clear, the behavior is correct, the resources are configured and recovery works in operation. Only then do the new boundaries become maintainable system structure.


---

<a id="section-41"></a>

# Chapter 35 — Architecture Review: Modeling Method, Scope and Limits

This chapter separates three questions that are often mixed up. What can role-oriented modeling express? What kind of systems is this service architecture designed for? What does the current S++ implementation actually guarantee? It ends with a checklist for reviewing a design.

## Modeling Method and Architectural Approach Are Two Levels

“Role-oriented service architecture” contains two levels: role orientation is a modeling method; service architecture is an approach to organizing a system. For comparison, a service architecture based on object modeling may be called “object-oriented service architecture.” These names let us discuss modeling expressiveness separately from architectural scope. Object orientation can also support other architectures.

The service architecture in this book targets commercial business services. Purchasing, payment, reservations and shipping have explicit participating identities, processing rules and completion criteria, making them suitable for roles, services and scenarios. S++ delegates common queries, updates, conserved settlement and technical integration to tools, allowing business developers to express an activity with few declarations. This brevity comes from recurring domain structures and tool support; complex rules still need to be specified.

Fluid simulation, celestial mechanics and numerical solvers may instead focus on equations, discretization and error. Organizing those problems entirely as commercial services is usually inconvenient. A few business declarations cannot be expected to replace numerical algorithms. Task submission, resource allocation and result delivery in a scientific-computing system can use service architecture, while its solvers use expressions appropriate to their own domain.

When asking whether the architecture can meet requirements of arbitrary complexity, first distinguish a modeling method, a domain architecture and the capabilities already supported by the current language and tools. These are three separate questions.

## Simple Concepts Can Also Build Complex Role Models

Object orientation starts with entities: many stateful objects receive actions, and their interactions describe a complete process. Role orientation starts with behavior: many activities identify their participating roles, and compositions of behavior describe a complete process. A scenario can be understood here as behavior in the broad sense, organizing several behaviors toward a larger objective.

Both approaches express state, change and composition; their starting points differ. Role orientation does not remove entities or data structures. It understands them through the behaviors in which they participate. A complex process can be decomposed into subbehaviors, and participants into simpler structures. Modeling can continue as long as each level has explicit state, rules and composition relationships.

A chess game, for example, can begin with board and piece objects that provide move methods. Alternatively, it can begin with moving behavior and identify the player, selected piece and board as participating roles, then organize alternating moves, position evaluation and game termination. The board still holds the position and pieces still have locations; behavior becomes the organizing thread.

Role-oriented modeling is therefore not inherently limited to commercial activities. For processes describable by state and computable rules, both approaches can extend through composition. Expressing a process, expressing it concisely and executing it efficiently are different questions. Appendix A8–A9 gives a constructive argument and its conditions.

## Comparing the Starting Points with a Hash Table

A hash table shows why simple foundational concepts can compose into complex structures and algorithms.

Object orientation typically begins with a hash-table object. It holds a sparse storage table and offers `put(key, value)` and `get(key)` methods. The methods calculate positions, handle collisions, save records and find them. We first see what a hash table is and what it can do.

Role orientation can begin with “hash storage” behavior and identify three participating roles: a key used for lookup, a value to store and a sparse table providing storage. A particular string or identifier can play the key, a record the value, and a concrete structure the sparse table. The behavior explains their cooperation:

```text
Hash storage (key, value, sparse table)
1. Calculate a candidate position from the key and table capacity.
2. Check whether that position already contains the same key.
3. If so, replace its associated value.
4. If another key occupies it, continue under the collision policy.
5. At an available position, save the key and value.
```

This is a modeling illustration, not executable current SPP syntax. Collision handling could use open addressing. Resizing can introduce behaviors for allocating a new table, migrating records and switching storage. Complexity remains, carried by explicit cooperating behaviors.

“Hash lookup” takes a key and sparse table, follows the same hashing and collision rules, and returns the found value or a not-found result. Storage and lookup must share these rules, or a successfully stored value might never be found.

For example, with capacity eight, let an integer key's initial position be its remainder on division by eight. Key 10 first checks position 2; key 18 also checks position 2. If key 10 occupies that position, a policy that searches forward for a free slot stores key 18 at position 3. Looking up 18 must likewise start at 2, compare the key and continue to 3. Object methods and role behaviors can both express this process.

![Figure 35.1 — A hash table from two starting points](../en/figures/part-07-advanced-cases/35-hash-two-starts.svg)

*Figure 35.1 — A hash table from two starting points.*

Key and value are algorithmic participating roles here. They need not be declared as SPP business Roles, nor must every probe become a remote service. This example concerns role orientation as a foundational modeling method. Part III's business roles, atomic services and scenarios are its domain-specific constraints and applications in commercial service systems.

## Reusing Object Implementations for Complex Algorithms

If needed, a general-purpose language could be built around role orientation, providing further expressions for data structures, algorithm composition and execution. Current S++ focuses on commercial business services. Demonstrating the modeling method does not require reimplementing every general computing facility.

Object orientation has already produced extensive data structures and algorithms. Role modeling can reuse these achievements: the business layer states required capabilities and results, APP declares bindings or adapters, and PHY supplies Java implementations and runtime resources. A complex Java object can internally use hash tables, graphs or numerical algorithms while exposing a clear capability contract.

For example, a delivery quotation may calculate distance from prepared locations and a route network. The business layer explains how distance affects pricing; a technical adapter can reuse Java route-search code. Another search algorithm can replace it without changing quotation rules if input, distance meaning and accuracy remain satisfied. Membership discounts, delivery eligibility and who bears the fee remain in SPP.

This integration needs the appropriate calculation or data-adapter interface. The `before`, `after` and `failure` interceptors in Part V receive invocation metadata only. They cannot replace route calculations or rewrite business participants. This discussion identifies the architectural location of complex implementation bindings in APP; actual binding forms depend on the interfaces provided by the implementation.

Complex requirements can thus be divided between explicit business models and reusable technical implementations. Their complexity does not require algorithms, data structures and deployment details all to enter the business language. Review whether responsibilities are clear, composition complete and each layer fulfills its contract.

## A Review Checklist

The rest of this chapter turns the book into questions a reviewer can ask of any S++ design.

### Review Model Meaning

- Does each role say who plays it, which behavior it takes part in and which facts it owns?
- Does each contract name the activity, the parties and the agreed terms?
- Does each field have one owner and a stated purpose? Business identifiers (an order number a customer sees) belong in SPP; technical identity (row keys, versions) belongs in APP.

Two patterns usually signal a modeling mistake. A **list-wrapper role** is a role that exists only to hold a list, such as `Role OrderList { ShopOrder[] orders; }` with no meaning of its own; usually the scenario should take `ShopOrder[]` directly. A **generic-return contract** is one contract such as `Contract Result { String code; String message; String payload; }` shared by every service; it hides what each activity actually produces. Also look for the same fact stored twice and maintained independently, for example a customer address copied into the order and the invoice with no rule for which one wins. Give such a fact one owner, or state explicitly that the copy is a snapshot.

### Review Composition

- Does each service have one clear duty?
- Can you see, in each scenario, what each step waits for and when the activity is complete?
- Before a `parallel` block: are all inputs ready, do the branches write the same facts, and what happens when one branch fails?
- Before a `transaction`: which resources does it cover?
- After phased execution in separate stores: who recovers a phase that failed?

Reviewers should also be able to explain four rules with concrete effects:

1. A failing check ends the block it is in. It rolls back the transaction only when that block is the transaction block itself. For example, in `transaction { checkLimit; payOrderFunds; }` a failing `checkLimit` rolls the transaction back. Inside `transaction { serial { checkLimit; } payOrderFunds; }` the failure only leaves the `serial` block, and the payment still runs.
2. `transaction REQUIRED` joins the outer transaction; it is not a separate commit.
3. Running two domains in one process does not merge them into one domain.
4. A remote call that failed does not prove that nothing happened on the other side; the outcome may be unknown.

### Review Benefits and Costs

Roles and declarations take mixed-in technical logic out of the business code. The cost moves elsewhere: mapping, metadata and execution plans are now in tools and the runtime. The team must maintain them and understand the generated output.

A simple business function, such as a form that saves one record, may not justify the extra layers. Explicit contracts pay off when several parties cooperate, when rules are complex, when value must be conserved, and when the same business runs in several environments. Decide by the real needs of the team and the system.

### Review Evidence Levels

Each kind of evidence proves something different:

|Evidence|What It Shows|
|---|---|
|The source parses|The text is valid S++|
|It compiles|The generated artifacts passed the compiler's checks|
|Tests run|The tested paths behave as expected|
|Fault and restart tests pass|The specific recovery conditions tested work|
|A benchmark ran|Throughput for a stated workload on stated hardware|

Keep these levels apart. One successful build does not prove reliability. Record the known limits with each version, so that promises match what is actually delivered.

## Keep the Architecture Explainable

Trace each activity through its identities, behavior, contract, ownership and result. When something fails, you should be able to say which phase did not finish. When something changes, you should know who is responsible. When something is slow, you should be able to find the critical path.

This book connects participants and behavior through roles and services into scenarios, and then through APP and PHY into running systems. The same connection guides review and evolution over the life of the system.


---

<a id="section-42"></a>

# Chapter 36 — Case Study: AWS CardDemo (COBOL, CICS, VSAM, Db2)

AWS CardDemo is a public COBOL sample of credit-card processing (Apache-2.0). It applies the legacy-language route of Chapter 34 to batch jobs, CICS online flows and Db2 programs. The public material is in the repository's [CardDemo directory](../../demos/carddemo/README.md) and its [report](../../demos/carddemo/REPORT.md).

## Mainframe Terms Used in This Chapter

Chapters 36 and 37 use a few IBM mainframe terms. You do not need mainframe experience to follow them:

- **CICS** is the transaction monitor that runs online programs, the ones a clerk uses at a terminal.
- **Batch jobs** run without a user, usually at night, and are started by **JCL** (job control language) scripts.
- **VSAM** is a file system with keyed records, similar to a simple key-value table. **Db2** is IBM's relational database. **IMS** is an older hierarchical database; **DL/I** is its call interface.
- A **copybook** is a shared COBOL source fragment, usually a record layout, included by several programs.
- A **BMS map** describes one screen of a 3270 terminal.
- The **COMMAREA** (communication area) is the block of bytes a CICS program receives from its caller and hands back.
- An **abend** is an abnormal end of a program, similar to an uncaught exception; its **abend class** says what kind of failure it was.

## Source System and Scale

The upstream is pinned at commit `59cc6c2f`. Its tracked files contain 44 COBOL sources (30,175 physical lines; 25 use `EXEC CICS`, 12 are core batch), 62 copybooks, 55 JCL members and 21 BMS maps. Data lives in VSAM key-sequenced files and, for an extension, in Db2 tables.

The published conversion covers 44 programs: the 12 core batch jobs and 22 online flows, three of which use Db2 (34 programs, 25,640 COBOL lines), and ten further programs added later, each with its own difftest suite and 0 differences (4,535 COBOL lines). Together the 44 programs have 30,175 COBOL lines and use 59 copybooks with 10,467 lines. The ten added programs are: the three IMS authorization programs, the IMS batch utilities (PAUDBUNL, DBUNLDGS, PAUDBLOD, CBPAUP0C), the date-validation utility CSUTLDTC, the wait utility COBSWAIT and the Db2 batch COBTUPDT. CardDemo uses an IMS call shim. Native IMS DL/I execution remains unverified. All line counts below cover the 44 programs, counted by the same rule on both sides (physical lines of whole COBOL programs against the S++ files that hold their rules).

## Approach

The route of Chapter 34 was applied to each program. Tools generated a rule card and an S++ skeleton from the program's syntax tree (AST). A specialised AI model drafted the S++ from them, and the lead engineer corrected the draft; and the per-program record states which parts were kept (in COACTUPC, for example, the draft mixed in Java and was rewritten). Three modeling choices run through the whole case. Money is held as whole cents, and the field widths of the old records are stated explicitly, so overflow behaves as in COBOL. Outcomes, such as “posted” or “rejected”, are enum values instead of status codes. Every change to a balance is a quantum transfer. A small adapter per program supplies what the original receives from files and the 3270 terminal: keyed access, fixed-width records and screen text. Adapters are migration scaffolding and are not counted as S++.

## Verification

CardDemo used GnuCOBOL, with OCESQL and PostgreSQL for Db2 cases. The checks cover recorded outputs, transaction data and database state where applicable.

![Figure 36.1 — CardDemo verification: the original COBOL as oracle](../en/figures/part-07-advanced-cases/36-carddemo-oracle.svg)

*Figure 36.1 — CardDemo verification: the original COBOL as oracle.*

|Evidence|Result|
|---|---|
|Differential cases, 44 programs|3,558 cases, 0 differences|
|Separate native `.spptest` regression suite|146 files, 4,404 tests, all pass|
|Native projections of the 3,558 archived cases|3,467 complete, 13 partial, 78 absent|

A native test can contain several calls, and a large batch case can span several tests. Some intermediate expectations come from S++ snapshots.

The S++ replay checked the archived fingerprints without running COBOL again. Some intermediate expectations in the native tests come from S++ snapshots. A case may be split into several native tests, so compare coverage by case ID.

Source defects are reproduced, not fixed. In the daily transaction report (CBTRN03C) the last amount is added twice at end of file; in the interest job (CBACT04C) the last account group's totals are not rolled forward. Each such behaviour is listed per program and covered by cases. The fixtures are synthetic and finite: this is differential evidence, not a proof, and z/OS record framing and real CICS/IMS behaviour are outside it.

## What the S++ Looks Like

The daily posting job (CBTRN02C, 731 COBOL lines, 102 S++ lines) reads each card transaction and posts it to the account. A calculation decides the outcome first. Then one quantum update moves four balances together, so either all four change or none does:

```spp
quantum update postMovements(PostingFacts, PostingPlan, PostingLegs) {
    if (postingPlan.balanceDelta < 0) {
        postingFacts.balance -> postingLegs.clearing : -postingPlan.balanceDelta;
    } else {
        postingLegs.clearing -> postingFacts.balance : postingPlan.balanceDelta;
    }
    // the same pattern for cycleCredit, cycleDebit and categoryBalance
}

Scenario postCardTransaction(PostingFacts, PostingPlan, PostingLegs) {
    decidePosting;
    if (postingPlan.outcome == PostingOutcome.POSTED) {
        transaction {
            postMovements bounds { postingFacts.balance: [null, null]; /* ... */ };
        }
    }
}
```

The code picks the direction of each arrow from the sign of the change, so the amount moved is never negative. The scenario calls the transfer only when the outcome is “posted”; a rejected transaction moves nothing.

The bill payment flow (COBIL00C, 572 COBOL lines, 74 S++ lines) keeps the whole decision chain in one calculate. The order of the branches is the order of the original checks:

```spp
atomic calculate planBillPayment(BillPaymentFacts, BillPaymentAccount, BillPaymentPlan) {
    if (!billPaymentFacts.accountIdPresent) {
        billPaymentPlan.outcome = BillOutcome.MISSING_ACCOUNT_ID;
    } else if (billPaymentFacts.confirmation == BillConfirmation.NO) {
        billPaymentPlan.outcome = BillOutcome.CANCELLED;
    } else if (billPaymentFacts.lookup == BillAccountLookup.NOT_FOUND) {
        billPaymentPlan.outcome = BillOutcome.MISSING_ACCOUNT;
    } else if (billPaymentAccount.balance <= 0) {
        billPaymentPlan.outcome = BillOutcome.NOTHING_DUE;
    } else {
        billPaymentPlan.outcome = BillOutcome.ATTEMPT_PAYMENT;
        billPaymentPlan.amount = billPaymentAccount.balance % (DisplayBase * BillAmountWidthFactor);
    }
}
```

The excerpt omits three branches, the initial assignments, the transaction-number line and the modulus constants that reproduce the legacy field widths. The payment itself is a one-line quantum update, `billPaymentAccount.balance -> billPaymentLeg.clearing : billPaymentPlan.amount;`.

## Size and Structure

|Side|Files|Physical lines|
|---|---:|---:|
|COBOL programs (44)|44|30,175|
|Copybooks they use|59|10,467|
|S++ files at b63a5bc|41|3,820 physical lines|
|APP/PHY platform configuration, counted separately|11|268|

Structure changed more than size. COBOL paragraphs that move records field by field, check file status and format screens became adapter or APP concerns; what remains in S++ is the decision order, the amounts and the transfers. Three indexed listing programs share one 23-line S++ file, configured in APP for one or two output passes, and the two pending-authorization unload utilities share one 12-line file. The first 34 programs alone are 25,640 COBOL lines against 3,372 S++ lines (13.2 %); the ten added ones are 4,535 against 604 (13.3 %).


---

<a id="section-43"></a>

# Chapter 37 — Case Study: IBM GENAPP (COBOL, CICS, Db2 Insurance)

GENAPP is IBM's public CICS sample of a general insurance application: customers and Motor, House, Endowment and Commercial policies, stored in Db2 with VSAM copies. It is licensed under EPL-2.0, so the converted S++ files carry IBM's notice and the same licence. This case uses our conversion toolkit as the oracle, where CardDemo (Chapter 36) mostly used GnuCOBOL. The mainframe terms are explained at the start of Chapter 36.

## Source System and Scale

The upstream [cics-genapp](https://github.com/cicsdev/cics-genapp) is pinned at commit `f6f3f4b2`. It has 31 COBOL programs with 8,982 physical lines, 500 `EXEC CICS` and 56 `EXEC SQL` statements, 29 JCL members and one BMS map. The Db2 JCL defines 8 tables and 9 indexes. All 31 programs are covered: customer add, inquiry and update; policy add, inquiry, update and delete for Motor, House and Endowment; add, inquiry and delete for Commercial; five front-end transactions that run without a screen (headless); statistics, setup and diagnostic-queue programs.

## Approach

The route of Chapter 34 was applied per program: rule card, S++ skeleton, AI model draft, correction by the lead engineer, and the difftest gate. This case is a pilot with a narrower split than CardDemo: S++ holds the business decisions, such as which return code an operation gives and whether its changes are applied, and the storage stays outside S++. A Java adapter, generated APP services and an H2 database perform the COMMAREA encoding, Db2 access and VSAM record operations. The adapter and test harness (1,763 lines) are migration scaffolding, counted on neither side below.

![Figure 37.1 — GENAPP pilot: S++ decides, the adapter performs storage](../en/figures/part-07-advanced-cases/37-genapp-split.svg)

*Figure 37.1 — GENAPP pilot: S++ decides, the adapter performs storage.*

## Verification

The oracle is the pinned COBOL converted to Java by our toolkit and run against its own H2 database. The oracle must follow COBOL rules, not the converter's, so its defects matter. Converter defects found on the way, such as a ten-digit number overflowing a nine-digit binary receiving field, were patched and recorded, so the oracle follows COBOL semantics rather than the converter's. Each operation compares the complete 32,500-byte COMMAREA, the abend code, seven business tables and two VSAM mirror tables; front-end transactions also compare response fields and the control queue.

|Evidence|Result|
|---|---|
|Independent cases across 20 entry programs|714, 0 differences|
|Lifecycles (Motor, House, Endowment, Commercial), 8 steps each (for example add, inquire, update, delete), each step using the keys generated by earlier steps|32 operations, 0 differences|
|Total|746 operations compared with a Java translation of the COBOL in a simulated CICS/Db2 environment; 0 differences on these fixtures.|

Compatibility behaviour is preserved and recorded. For example, when the House or Endowment add fails, the original writes its error text into the Motor field, so the House reply carries an empty message; and a Motor update with a stale revision (an out-of-date version number) keeps the Db2 row while the VSAM copy is still rewritten. Such behavior is kept on purpose, because callers of the original may depend on it. CICS screens, production Db2 concurrency and the external CICS named counters that generate keys are outside the pilot. The separate native suite passed 842 tests in 34 files.

## What the S++ Looks Like

The policy insert program LGAPDB01 has 595 COBOL lines, including the SQL for four policy types. Its S++ file has 21 lines at b63a5bc; the decision is:

```spp
atomic calculate decideLGAPDB01(StoreFacts, StoreDecision) {
    storeDecision.returnCode = ReturnCode.OK;
    storeDecision.applyChanges = false;
    if (storeFacts.requestKind != RequestKind.MOTOR && storeFacts.requestKind != RequestKind.HOUSE &&
        storeFacts.requestKind != RequestKind.ENDOWMENT && storeFacts.requestKind != RequestKind.COMMERCIAL) {
        storeDecision.returnCode = ReturnCode.UNSUPPORTED;
    } else if ((storeFacts.requestKind == RequestKind.MOTOR && storeFacts.areaLength < MotorLength) ||
               /* the same length check for House, Endowment and Commercial */) {
        storeDecision.returnCode = ReturnCode.SHORT_AREA;
    } else if (storeFacts.sql == StoreResult.FOREIGN_KEY) {
        storeDecision.returnCode = ReturnCode.MISSING_CUSTOMER;
    } else if (storeFacts.sql != StoreResult.SUCCESS) {
        storeDecision.returnCode = ReturnCode.SQL_ERROR;
    } else {
        storeDecision.applyChanges = true;
    }
}
```

The scenario that exposes it is read-only: `readonly Scenario policyInsertResult(StoreFacts, StoreDecision) { decideLGAPDB01; }`. The adapter performs the SQL and passes its outcome in as the enum `StoreResult`. The rule therefore reads as insurance logic (“customer missing”, “request too short”) rather than as handling of numeric SQLCODE values.

## Size and Structure

|Side|Physical lines|
|---|---:|
|COBOL, 31 programs (whole files, including branches and terminal control outside the pilot)|8,982|
|S++ program files at b63a5bc|711|
|Shared S++|70|
|APP declarations, front-end locale resources, counter and statistics configuration, counted separately|7, 58, 77|

The original inventories contain 30,175 COBOL lines for CardDemo and 8,982 for GENAPP. At b63a5bc, the corresponding S++ directories contain 3,820 physical lines in 41 files and 781 in 33 files respectively. GENAPP includes 70 shared lines. Counts exclude adapters and deployment files.


---

<a id="section-44"></a>

# Chapter 38 — Case Study: S++ Exchange, Rebuilt from the Open-Source OPEX Exchange (Kotlin, Partial Conversion)

S++ Exchange is rebuilt in S++ from the open-source OPEX exchange, a spot exchange written in Kotlin (MIT, (c) 2021 OPEX). Unlike the two COBOL cases, its conversion is **partial**: release 26.12 "Altair" (December 9, 2026) translates 373 of the 401 business REST endpoints. This chapter reports the verified part, the order-book model the conversion produced, and measurements of the generated matching service. The public demo is in the repository's [exchange directory](../../demos/opex-exchange/README.md). The business layer is open source: [spp-exchange](https://github.com/lidonge/spp-exchange) (Apache-2.0).

## Source System and Scope

The upstream [OPEX core](https://github.com/opexdev/core) is pinned at commit `c246a3cf`. Its business modules (API, wallet, accountant, market, profile, chain gateway, price management, matching engine and matching gateway) make up the business scope. Technical modules (authentication gateway, user management, OTP, device management, event log) are replaced by open-source components and are not translated.

Coverage is counted per REST endpoint. The original has 476 REST endpoints; 75 are technical and replaced by open-source components, leaving 401 business endpoints. In release 26.12 (December 9, 2026), 373 of them (93.0%) are verified directly: their business logic was replayed against the pinned original at that endpoint. Counting the REST endpoints, the Kafka handlers and the jobs together, 396 of 424 (93.4%) are verified directly. The mapping from endpoint to checkpoint set is a judgement, not a machine proof.

The verified part is the money path: order placement and cancellation, matching, fees, holds and settlement, deposit, the withdrawal lifecycle and limits, internal transfers, vouchers, currency and gateway configuration, the chain deposit gateway, market data, order and trade history, and profile review; it also covers OTC and swap, wallet reads and statistics, the address book and bank accounts. Not translated: 28 REST endpoints (15 configuration, content and user-level endpoints, 11 support endpoints, 1 support attachment endpoint, and the landing external-rate endpoint). The 28 remaining REST endpoints lack an upstream implementation in the pinned tree. Some proxy to absent services. The route `/v1/rate/{base}/EXTERNAL` has no backend there. Because the S++ covers only part of the Kotlin scope, no line ratio is given here.

## Verification

The work was cut into **slices**, each one a functional area such as trading or deposits. Each slice was **replayed** against the pinned OPEX: the same sequence of requests was sent to both systems, and the results were compared at **checkpoints** (a reply, a balance, a stored row). Every difference was either fixed or **classified**, that is, named and explained, for example as a reproduced defect of the original.

|Area (slices)|Comparison|Result|
|---|---|---|
|Trading (1–5)|32 scenarios, 129 commands; 17 stored OPEX traces|28 scenarios exact; 3 differ only in a rejected-order record; 1 reproduces a pinned defect (a zero-priced market buy settles one-sided). All 17 traces reproduced|
|Release 26.12 replay|82 runs, 2,783 checkpoints|2,728 exact, 55 classified departures, zero unexplained differences|

The table distinguishes the trading traces from the release replay. The classified departures are intentional and named, for example where the original crashes or loses information, or where a declared precision limit applies. The full-stack Docker Compose comparison was not part of this run and remains open. Slice acceptance is by feature and checkpoint, not by line coverage; the endpoint count above is the coverage measure.

## Two Books and Reconciliation

Matching was remodelled rather than transcribed line by line. The idea is to treat the market itself as an account. Every new order first completes a conserved transaction of two transfers (two **legs**) with this virtual market account:

- A buyer hands the money to the market, and the market lends the buyer a claim on the goods.
- A seller hands the goods to the market, and the market owes the seller the money.

The market therefore keeps two **books**, as arrays (Chapter 16): **bids** (waiting buy orders) and **asks** (waiting sell orders), each sorted by price. The service that records a buy order looks like this (excerpt):

```spp
quantum update recordBuy(OrderRequest, TraderContract, Position, Settlement, MarketAccount) {
    // find or create the price level, then append the new QueueItem to it and to market.fresh
    pay.balance -> market.cash : request.quantity * request.price;   // money to the market
    item.qty -> item.claim : request.quantity;                       // market lends the goods
}
```

In `recordBuy`, `pay` is the buyer's money position, `market` the market account, and `item` the new entry in the bid book; `item.qty` records the goods the market lent to the order (it falls below zero when the order is recorded), and `item.claim` is what the market owes the order.

![Figure 38.1 — The market as an account: entry legs of a buy and a sell order](../en/figures/part-07-advanced-cases/38-entry-legs.svg)

*Figure 38.1 — The market as an account: entry legs of a buy and a sell order.*

Matching is then **reconciliation** of the two books. While the best bid price is at or above the best ask price, a buyer and a seller can trade, and one **round** offsets them. Each round is one uninterruptible transaction, and a new order is always a later transaction. The order that was in the book first sets the trade price. Each **fill** (one trade between one bid and one ask) inside the round is a set of transfers:

```spp
ask.qty -> bid.qty : q;
bid.claim -> bid.receive.balance : q - fill.buyerFee;
bid.claim -> market.baseFee.balance : fill.buyerFee;
ask.claim -> ask.receive.balance : askNotional - feeFromClaim;
ask.claim -> market.quoteFee.balance : feeFromClaim;
if (fill.price < bl.price) { market.cash -> bid.improvement : q * (bl.price - fill.price); }
```

Read the lines in order. The seller's `q` units repay the goods the market lent to the buyer's order. The buyer's claim pays out the goods, minus the buyer's fee, to the buyer's receiving account, and the fee to the market's fee account. The same happens on the seller's side with the money. If the buyer offered more than the trade price `fill.price`, the difference (the **price improvement**) is returned from the market's cash. For every offset pair the net change of `market.cash` is zero.

![Figure 38.2 — One fill inside a reconciliation round](../en/figures/part-07-advanced-cases/38-one-fill.svg)

*Figure 38.2 — One fill inside a reconciliation round.*

A cancellation moves the two entry legs back. **Time-in-force** rules, which say how long an order may wait, are part of the same service. A **fill-or-kill** order must be filled completely at once or not at all; if it cannot be, it is reversed before any fill. An **immediate-or-cancel** order takes whatever can be filled now; its unfilled remainder is reversed at the end of the round. The trading core with these services, its checks and its scenarios is one 429-line S++ file.

The model is implemented in S++ Community (formerly Basic) and hosted in QService, the closed S++ Enterprise service that keeps quantum balances and runs quantum services next to them. Its **parity**, meaning that both runtimes give the same results, is checked between the hosted group and Community's local execution of the same S++: 32 cases and 129 checkpoints in four configurations (ring or default collections, binary or Protobuf encoding), and per-command conservation over a 23,266-command workload. Release coverage is reported separately against the pinned upstream system.

## Generated Matching Service and Measurements

The order-book services form an APP **push group** (Chapter 22): APP declares that these services run inside QService, next to the balances, instead of in the application process. The APP also chooses how values and collections are stored, with no change to the S++. Decimals become 64-bit or 128-bit integers, and the books become ring buffers:

```app
decimal default (32,14) as long128;
decimal (18,10) as long;
bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
```

The compiler generates the matching services from the business S++ and APP configuration. The balance-transfer table below comes from a separate Java microbenchmark.

**Single-market hardware:** AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux; cloud host, results vary by about ±20%. Fully generated code (S++ + APP + compiler), no hand-written server code.

**Matching workload:** one market, 1 million orders, in memory.

**Order matching (QService, S++ Enterprise).** An exchange order book generated from S++: each order is matched, and every fill and fee is settled as conserved transfers inside the same transaction.

|Order matching|Throughput|Basis|
|---|---|---|
|One market, one matcher thread, GC set as in the [GC deployment advice](https://servpp.com/data/gc-deployment-advice.md)|1.56 million orders/s|measured (median of 5 runs, spread 18%)|
|Same, JVM default G1|880,000 orders/s|measured|
|2 independent markets in parallel, one matcher thread each|3.2 million orders/s|measured (median of 3 runs); 32-vCPU host|
|4 independent markets in parallel|5.7 million orders/s|measured (median of 3 runs); 32-vCPU host|
|8 independent markets in parallel|11.8 million orders/s|measured (median of 3 runs); 32-vCPU host|

The multi-market rows were measured on AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated in four 8-core cache groups, Temurin JDK 25 on Linux, each market in its own JVM with a 6 GB heap on two dedicated cores, GC as advised (one market on this host: 1.6 million orders/s). Throughput grows with concurrency across independent markets.

**Remote matching experiment.** Six remote clients and six intake threads completed about 1.2 million orders/s using a custom TCP test harness. The servers were AWS c8a.4xlarge and c8a.8xlarge with AMD EPYC 9R45, 16 or 32 vCPUs, Temurin JDK 25 and a 20 GB heap. The clients ran on a c6a.4xlarge host in the same placement group. The rate counts completed orders in this experiment.

**In-memory balance-transfer microbenchmark.** A standalone Java benchmark measured paired debits and credits. Each thread used its own table of 1,024 accounts and its own journal context. The measurement excludes application processing, network traffic and database commits.

|Threads, each on its own accounts|Transfers per second|Basis|
|---|---|---|
|1 thread|about 68 million|measured (median of 3 runs, spread 5%)|
|2 threads|about 117 million|measured (median of 3 runs)|
|4 threads|about 235 million|measured (median of 3 runs)|
|8 threads|about 474 million|measured (median of 3 runs)|
|16 threads|about 908 million|measured (median of 3 runs)|
|32 threads|about 1.69 billion|measured (median of 3 runs, spread 14%)|

Hardware for the transfer table: AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated, one thread per core in four 8-core cache groups, JDK 25 (Temurin), Linux, one JVM. Throughput rose as more threads ran in parallel in this workload.

The public [performance page](https://servpp.com/performance/) includes the measurement limits, correctness counts and comparison summaries.

## Demo

The example includes an OPEX web client (MIT) and a QService hosting path for one market. The hosted tests compare generated execution with local results. Release coverage is reported separately against the pinned upstream system.


---

<a id="section-45"></a>

# Chapter 39 — Feature Scenarios: Claims Checked Against the Cases

The S++ project makes several claims about readability, conservation, performance and verifiable conversion. This chapter takes each claim to a concrete scenario in the cases of Chapters 36–38, shows the S++ pattern, and states what the evidence covers and what it does not.

## Scenario 1 — Several Legs, One Quantum Update

**Claim:** all conservation moves of a transaction are submitted as one atomic command; every leg conserves, with no two-phase commit and no cross-service locks.

The CardDemo posting job moves balance, cycle credit, cycle debit and category balance in one `quantum update` (Chapter 36). In S++ Exchange (rebuilt from the open-source OPEX exchange), a fill moves goods, buyer proceeds, buyer fee, seller proceeds, seller fee and possibly a price improvement in one reconcile round (Chapter 38). Neither contains rollback code. Bounds are checked once per command against the starting value plus the net delta of all legs; if any bound fails, no leg is applied (Chapter 20). Atomicity is a property of the command, not of code the developer writes.

Bounds are the allowed ranges written at the call (`bounds { balance: [0, null]; }`), checked when the command runs.

**Covers:** the 76 posting cases of CBTRN02C and the S++ Exchange trading replays. **Does not cover:** distributed transfers across separate QService deployments, which are reported as not yet supported.

## Scenario 2 — A Bound Instead of a Procedural Check

**Claim:** settlement checks the withdrawal limit against the current balance. The demo also checks the business transfer ID for duplicates.

The public exchange demo adds a small credit-custody layer (Chapter 38). Its rules have identifiers such as CR002, CR007 and CR009. Rule CR007 says a user may move out at most what that user has moved in, net. The limit is a quantum position, not a computed check:

```spp
Entity CreditLedger short ledger {
    String(64) trader;
    quantum decimal(32,14) allowance;
    TransferReceipt[] receipts ordered by transferId unique;
}
```

A move in transfers from the gateway's `mirror` into `allowance`; a move out transfers back (`ledger.allowance -> gateway.mirror : move.amount;`). The scenario runs a check `checkNetOut` for a named rejection, and the call declares `bounds { ledger.allowance: [0, null]; ... }`. If two moves out pass the check on the same stale value, the bound rejects the one that would make the allowance negative, with `QUANTUM_BOUND_REJECTED`. A receipt keyed by transfer id makes a replay answer "duplicate" (CR002) and a reused id with different content a conflict (CR009).

The hosted command key is separate from the transfer ID. A retry can recover a retained receipt. If the response payload has aged out, the service can return `IDEMPOTENCY_IN_DOUBT`.

**Covers:** the rule set exercised through the generated scenarios and the hosted endpoint, on the QService-hosted public demo. **Does not cover:** a load test of concurrent moves out.

## Scenario 3 — A Matching Engine as a Generated Pushdown Service

**Claim:** the compiler generates the hosted matching services from S++. The parity tests compare their results with local execution in the tested configurations.

The order book is four quantum updates and two scheduled calculates in an APP push group. The compiler generates the hosted services from the checked S++; APP chooses decimal representation and ring-backed arrays (Chapters 22, 24). The same S++ executed by S++ Community locally and by the hosted group agrees on 32 cases and 129 checkpoints in four configurations. See the matching and transfer benchmarks in Chapter 38 for the hardware, workload and measurement boundaries.

The tables, comparison summaries and test counts behind this chapter are published at <https://servpp.com/performance/>.

## Scenario 4 — COBOL Paragraphs Collapse into One Calculate

**Claim:** business rules live in one place, concise enough for reviewers to read line by line; redundancy is a defect.

The CardDemo bill payment flow (572 COBOL lines) becomes 74 S++ lines; its decision chain is one calculate whose branch order is the original check order (Chapter 36). Field-by-field record moves, file-status handling and screen formatting leave the business code. Across the 44 published CardDemo programs, 30,175 COBOL lines and 10,467 copybook lines correspond to 3,820 physical lines of S++ in 41 files (adapters and deployment files excluded). In GENAPP, 8,982 COBOL lines correspond to 781 physical lines of S++ in 33 files, including 70 shared lines, with storage still in a migration adapter.

**Does not cover:** effort or productivity. Physical lines measure what a reviewer must read, not how long the conversion took; APP/PHY configuration (268 lines in CardDemo) is counted separately.

## Scenario 5 — Reversal as Transfers Back

**Claim:** money is never created or lost; totals are checked at runtime and in every test.

An S++ Exchange cancellation moves the two entry legs back: the remaining goods claim returns to the order, the held money returns from the market to the buyer, and any accumulated price improvement is released. A fill-or-kill order that cannot be filled completely is reversed the same way inside the reconcile round, before any fill. Reversal is therefore ordinary transfers under the same conservation and bounds, not a separate restore path. Technical inverses of settled commands negate the original deltas and keep later changes (Chapter 21).

**Covers:** per-command conservation checks over the 23,266-command workload (both assets, holds and claims recomputed from snapshots), and the cancellation cases of the trading replay.

## Scenario 6 — Crash and Restart

**Claim:** QService's space coordinator writes a log of committed commands (the **flow**) in the background, ships it to a standby space coordinator, and recovers from it after a crash. Quantum balances are made durable by replication, not by forcing each transaction to disk (fsync).

S++ Exchange slices 4 and 13 (Chapter 38) stop the writer JVM abruptly after committed trades. On reopening, the live book, order holds, wallet balances and retry markers are compared with the committed flow; a two-market test restores a common checkpoint and continues with cancellations. Slice 5 deletes the derived trade rows and rebuilds them from the reopened flow, comparing every field. In the hosted exchange demo, `kill -9` and restart leave balances, open orders and order ids identical.

**Does not cover:** multi-space replica failure in these cases; see Chapter 20 for the limits of each storage profile.

## Scenario 7 — The Old System as the Answer Key

**Claim:** We export supported comparisons as S++ regression tests and report any gaps in the export.

CardDemo matched the archived COBOL results on 3,558 cases across 44 programs. Of these, 3,467 have complete native projections, 13 have partial projections and 78 have none. The separate native suite passed 4,404 tests. GENAPP: 746 operations compared with a Java translation of the COBOL in a simulated CICS/Db2 environment; 0 differences on these fixtures. Source defects are kept and documented, such as the double-counted last amount in the CardDemo daily report. S++ Exchange shows the classification at work: of 2,783 checkpoints in the 26.12 release, 55 are classified departures and none differs unexplained; rejected-row differences and reproduced source defects are listed, not hidden.

**Does not cover:** proof of equivalence. Fixtures are synthetic and finite. The IMS cases use a call shim. Native IMS and real CICS behaviour remain unverified.

## Scenario 8 — AI Drafts, Gates Decide, the Lead Reviews

**Claim:** AI-generated code stays short enough for line-by-line review; compiler, difftest and `.spptest` gate it; people review business meaning.

Each CardDemo program record states which parts of the model's draft were kept and what the lead corrected. Some drafts were usable in structure (guard order, branch outcomes); some were rejected, for example drafts that mixed in Java or sample data. No draft reached acceptance without passing the compiler and the difftest gate.

**Does not cover:** a measured share of work done by the model; no such figure is published here.

## Summary

|Scenario|Claim substantiated|Case evidence|
|---|---|---|
|1 Several legs, one quantum update|One atomic command per transaction; all legs conserve|CardDemo CBTRN02C (76 cases); S++ Exchange trading replay|
|2 Bound instead of check|Settlement bounds and transfer ID checks|S++ Exchange demo layer CR007, CR002, CR009 (public demo)|
|3 Generated pushdown matching|Generated matching agreed with local execution in the tested configurations|S++ Exchange parity 32 cases / 129 checkpoints × 4 configurations; measurements in Chapter 38|
|4 Paragraphs into one calculate|Rules in one reviewable place|CardDemo 3,820 S++ lines for 44 programs; GENAPP 781 lines for 31 programs|
|5 Reversal as transfers back|Money is never created or lost|Per-command conservation over 23,266 commands|
|6 Crash and restart|Asynchronous space coordinator flow and recovery|S++ Exchange slices 4, 5, 13; demo `kill -9` restart|
|7 Old system as answer key|Verifiable conversion with a delivered test suite|CardDemo matched 3,558 cases and passed 4,404 native tests. GENAPP: 746 operations compared with a Java translation of the COBOL in a simulated CICS/Db2 environment; 0 differences on these fixtures.|
|8 AI drafts, gates decide|Reviewable AI output|CardDemo per-program draft records|

Claims not listed here, such as QService raw conservation throughput, are outside these cases and need their own benchmark reports.


---

<a id="section-46"></a>

# Appendices

Appendices A–D develop definitions, assumptions, derivations and counterexamples for deeper reading. E provides language/runtime references; F sources and evidence; G is the language quick reference for release 26.12; H covers emit targets, APP keys and implementation bindings; I shows how to move work into APP and write your own implementation classes, with S++ Exchange as the worked example. All equations use plain text.


---

<a id="section-47"></a>

# Appendix A — The Service Model and Formal Derivations

This appendix formalizes the participant–behavior model, composition and the conditions under which equivalence holds.

## A1 Participants and Behavior Jointly Determine an Activity

Account A transfers 100 US dollars to account B. The **participant configuration** p lists who and what takes part: both accounts and the agreement. The **behavior** b defines what happens: the debit, the credit, the bounds and the results. In the first and last lines below, the capital B on the left stands for the business activity; do not confuse it with account B:

```text
B = p × b
p = {source: A, destination: B, agreement: 100 US dollars}
b = complete the agreed transfer
B = the business activity of A transferring 100 US dollars to B
```

p is not a vector of amounts, and b is not a number; × is not arithmetic multiplication. The product says that the activity is made of both parts. Replace account B with account C and you get a different activity. Replace “transfer” with “balance query” and the objective and the results change.

The book sometimes says “if either is missing, the result is zero”. This means that no defined activity exists without its necessary participants and its behavior. A transfer with no payee is not a successful transfer of zero; it is no transfer at all, and it must be rejected. A rejection is different from the number zero.

## A2 Define What Is Compared

State x contains relevant participant facts. For identified A and B:

```text
x = (A balance, B balance)
x₀ = (1000, 200)
Exec(B, x) = (resulting state, result classification, observable records)
```

Success gives (900, 300) and a record connected to this transaction. Rejection preserves (1000, 200) with its reason. Communication failure may temporarily prevent a definite answer and require actual-state lookup.

Business equivalence must specify records. Equal funds with different receipts is weaker than equal original associations and replay results. Service contracts choose observations; proofs cannot silently narrow them.

## A3 Composition of a Complete Service

Here complete service uses the broad traditional meaning, such as order payment: queries, ownership, amount preparation, transfer and records. Addition denotes activity composition:

```text
S = B₁ + B₂ + … + Bₙ = Σ Bᵢ
```

S is whole business and Σ composition. In SPP, services carry individual responsibilities and scenarios organize them. The equation does not require an ordinary service containing all calls. Dependencies, commit boundaries and failures remain part of composition; names alone do not specify execution.

“Transfer + order save” with joint commit differs from fund-first commit and later recovery. Success objectives may match, while failure contracts and guarantees differ.

### Minimum Services and Composition Boundaries

How small can a service be? For quantum services, the smallest unit is one conserved transfer between two quantum properties, such as `origin.cash -> dest.cash : amount;`. Anything smaller, such as a debit on its own, would break conservation. For other services, the smallest unit is one operation of a role, such as pricing one order line. Reading a field, evaluating an expression or assigning a local variable happens inside a service; these steps do not become separate business services.

Distinguish the inputs a service reads from the target it changes. A line calculation reads prepared pricing rules, but its target is the amount of the order line. A transfer reads the amount from a contract, but conservation concerns only the two balances. A service may also handle many units at once, for example a loop over a collection, a reused calculation or several transfers merged into one request. That does not change what the smallest unit is.

## A4 Distribution over Behavior

If b₁ + b₂ means explicitly organized behaviors on the same participants:

```text
p × (b₁ + b₂) = (p × b₁) + (p × b₂)
```

Left names the whole; right expands responsibilities. Equality requires the same bindings, inputs, sequence, boundaries and observations.

For pricing two lines (60, 2) and (20, 3):

```text
Line 1 = 60 × 2 = 120
Line 2 = 20 × 3 = 60
Subtotal = 120 + 60 = 180
```

Expansion into two prices and aggregation preserves 180 because aggregation reads exactly their results. Moving aggregation earlier or changing per-line rounding requires rechecking.

Distribution explains expansion, not commutativity. Aggregation waiting for prices is a counterexample to arbitrary exchange.

## A5 Distribution over Participants Describes Contributions

A contributes −100 and B +100:

```text
δ_A = (−100, 0)
δ_B = (0, +100)
δ = δ_A + δ_B = (−100, +100)
Result = (1000, 200) + (−100, +100) = (900, 300)
(p_A + p_B) × b_transfer = p_A × b_transfer + p_B × b_transfer
```

Each right-hand term is this behavior's effect on its party, not an independent complete transfer. Otherwise the right side transfers twice.

Contributions can be analyzed separately while commit honors the whole. A-only completion (900, 200) violates conservation. Vector addition does not replace a joint-settlement protocol.

![Figure A.1 — Contributions add up to one transfer; one contribution alone breaks conservation](../en/figures/appendices/a-contributions.svg)

*Figure A.1 — Contributions add up to one transfer; one contribution alone breaks conservation.*

Joint eligibility also limits distribution: two jointly qualified applicants need not each qualify alone. Distinguish local contributions from whole-only rules before decomposition.

## A6 Quantum Commutativity

For prepared identities and deltas δ_A and δ_B, when both settle:

```text
A then B: (x + δ_A) + δ_B
B then A: (x + δ_B) + δ_A
```

Addition makes results equal. Both can affect one property: 1000 minus 100 and 200 gives 700 in either order. The basis is fixed-delta commutativity, not disjoint writes. Appendix B0 gives details.

General queries, checks and calculations still need dependency analysis; Appendix B treats them separately. Bound rejection and recovery require execution contracts.

## A7 Testing Business/Technology Separation

Let F be the logical business transformation, G its implementation, and π the mapping from physical records to business facts. Successful semantics require:

```text
π(G(physical input)) = F(π(physical input))
```

A cents column maps 10000 to 100 US dollars. A 10-dollar transfer must move 1000 cents, not ten. The mapping then preserves the formula.

Full contracts also preserve identity, bounds, failure and duplicate handling. Not changing the business objective does not make technical duration or responsibility zero.

## A8 Constructing a Role-Behavior Model from Object Execution

This section concerns the expressiveness of a modeling method. It does not establish that the current SPP compiler supports every general-purpose program, or that either representation is shorter or faster. Complexity here means that structures, rules and execution steps can continue to compose; it does not mean executing an infinite process completely in finite time.

Consider an explicitly defined object model consisting of object states, operations and their composition. Let state x include object identities, relevant fields and execution position, and let a identify an operation and its inputs. One execution step is:

```text
Object model: x --a--> x′
```

The state must include facts that affect later execution. A hash table includes not only key/value records but capacity and collision rules. If resizing affects later positions, the new capacity is part of the state. If the original model permits alternative next steps, as with concurrent scheduling, this notation denotes a transition relation rather than a single function.

Construct a role behavior for each object operation. Its target becomes a participating role; input values become necessary participants or behavior inputs; state changes follow the original rules. An operation involving several objects lets them play their corresponding roles. Method calls, conditional choices and repetition become behavior composition, branches and repetition.

Let E encode object-model states as role-model states and b_a be the constructed behavior. Each step must satisfy:

```text
Original step:      x --a--> x′
Corresponding step: E(x) --b_a--> E(x′)

Business or algorithm observations:
Obs_role(E(x)) = Obs_object(x)
```

Induction then covers every finite execution sequence:

1. E encodes the initial state with equal relevant facts and observations.
2. Suppose the representations correspond after step k. The behavior for operation k+1 was constructed from its original rules, so the resulting state and observations still correspond.
3. After any finite number of steps, the role model therefore continues to express the process already described by the object model.

If an object-based hash insertion encounters a collision at slot 2, checks slot 3 and writes a record, the role model follows the same steps. If the object model resizes and rearranges records first, the role model must include that migration and switch. Encoding only the final key/value set would discard facts that affect subsequent behavior.

The construction assumes the ability to preserve required state, express original operation rules, and provide necessary choice, repetition and composition. These algorithmic facilities need not mean remote services, business transactions or commercial contracts. Imposing SPP's domain constraints on general modeling would change the subject of the argument.

A reverse construction is also possible: objects hold role-model participant state, methods implement behavior, and coordinating objects organize composition. The two modeling starting points can therefore carry the same computable process under these conditions. Clarity and implementation cost remain separate questions.

## A9 Expressiveness, Domain Brevity and Implementation Capability

The preceding argument is conditional and constructive. Without explaining how state, rules and composition are expressed, merely observing that no counterexample has been found is not a universal proof. A counterexample must likewise identify a missing expressive capability, rather than show that one notation is inconvenient.

Simulation of the real world first needs an observation scope. A chess model records rules, positions and outcomes; it need not also record the material of each piece or every molecule's motion. Simulation here means preserving specified observations between models. Changing the modeling starting point does not make infinite-precision continuous facts or noncomputable rules fully manageable by finite computation.

Three questions can now be separated:

|Question|What Must Be Established|What Does Not Follow Automatically|
|---|---|---|
|Can the modeling method express a complex process?|Constructions for state, change and composition, with corresponding observations|The current compiler implements every required capability|
|Can the domain architecture express commercial services concisely?|How roles, services and scenarios reuse recurring domain structures|Every scientific algorithm fits a few business declarations|
|Can current tools execute a requirement?|Syntax, binding interfaces, representation, execution and resources|A valid model alone guarantees performance and reliability|

S++ obtains much of its brevity from common commercial-service capabilities. Once payment participants, amounts and processing relationships are declared, tools provide standard queries, updates, identity maintenance and technical integration. A new route-search algorithm still has its own complexity; existing Java code can implement it without expanding it into many business declarations.

For external calculation reuse, let C denote the business-required result, J the adapter and implementation, and encode/decode the input/output mappings. The contract requires:

```text
decode(J(encode(business input))) = C(business input)
```

The agreement must also cover precision, missing input and failure semantics. A route-search implementation cannot return straight-line distance when road distance is required and still claim equivalence. Missing road data cannot silently produce a zero distance. Approximation needs a contractual error bound; comparison then asks whether the result satisfies that contract, rather than demanding exact numerical equality.

A pure calculation implementation must not hide data queries, persistence or transactional side effects, or the scenario's dependencies and boundaries become incomplete. Required external facts should first be prepared through queries and then passed to calculation. Persistence remains an update organized by the scenario. Reusing general algorithms must not conceal business responsibilities inside technical adapters.

A complex requirement can therefore use roles for business modeling, APP bindings and adapters for existing capabilities, and PHY for implementations and resources. Missing support in a particular binding interface is an implementation gap; it does not prove that the modeling method cannot express the requirement.

Sources: S++ concepts (maintainer reference: `../../../spp/docs/cn/concept.md`), [numeric semantics](../references/numeric-physical-semantics.md) and [participant execution](../references/spp-participant-execution.md). Cross-document issues are tracked outside the manuscript in known issues.


---

<a id="section-48"></a>

# Appendix B — Conditions for Exchange, Reordering and Parallelism

Fixed quantum deltas commute algebraically; general activities require separate independence conditions and settlement guarantees.

## B0 Quantum-Service Commutativity

Let x be a state vector within one business dimension. A and B express prepared δ_A and δ_B. Identities, amounts and units are fixed; intermediate balances do not redefine deltas. If both settle:

```text
F_A(x) = x + δ_A
F_B(x) = x + δ_B
A then B: F_B(F_A(x)) = (x + δ_A) + δ_B
B then A: F_A(F_B(x)) = (x + δ_B) + δ_A
By associativity and commutativity of addition:
(x + δ_A) + δ_B = (x + δ_B) + δ_A
```

Both orders produce the same state even with overlapping coordinates. From 1000, −100 and −200 both give 700. Transfers from A to B and C can be written:

```text
x = (1000, 0, 0)
δ_A = (−100, +100, 0)
δ_B = (−200, 0, +200)
Either final state = (700, 100, 200)
```

Each delta and their joint result conserve. Intermediate states can differ, but settled totals cannot. Using intermediate values to recalculate amounts changes the delta set being compared.

![Figure B.1 — Fixed deltas commute: two orders, same final state](../en/figures/appendices/b-commuting-deltas.svg)

*Figure B.1 — Fixed deltas commute: two orders, same final state.*

For n changes and any permutation π:

```text
x_final = x + Σ δᵢ = x + δ_π(1) + … + δ_π(n)
```

Every permutation is a finite sequence of adjacent exchanges, each preserving results. This compares the same settled set. Which competing requests settle and how faults avoid lost/duplicate deltas are separate contracts, treated in B7–B9.

## B1 Fact Granularity

View state as a map from fact locations to values:

```text
(buyer A, tier) → VIP
(goods P, price) → 60
(order O, discount) → 12
```

Different objects of one type are different locations; properties of one object may also be distinct. Include actual mapper completion: copying a whole object writes more than one visibly used field.

R_A contains every location possibly read by A, W_A every changed location. Reads in conditions count. Resolve aliases before deciding whether names denote the same fact.

## B2 Assumptions

The following proof assumes:

1. A and B are deterministic, terminating and successful over the input range; rejection and faults are separate.
2. R and W cover every effect, including conditions, mapping and hidden access.
3. Activities use only their read facts and modify only declared writes, with no additional external effects.
4. No third activity changes relevant inputs during comparison.
5. Implementation correctly realizes independent logical writes, with final observation after both finish.

The last excludes corrupting adjacent fields, partial-object reads or undefined memory behavior as substitutes for the logical model.

## B3 Sufficient Independence Conditions

```text
W_A ∩ R_B = ∅   B does not read A's writes
W_B ∩ R_A = ∅   A does not read B's writes
W_A ∩ W_B = ∅   no shared writes
```

∩ denotes intersection and ∅ the empty set. Read sets may overlap; both reading one stable price does not overwrite it.

## B4 Step-by-Step Proof for Successful States

Start with any qualifying x. Let a be the result of A alone and b of B alone.

First, A modifies only W_A, disjoint from R_B. B reads the same facts in a as in x.

Second, B is deterministic, so preceding A does not change B's calculated writes. Symmetrically, preceding B does not change A's writes.

Third, compare each final position:

|Location|A then B|B then A|
|---|---|---|
|In W_A|A's value, not overwritten|The same A value|
|In W_B|The same B value|B's value, not overwritten|
|Outside both|Original x|Original x|

Disjoint writes assign each location exactly one category. Final states are equal. Deterministic outputs from those facts are equal too, completing the proof within assumptions.

## B5 Why Parallel Execution Can Be Considered

Neither activity changes the other's reads, and disjoint writes do not overwrite. Correctly protected interleavings can therefore produce the same final state.

Business must not observe unfinished whole results. Two fields may be updated at different moments, exposing a partial record. Require publication after joining, appropriate isolation or common commit if only complete results are visible.

The proof does not automatically supply thread safety or atomicity. It establishes logical permission; runtime supplies scheduling, writes and publication.

## B6 Counterexample with a Dependency

A sets line amount to 120; B copies current line amount into subtotal. Both initially zero:

```text
A then B: line = 120, subtotal = 120
B then A: line = 120, subtotal = 0
```

A's writes intersect B's reads. Concurrent B may likewise read zero. Independent line calculations can overlap, but summation waits.

## B7 Commutative Mathematics, Lost Implementation Updates

A adds ten and B twenty to 100. Mathematics gives 130 in either order; read-then-write can lose a delta:

|Time|A|B|Balance|
|---|---|---|---:|
|1|Read 100||100|
|2||Read 100|100|
|3|Write 110||110|
|4||Write 120|120|

![Figure B.2 — Commutative mathematics, lost update in a read-then-write implementation](../en/figures/appendices/b-lost-update.svg)

*Figure B.2 — Commutative mathematics, lost update in a read-then-write implementation.*

A's ten is overwritten. Atomic deltas, exclusion or appropriate isolation prevent this only when implemented. Shared writes do not satisfy B3; other safe concurrency needs another proof.

## B8 Bounds Change Accepted Results

From 100 with no overdraft, A debits 80 and B 30:

```text
A first: A succeeds, balance 20; B rejects; final 20.
B first: B succeeds, balance 70; A rejects; final 70.
```

The algebraic total is order-independent, but acceptance and final balance are not. A contract may permit settlement order to arbitrate competition, but cannot claim each request's result is independent of order. These are separate commands. Within one atomic command, bounds apply to each constrained position's aggregate net delta (Chapter 20 and D4).

## B9 Failures and External Observations

A and B write disjoint parties. If A commits then B fails, A remains; if B fails first and stops the scenario, A never occurs. Successful-path exchange does not prove equivalent failure processes.

Joint success needs common commit or recovery. Permitted partial results need explicit states. A parallel fault requires knowing which other branches completed, not merely terminating a waiting thread.

Notifications are observations too. Announcing success after debit but before credit exposes an incomplete promise. Publish after confirmation, with duplication and delivery handling.

## B10 Joining Parallel Validations

Two validations reading stable facts without mutation can return independently. If both must pass:

```text
Continue = A passes AND B passes
```

AND is order-independent. Choosing the first completed rejection makes displayed reasons schedule-dependent. Fixed priority requires collecting and selecting results accordingly. Immediate-stop control must specify scope and effects on other branches.

This defines the contract that is needed. It does not claim that any bare check inside a parallel block already behaves this way. Appendix E lists the current limits.

## B11 Extending to Groups

Build read/write sets and dependency edges for production, conflicts, observation and commit. Apply sufficient independence to unrelated nodes; legal sequences satisfy all prerequisites.

Two legal sequences differing only in independent-node order can be transformed by adjacent independent exchanges. Each preserves successful results. Shared writes, dynamic aliases or external state prevent direct use of this corollary.

## B12 Ordinary Updates with Complete Inputs Commute

Within one transaction's save phase, built-in updates contain no business queries, calculation or checks. Queries/calculations and quantum changes have prepared facts. Any post-settlement calculation/check completes first in serial groups. Let P be complete facts to save; Uᵢ persists its part Pᵢ.

Writes do not depend on another save's result. Different services save different locations; if they overlap, both save the same already fixed P value.

|Location k|Final Value in Either Order|
|---|---|
|Only A saves|P_A(k)|
|Only B saves|P_B(k)|
|Both save|P_A(k) = P_B(k) = P(k)|
|Neither saves|Original value|

Thus:

```text
U_B(U_A(x; P); P) = U_A(U_B(x; P); P)
```

Adjacent exchange extends to any number, allowing concurrent saves after quantum work followed by a join. Physical implementation still must share transaction context, protect writes and honor common commit or recovery.

Prepared order status, amount and receipt can save independently. Receipt calculations based on settlement must complete first; this proof exchanges ready saves, not calculation with saving.

Built-in updates prevent hidden business access/calls. Serial groups enforce preparation. Complete input and consistent save relations support the proof. Three cases are outside this proof and remain open implementation questions: an insert and a delete of the same identity in one transaction, saves that must follow foreign-key order, and the physical concurrency control of the database.

Different transactions can have different P and still require version/conflict protection. Intra-boundary exchange does not prove arbitrary cross-transaction overwrite commutativity.

## B13 Why Quantum Work Can Move Earlier

For quantum Q and ordinary U within one boundary:

1. The scenario prepares Q's identity, deltas and bounds; U does not complete or change them.
2. U saves facts, does not produce Q's business calculations and does not modify quantum properties.
3. Q's fixed deltas satisfy B0.
4. Q completes settlement facts; required further calculations/checks run in serial groups before U under B12.

Q therefore has no business need to await U. Delaying saves does not affect Q's inputs. Saves may need Q results, so dependency points from quantum results to saving. The compiler can concentrate Q first.

```text
Prepare scenario inputs
          ↓
Q: concentrated quantum execution, unordered or merged
          ↓
Complete settlement facts
          ↓
Serial group: further calculations/checks as needed
          ↓
U: concurrent ordinary saves
          ↓
Join and complete under the transaction contract
```

Commutativity explains Q's internal order, complete-input saving U's internal order, and one-way dependency cross-category scheduling. Quantum-first planning retains explicit settlement-calculation-validation-save dependencies.

Reordering stays within one boundary, without merging independent transactions or turning physical phases into atomic commit. LOCAL can commit common resources together; backends that commit in phases keep their own protocols. Which backends implement quantum-first planning today is tracked in the project's known issues, not in this book.

Sources: [participant execution](../references/spp-participant-execution.md), [transactions/storage](../references/transaction-storage-v1.md) and scenario composition design (maintainer reference: `../../scenario/docs/Composit.docx`).


---

<a id="section-49"></a>

# Appendix C — Performance Models and Experimental Methods

The following hypothetical examples derive latency, capacity and completion models; they are not measured Petstore results.

## C1 Cost of One Call

Along its actual path:

```text
lᵢ = cᵢ + eᵢ + qᵢ + tᵢ + dᵢ
```

|Symbol|Meaning|
|---|---|
|cᵢ|Transfer and round-trip cost|
|eᵢ|Encoding, decoding and adaptation|
|qᵢ|Queueing for service, connections and resources|
|tᵢ|Net business work and resource access|
|dᵢ|Uncounted transaction setup, coordination and commit|

Do not double-count. If server duration includes commit, decompose it or use whole lᵢ without another dᵢ. Overlapping intervals require path analysis, not simple addition.

## C2 Why Serial Calls Accumulate

If each call begins after the preceding complete return, intervals do not overlap:

```text
T_serial = h + Σ lᵢ + u
```

h prepares common input; u is shared postprocessing/commit. Do not recount branch transactions already in dᵢ.

With equal c and d, omitting other costs:

```text
T_fine_serial = Σ(c + d + tᵢ) = n(c + d) + Σ tᵢ
T_one_call = c + d + Σ tᵢ
Difference = (n − 1)(c + d)
```

The difference comes from repeated boundaries. It assumes comparable work/results and genuinely mergeable communication and commits. Independent business phases cannot be merged just to lower a formula.

## C3 Independent Parallel Branches

With simultaneous starts, ready inputs, no mutual waits and no extra contention, completion is the last branch finish:

```text
T_parallel = h + max(l₁, l₂, …, lₙ) + j + u
Savings = Σ lᵢ − max(lᵢ) − j
Net gain requires: j < Σ lᵢ − max(lᵢ)
```

j is additional scheduling/join overhead. Two 1-ms tasks with 3-ms overhead take 2 ms serially but 4 ms in parallel. Small work may not justify it.

![Figure C.1 — Serial calls add up; independent parallel branches finish with the slowest](../en/figures/appendices/c-serial-parallel.svg)

*Figure C.1 — Serial calls add up; independent parallel branches finish with the slowest.*

## C4 One Communication and One Commit

If one entry carries independent internal work, resources suffice and actual common commit exists:

```text
T_combined_parallel = c + d + max(tᵢ) + j
```

This reduces boundaries and overlaps work. Remote branches still have their own communication, and phased quantum/ordinary commits retain phase costs. SPP syntax alone cannot remove them.

## C5 A Complete Numeric Example

Let h = 5 ms, l₁ = 40, l₂ = 70, j = 3 and u = 10:

```text
T_serial = 5 + 40 + 70 + 10 = 125 ms
T_parallel = 5 + max(40, 70) + 3 + 10 = 88 ms
Savings = 37 ms
Speedup = 125 / 88 ≈ 1.42
```

If contention increases l₂ to 110:

```text
T_parallel_contended = 5 + 110 + 3 + 10 = 128 ms
```

It becomes slower than original serial execution. Measure actual branch times rather than retaining unchanged-duration assumptions.

## C6 Dependency Graphs and Critical Paths

For an acyclic graph with duration t(v), unlimited resources and no scheduling overhead:

```text
E(v) = t(v)                         if v has no predecessors
E(v) = t(v) + max{E(p)}              for predecessors p
T_ideal = max{E(v)}                 over terminal nodes
```

A node waits for every predecessor; the latest determines its start. Computing E topologically gives the longest dependency path.

Queries of 40 and 70, quotation of ten and settlement of twenty yield:

```text
E_buyer = 40
E_goods = 70
E_quote = max(40, 70) + 10 = 80
E_settlement = 80 + 20 = 100
```

Scheduling, queues and retries add or change durations. Improving the 40-ms branch cannot shorten the critical 70-ms branch.

![Figure C.2 — The critical path decides the ideal completion time](../en/figures/appendices/c-critical-path.svg)

*Figure C.2 — The critical path decides the ideal completion time.*

## C7 Lower Bounds with Finite Resources

For homogeneous resource work W and k equivalent slots:

```text
T ≥ max(CP, W/k)
```

Critical-path activities cannot overlap, requiring CP. Over interval T, k slots perform at most k×T work, which must reach W.

Do not treat all network waits as CPU work or database connections as CPU slots. Model heterogeneous bottlenecks separately; thread count is not automatically k.

## C8 Latency and Throughput

Parallelism can reduce one request's time while consuming several connections. If database work capacity is fixed and work unchanged, throughput may not rise.

Under stable load and a fixed boundary, average in-flight L, throughput λ and average residence T satisfy L = λ×T. Summing occupied time over a window and averaging by requests/time explains the relationship. It requires stability, not a continually growing queue, and averages rather than high percentiles.

Measure latency, throughput, concurrency and utilization together. One-request improvement does not establish capacity.

## C9 Comparable Experiments

Keep inputs, scale, relationships, eligibility, commit guarantees, protocols and resources equal. Change only the studied factor. After warmup, alternate repeated trials to avoid cache or JIT favoring a fixed order.

Serial/parallel comparison keeps deployment unchanged; local/remote is a separate experiment. Do not simultaneously alter threads, storage, commits and rules and attribute everything to parallelism.

Observe critical paths at low load, then increase concurrency to locate queueing, rejection and saturation. Branch start/end events verify overlap. Artificial delays establish scheduling, not real workload performance.

## C10 Metrics and Reports

Keep request start/end, result, retries and branch associations. Report median and percentiles from sorted durations; nearest-rank p95 is item ceil(0.95×N), with the method stated.

Report success, business rejection, technical failure and timeout separately. Do not discard slow failures and report success averages alone. Define throughput as completed requests or successful business, and distinguish replay from new settlement.

Retain versions, build, resources, workloads, warmup, rounds, correctness, raw data and analysis. Functional regression is not this benchmark.

## C11 Remote Dependencies and Whole-Business Completion

This section asks whether valid business completes within a deadline. Eligibility rejection is not technical unavailability, and per-request completion probability is not time-based availability.

If every remote call must succeed, with Sᵢ its in-deadline success:

```text
P(completion) = P(S₁ ∩ S₂ ∩ … ∩ Sₙ)
```

Only with independence, no retry/alternative/partial-completion policy and equal p:

```text
P(completion) = pⁿ
p = 0.999, n = 20:
pⁿ ≈ 0.980189 ≈ 98.02%
```

For 0 < p < 1, each required call multiplies probability by a factor below one. This proves cost in that model, not universal incompatibility of microservice scalability and availability.

Shared networks, databases and hosts invalidate independence. Use joint probability or measurement instead. Retry, redundancy, isolation, alternatives and recovery change event definitions and structure and require new models.

## C12 What Concurrency, Merging and Local Deployment Change

Serial and parallel require the same intersection if scheduling does not change success conditions. Starting order alone does not remove branch faults. Parallelism mainly reduces time; fixed deadlines may see fewer accumulated-time timeouts, not automatic availability improvement.

Merged requests reduce communication and protocol boundaries. Multiple deltas to one executor can arrive together, reducing request-level failures and confirmation cost. The executor still must apply every change; one entry does not make internal resources infallible.

Local calculation/checks remove separate remote dependencies without changing logical service count. Host and storage still fail, requiring their own statistics. Do not replace pⁿ by p and call it measured improvement.

The book's latency mechanisms are exposed independence, quantum request merging and local small operations. They do not prove SPP fixes remote-dependency availability.

Use C9–C10 with equal guarantees/resources, measuring remote calls, timeouts and failures. Keep slow failures in statistics.

## C13 Property-Use Analysis and Multilevel Caching

### Determining Query Sets

For role R, Uses(R) includes properties read by scenarios, calculations, validations, quantum calls and bound expressions within the compilation scope. Follow calculation calls, mappings and relationships, not merely direct expressions.

Queries also locate and confirm identity and obtain saving baselines:

```text
Fields(R) = Uses(R) ∪ NeededIdentity(R) ∪ NeededBaseline(R)
```

Outputs count as use too. APP and output-protocol dependencies need analyzable implementation or explicit declarations. Without evidence, choose conservative fields rather than treating unrecognized access as absent.

Mapped attributes require source dependency sets: Buyer tier may come from a role and address from a root entity. Preserve identity/mapping/association requirements; on-demand querying is not arbitrarily skipping necessary role relationships.

Correctness requires every property to be completed from its source before use. Unloaded differs from actual null or zero. Pruning must not make defaults business facts or replace stable input participants.

### Partial Queries and Saving

Saving must not overwrite unloaded facts with defaults. Loaded-range metadata, explicit writes or another preservation mechanism can protect them; valid baselines still support versions.

Analysis, reading, mapping and saving jointly implement optimization. Fewer SELECT columns or response fields alone do not prove whole-business equivalence.

### Cache-Hit Conditions

Request caches reduce repeated scenario reads; process caches reuse stable facts across requests. Remote source facts can be locally cached then mapped.

Keys include source domain, identity and isolation conditions, not only type or incomplete numbers. Records state loaded sets. If requested fields F and cached C satisfy F ⊆ C, field coverage qualifies; otherwise fetch missing fields or refresh.

Versions, notifications or expiration offer different freshness guarantees chosen by requirements. Missing identity, technical read failure and expiry differ; old confirmation cannot be reused unconditionally.

Cache speeds retrieval, not actual quantum bounds/conservation. Display balances can be cached, while settlement uses authoritative facts. Protected ordinary transaction reads also need appropriate version, isolation and baseline conditions.

### Gains and Verification

Pruning reduces transfer, reading and mapping but does not guarantee scan time proportional to columns. Cache savings depend on hits, refresh, size and contention.

Keep roles, rules and save results fixed. Record fields, payload, source calls, hits, latency and refresh costs. Test missing dependencies, partial hits, source changes, conflicts and saving unloaded fields to ensure unchanged meaning.

These are methods and correctness conditions. They are not evidence that the current compiler already implements general field pruning or caching.

Sources: S++ concepts (maintainer reference: `../../../spp/docs/cn/concept.md`) and [deployment configuration](../references/deployment-environments-and-physical-defaults.md).


---

<a id="section-50"></a>

# Appendix D — Quantum Services and Conservation Mechanisms

Conservation, command-level bounds, atomic settlement and inverse execution are distinct obligations.

## D1 Changes as Vectors

The minimum quantum service is a pair of properties with equal opposite changes in one dimension. A larger vector can embed that pair or combine several services. State dimension differs from minimum service granularity.

For accounts A, B and C, A transfers 100 to B:

```text
x = (1000, 200, 50)
δ = (−100, +100, 0)
x' = x + δ = (900, 300, 50)
```

Coordinates identify complete participants and properties, not merely “balance.” Units and precision must agree; inventory coordinates are per goods identity.

## D2 Conservation Proof

Define total in one dimension:

```text
Q(x) = Σ xᵢ
Q(x + δ) = Σ(xᵢ + δᵢ) = Σ xᵢ + Σ δᵢ
Σ δᵢ = 0  ⇒  Q(x + δ) = Q(x)
```

Before and after totals are equal exactly when deltas sum to zero. −100 +100 +0 qualifies; debit 100 and credit 99 leave −1. A fee transferred to another account requires that real destination in the model.

This proves the applied complete vector. Crashing after debit before credit can still violate actual conservation, so joint commit is necessary.

## D3 Prove Independent Dimensions Separately

For available, reserved, sold and supply of goods P:

```text
After receipt:       (10, 0, 0, −10)
After reserving 2:    (8, 2, 0, −10)
After shipping 2:     (8, 0, 2, −10)
```

Each sums to zero. Goods Q needs a separate equation; one missing P and extra Q do not prove P correct. Money and item counts cannot be added. Exchange and unit conversion require rates, units, differences and rounding policies.

## D4 Prepared Inputs and Actual Bounds

The caller prepares fixed amount a and postsettlement bounds. Execution uses current x, not an earlier snapshot:

```text
Candidate xᵢ' = xᵢ + Σₖ δₖᵢ
Require Lᵢ ≤ xᵢ' ≤ Uᵢ
```

The sum covers every leg of the same atomic command affecting position i. Check each constrained position once against its net candidate; independent commands retain separate admission decisions. null disables the corresponding side. Participant/contract facts determine limits before invocation; execution handles dynamic balances.

Two debits of 80 may both see 100. After one leaves 20, the other's −60 candidate rejects. Checking and protected writing belong to one mechanism, not a check followed by unprotected write.

## D5 Whole-Group Settlement

Success applies the entire δ; rejection applies none of the group. Partial unfinished state must not be published as success.

A local backend can protect reads, calculate, validate and write in one database transaction. Actual connection, isolation or atomic conditions and transaction capability determine guarantees.

Cross-resource execution needs coordination/recovery. A declared boundary does not coordinate independent connections automatically. Later ordinary failure cannot locally roll back already committed quantum phases.

## D6 Merged Submission and Delta Aggregation

Prepared services have order-independent joint results under B0, so one request can carry several without sequential send-and-wait order. The executor arranges changes and common submission.

A merged request can preserve individual changes, identities, bounds and result associations. If allowed, aggregate by complete identity and dimension:

```text
A → B 100: δ₁ = (−100, +100, 0)
B → C 30:  δ₂ = (0, −30, +30)
Net δ = δ₁ + δ₂ = (−100, +70, +30)
Net sum = 0
```

Zero-sum deltas retain conservation after aggregation. Communication merging differs from netting: one request can retain original details. Per-step and net-value bounds need not agree.

From (0,0), A→B100 and B→A100 in one atomic command net zero, so the net-value lower bounds pass. Submitted as separate commands, the first debit rejects under a zero lower bound. Communication batching must not silently change command boundaries, and passing bounds does not waive other constraints.

![Figure D.1 — Netting holds inside one command, not across commands](../en/figures/appendices/d-command-boundaries.svg)

*Figure D.1 — Netting holds inside one command, not across commands.*

With n changes, fixed request overhead h and per-change transmission p:

```text
Separate communication = n × h + n × p
Merged communication = h + n × p
Fixed overhead saved = (n − 1) × h
```

Data still travels. This is not system timing prediction: size, response details, sharding and protocol affect savings. One submitted request may still cause backend cross-resource communication.

Keep duplicate detection, original interpretation and recovery evidence. Net zero does not mean no business occurred. The objective is reduced communication without altered meaning or guarantees.

## D7 Request Identity and Idempotency

Identity binds immutable amounts, endpoints, group and bounds. Successful same-identity retries return original results without reapplying δ; changed facts conflict.

Durable identity/results must relate reliably to actual writes. Crashing between balance and dedupe recording can duplicate credit; recording success first can claim a nonexistent update. Backends must resolve this commit relationship.

## D8 Why Inverse Transactions Preserve Later Changes

Original x, settled δ and later net e give:

```text
Before inverse = x + δ + e
After inverse = x + δ + e − δ = x + e
```

Thus e remains. 100 +50 +20 −50 =120; restoring 100 erases twenty.

The system automatically inverses original records without developer reverse services. It must preserve exact components and identity, additive meaning and deduplication. Assignment or irreversible external effects do not satisfy this proof.

## D9 Inverses Versus Subsequent Business

Failure recovery restores original quantum effects. Original location, inverse constraints, durable results, deduplication and recovery are system duties, with APP technical policy.

Later partial refund, reversal or fees are new business. A partial amount or deducted fee differs from −δ and needs its own eligibility/formula. Original inverse −δ must not be confused with a new δ′.

## D10 Unknown Outcomes and Retry

Disconnection after commit but before response leaves timeout with possibly changed balance. Stable-identity lookup distinguishes confirmed success, rejection, protocol-confirmed nonexecution and unknown.

Unknown does not mean unexecuted. New identity may transfer twice; immediate compensation may reverse something that never occurred. Confirm under protocol or wait for recovery evidence.

## D11 Boundaries and Implementation Coverage

|Relation|Required Actual Guarantee|
|---|---|
|LOCAL|Same JVM, actual database/schema, shared connection/commit resources|
|Non-LOCAL mixed phases|Defined quantum/ordinary order, durable outcomes and recovery|
|REQUIRED|Reuse outer boundary, no independent commit|
|REQUIRES_NEW|Independent resources/propagation and outer-failure handling|
|Unsupported propagation/protocol|Explicit build/deployment rejection, no silent weakening|

Appendices E/F describe example support. Names and passing test counts alone do not prove arbitrary resource combinations.

## D12 Value Uncertainty After Settlement and Observation

At preparation the query sees b; this request settles δ. Let C contain other changes effective before later observation. In the same additive dimension:

```text
b_observed = b + δ + Σ eⱼ    (j ∈ C)
```

Confirming δ without knowing C cannot determine the observed balance from b+δ alone. With b=1000, δ=−100 and another e=−200:

```text
Other request not effective: C = ∅, observed 900
Other request effective: C = {e}, observed 700
```

Both assume this debit settled. Superposition here is epistemic uncertainty after settlement and before observation, not two stored balances or physical probabilities/amplitudes. Confirmation does not identify every concurrent change included in observation.

For a fixed settled set:

```text
(1000 − 100) − 200 = (1000 − 200) − 100 = 700
```

This does not prove every request can settle. From 100, −80 and −30 cannot both satisfy zero lower bound. Order/arbitration can determine rejection. Candidate states pass through bounds; not every algebraic value is legal.

Confirmation answers whether this delta succeeded; observation what the property is then. A preparation query does not freeze later changes and settlement does not fix b+δ. Observations have explicit read semantics and can be followed by new changes.

Lock-read/calculate/overwrite determines a result during protection. Quantum deltas defer dynamic values and bounds to settlement. This distinction does not prove a lock-free backend: short locks, atomic conditions or coordination may still protect delta application and commit. Evidence establishes actual capability.

Sources: [quantum bounds](../references/quantum-call-bounds.md), [transaction/storage](../references/transaction-storage-v1.md), [environments](../references/deployment-environments-and-physical-defaults.md). Unresolved contracts are outside the manuscript in known issues.


---

<a id="section-51"></a>

# Appendix E — Language and Engineering Reference

This appendix is a short reference for the main language concepts, the limits of the example backend, and the commands that build and run the Petstore demo. For exact syntax, see Appendix G. Run all commands from the repository root.

## Concept Reference

|Concept|Responsibility|
|---|---|
|Entity|A thing with its own identity and storage, owned by this domain (for example `Account`)|
|Reference|An entity, role or contract of another domain, read here; the declaration names its source domain|
|Role|The identity a participant takes on in an activity (for example `Buyer`), with the facts that belong to that identity|
|Contract|The facts of one request or agreement: parties, terms and the results the scenario produces|
|take ... as|States that one participant (or several together) can play a role, and how its facts map to the role|
|play ... by|In APP: binds a role to the entity that plays it, possibly in another domain|
|short|Short names of a participant type: `short x, xs` (scalar, array)|
|find... by|Read a participant by key from other participants or a constant|
|mapsame|Inside `take`: map fields with the same name and a compatible type. It must be written; it is not the default. A quantum fact of the player is copied (its current value) into a plain role field, never the reverse|
|takeall|Inside `take`: copy all fields of the player into the role and map them|
|business|`business("...")` on a field that looks technical (such as `orderId`) states its business purpose and removes the `SPP_TECHNICAL_FIELD_NAME` warning|
|query|Loads participants from storage, so that later steps have their facts and `identify` can confirm they exist|
|check|Tests conditions with `require`; never changes any fact|
|calculate|Computes new facts in memory, such as amounts, statuses or receipts; may call other calculations; never reads or writes storage|
|update|Saves prepared facts to storage (insert, update, delete); built in for every entity|
|quantum update|The only place where `->` transfers between quantum balances are written|
|Scenario|The front-end entry point of one complete activity; it orders the atomic services|
|Scenario alias|`readonly Scenario a = b;` gives an atomic service its own front-end entry name; the target is an atomic service, never another scenario|
|`x in {A, B}`|Constant-set membership; `.empty` and `a[cond].length` on filtered collections|
|transaction ... fail|`fail { }` runs business handling after a transaction failed and the runtime has done its technical recovery|
|ResultInfo|A participant the runtime fills in for each scenario run, describing the result and any recovery; scenarios can read it, atomic services cannot take it as a parameter|

A service lists the types of its participants, each type once: `pay(Buyer, ShopOrder)`. The body uses short names, by default the type name starting with a lower-case letter (`buyer`, `shopOrder`). A call without arguments, such as `checkOrderOwner;`, binds each parameter to the caller's participant of the same type, so each type must match exactly one participant. Services have no return values; they change the facts of their participants. A single participant keeps its identity during the scenario, while the contents of a collection can change.

A failing check ends the block that directly contains it. If that block is the `transaction` block, the transaction rolls back. If the check is inside a nested `serial { }`, only the serial block is left and the transaction continues. To roll back from any depth, write `checkXXX, breakTransaction;`. The participant-execution reference defines these rules in detail; not every transaction mode supports every combination.

## Example Backend Coverage

The table lists what the example backend supports today. It does not define new concepts:

|Feature|Conditions|
|---|---|
|LOCAL|All work in one JVM, on one database and schema, sharing connections, so one commit covers everything|
|REQUIRED|Joins the outer transaction; no separate commit|
|REQUIRES_NEW|Supported when the outer and inner transactions use the same kind of local resource; the inner result commits on its own and is handled separately|
|NESTED|Rejected by the example backend|
|Bare check in parallel|What it stops is limited; put the check in a `serial` block or use a guarded call instead|
|`for (X x : xs)`|Runs in collection order; it is not parallelized automatically|
|calculate calls|A calculation may call another calculation, with no cycles and no storage or other technical effects|
|fail|Allowed on outer transactions in serial scenarios; `fail(targetContract)` chooses the contract when there are several; `fail` on nested or parallel transactions is rejected|
|Remote transaction or quantum protocol|Accepted only where real coordination and recovery exist and are tested; otherwise the build rejects it|

The execution, storage and environment references define the exact checks. The principles in the chapters say which combinations make sense; a backend must still implement them.

## Implementation References for Service Categories

|Characteristic|Source or Example|
|---|---|
|Independent concurrent queries followed by fact use|[Ordering](../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp), [payment](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp)|
|In-place completion and identity|[Query binding](../references/participant-query-binding.md), [execution](../references/spp-participant-execution.md)|
|Built-in query/update; visible scenario rules|[Implicit CRUD](../references/implicit-participant-crud.md)|
|Atomic call restrictions and calculation cycles|SppDomain (maintainer reference: `../../lang/src/main/java/com/servpp/lang/models/SppDomain.java`): validateBusinessCalculations, validateCalculationCycles|
|Calculation-only calls, no check mutation/require|BusinessCalculationValidator (maintainer reference: `../../lang/src/main/java/com/servpp/lang/models/app/expr/BusinessCalculationValidator.java`)|
|Quotation reuses line calculation|[Pricing](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp): quoteOrder and priceLine|
|Lexical checks, guards and reversal|[Execution](../references/spp-participant-execution.md), [atomics](../references/spp-atomic-services.md)|
|Record rejection after recovery|[Reservation](../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp), [system results](../references/spp-transaction-failure-handling.md)|
|Local calculation/validation generation|SppService (maintainer reference: `../../lang/src/main/java/com/servpp/lang/models/SppService.java`): isLocalService; generator (maintainer reference: `../../generator/src/main/java/com/servpp/generator/openapi/MustacheClassWriter.java`); [APP](../../demos/petstore/src/main/spp/petshop/petshop.app)|

Concurrency and local sequencing follow duties/dependencies, not automatically service categories. Local execution still accepts concurrent requests. Part I explains common arrangements, Part II costs and dependencies.

## Build and Test

```bash
mvn -pl :petstore-demo -am package -DskipTests -Dspp.environment=develop
mvn -pl :petstore-demo -am test-compile -DskipTests -Dspp.environment=testing
mvn -pl :petstore-demo -am test -Dtest=PetstoreScenarioTest -Dsurefire.failIfNoSpecifiedTests=false
```

The first two build/compile but skip running tests. The third runs selected tests. package success alone does not prove regression. Latest Petstore acceptance records provide joint-regression commands.

## Staged Checks and the Requirements View

```bash
spp-basic check --stage scenarios --source src/main/spp   # scenarios | model | flow | full
spp-basic req --source src/main/spp --lang en --out requirements.md
```

`--stage` limits the check to the layer you have written (the default `full` also validates APP and PHY). `req` generates the requirements view from the sources. Chapter 28 describes the four-stage method that uses them.

## Local Web Application

```bash
SPP_PETSTORE_JDBC_URL='jdbc:h2:file:/tmp/spp-book-develop' \
  ./demos/petstore/run-demo.sh web
```

Default port is 8086. Existing matching builds can use `SPP_DEMO_SKIP_BUILD=1`. Fixed paths retain previous data; choose paths by experimental round.

## Three-Process testing

Build testing artifacts first. Set identical caller credentials and experiment resources in all three terminals, replacing the token placeholder:

```bash
export SPP_ENVIRONMENT=testing
export SPP_DEMO_SKIP_BUILD=1
export SPP_DOMAIN_RPC_TOKEN='replace-with-session-token'
export SPP_TESTING_CUSTOMER_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-customer'
export SPP_TESTING_PRODUCT_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-product'
export SPP_TESTING_SHOP_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-shop'
export SPP_TESTING_LEDGER_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-ledger'
```

Start providers, confirm readiness, then start shop:

```bash
# Terminal 1, default port 8087
./demos/petstore/run-demo.sh web customerService
```

```bash
# Terminal 2, default port 8088
./demos/petstore/run-demo.sh web productService
```

```bash
# Terminal 3, default port 8086
./demos/petstore/run-demo.sh web petstore
```

Cross-host deployment needs endpoints and quantum resources ensuring one actual system. Identical copied H2 file-path strings do not create a shared remote database.

## Numbers and Output

SPP numeric specifications give defaults; PHY replacement and field overrides select representation, with field overrides taking precedence. Capacity is not rounding. Generated output stays in target; source in `src/main/spp`.

See [runtime instructions](../../demos/petstore/docs/running-demo.md), [launcher](../../demos/petstore/run-demo.sh), [execution](../references/spp-participant-execution.md), [numbers](../references/numeric-physical-semantics.md) and [environments](../references/deployment-environments-and-physical-defaults.md).


---

<a id="section-52"></a>

# Appendix F — Sources and Verification Evidence

This appendix lists the sources behind the book: design documents, language references, test records and line counts. For each claim it says what was measured, when, and what the evidence does not cover. Open issues between documents are tracked in the project's issue records, not in this book.

## F1 Theory and Methods

|Reference|Coverage|
|---|---|
|S++ Concepts and Applications (maintainer reference: `../../../spp/docs/cn/concept.md`)|Service model, decomposition, quantum services, polymorphism, separation and performance|
|S++ Modeling (maintainer reference: `../../../spp/docs/cn/modeling.md`)|Shop participants, identity, agreements and storage|
|Scenario Composition Design (maintainer reference: `../../scenario/docs/Composit.docx`)|Categories, dependency groups and scheduling|
|Application Framework Design (maintainer reference: `../../lang/doc/ApplicationFrame.docx`)|Runtime, technical handling and transactions|

The neighboring spp repository must be obtained separately. Relative source references require that checkout beside this repository.

## F2 Language and Engineering Specifications

|Topic|Reference|
|---|---|
|Meaning and participation|[Business model boundaries](../references/spp-business-model-boundary.md)|
|Query, identity and control|[Participant execution](../references/spp-participant-execution.md)|
|Calculation rules|[Atomic calculation](../references/atomic-calculation-services.md)|
|Representation and rounding|[Numeric semantics](../references/numeric-physical-semantics.md)|
|Quantum bounds|[Call bounds](../references/quantum-call-bounds.md)|
|Ownership, commit and recovery|[Transaction/storage](../references/transaction-storage-v1.md)|
|Environments and resources|[Deployment/physical configuration](../references/deployment-environments-and-physical-defaults.md)|

Petstore counts retain the separate baseline in F7. Bank source and newly added capabilities are checked against main revision `0fafa21d`. Specifications state goals and constraints, source expresses implementation, and runtime records evidence specific paths. No single layer replaces the others.

## F3 Petstore Functional Verification

[October 13, 2026 technical-service verification](../references/app-technical-services.md) records 1,123 passing tests: language 362, runtime 617, generator 105, Petstore 39, with zero failures, errors or skips. Coverage includes matching, compilation, phases, access rejection, observer isolation, concurrency and replay. Remote proxies use controlled transport, without real cross-JVM acceptance. The [Petstore example](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/technical-services.md) shows all-service tracing. Capability comes from main revision `65c766fc`; this book cites existing records.

[October 13 failure handling](../references/spp-transaction-failure-handling.md) records 1,104 develop tests: language 356, runtime 607, generator 105, Petstore 36, all passing without skips. [Reservation evidence](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/reservation-failure-handling.md) covers insufficient stock, ordinary-save fault and replay. Framework tests separately establish real JDBC settled inverse before fail. Petstore used LOCAL, not real distributed TCC/external quantum acceptance. These are cited records, not tests rerun for the manuscript.

[October 12 final regression](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/regression-2026-10-12-conserved-transfers.md) records 1,080 passing tests: lang 340, appframe 581, generator 105, appframe-seata 20, Petstore 34; no failures, errors or skips.

That record also covers complete Chrome flows in develop, three-JVM testing with four isolated file databases, and shop restart. After shutdown, checks compare fund totals, per-goods stock/supply and per-transaction delta sums.

Temporary log paths identify original evidence; independent environments must rerun commands to obtain their own results. [Known limitations](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/known-issues.md) cover opening retries and split zero recovery, detailed in [recovery design](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/quantum-opening-recovery.md). Functional regression is not Appendix C's serial/parallel benchmark.

## F4 Verification of the Bank Deposit Case

The bank deposit case has completed its migration to current syntax and runtime protocols. Its [production source](../../demos/bank-deposit/src/main/spp/bankdeposit) uses only SPP, APP and PHY, with no handwritten production Java. SPP does not use `try/catch/throw`; generated Java and runtime internals can still use exception handling for technical failures. Historical source remains for rule comparison, not as current executable examples.

This section checks the case against main revision `0fafa21d` and cites existing repository evidence. The manuscript update did not rerun bank tests. The [latest verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) preserves commands, results and scope by batch:

|Verification Batch|Result|Scope|
|---|---|---|
|October 13, 2026 clean develop joint regression|1,226 tests; zero failures, errors or skips|Language 366, runtime 628, generator 107, bank case 86, Petstore 39; internal recipient accounts, historical snapshots and included fault/concurrency tests|
|Subsequent testing bank regression|Split-storage checks|Separate quantum and ordinary data sources in one JVM|
|Independent reversal-preview tests|Two passing tests in each of develop and testing|No preview writes; formal reversal preserves later deposits; missing originals are rejected without side effects|
|Chinese workbench verification|Backend tests and browser flows pass in both environments|Exact decimal display, negative-amount rejection, preview, reversal, receipt lookup and mobile layout; see [workbench acceptance](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/web-workbench.md)|

Split-storage testing does not constitute complete acceptance of real network distribution, XA, Seata AT or TCC. Independent JVM restart and forced exit after confirmed settlement cover their specified persistence paths, not automatic resolution of interrupted or unknown commits. Later targeted tests must not be added together and represented as one unexecuted joint regression.

The [completion audit](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/completion-audit.md) identifies implemented scenarios, storage, transactions and technical capabilities. The [86-entry historical migration inventory](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/legacy-entry-migration.md) lists evidence, differences and unmigrated parts entry by entry. Those 86 historical entries and the 86 JUnit tests above are different measures; equal numbers do not establish one-to-one equivalence.

[Known issues](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/known-issues-latest.md) retain boundaries for committed ordinary Saga recovery, persisted pending authorization and cross-process resumption, automatic confirmation of unknown settlement, and durable auditing of every invocation. A split-storage failure can restore quantum funds while leaving ordinary committed facts. The system explicitly reports `RECOVERY_REQUIRED` and `handled=false`, not complete rollback.

[Source mapping](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/source-map.md) gives current directories and original rule locations. Source derivation, mathematical expectations, demonstration inputs, generated execution comparisons, original COBOL execution and bank-confirmed results represent different evidence levels. Case success does not establish every bank policy or original-system output equivalence.

## F5 QService References

The neighboring qservice repository's SPP boundary contract (maintainer reference: `../../../qservice/docs/spp-qservice-boundary-contract.md`) and quantum design (maintainer reference: `../../../qservice/docs/qservice-early-design.md`) describe commands, durable identities, lookup and recovery.

QService is a closed-source S++ Enterprise module. It has separate artifacts and baselines. Verify the backend protocol actually integrated; independent-project tests do not extend to arbitrary deployments.

## F6 Using Evidence

Parsing establishes accepted expression; compilation checks artifacts; runtime exercises paths; fault/restart tests cover specified recovery. Performance needs workload/resources.

For each claim, identify participants, behavior and configuration, then input, expectation, result and fault scope. These connections make conceptual arguments reviewable as engineering practice.

## F7 Petstore Code-Size Statistics

The figures in this section describe their recorded source baseline. Subsequent English/USD presentation and expanded source formatting change physical line counts; they do not retroactively change these measurements.

On October 13, 2026, source at book branch `5b9b182c` was measured; that manuscript change did not alter demo source. develop generation began with no existing generated Java directory, excluding stale files. Run at root:

```bash
mvn -pl :petstore-demo -am package -DskipTests -Dspp.environment=develop
```

Inputs are `.spp`, `.enum`, `.app` and `.phy` under `demos/petstore/src/main/spp/`; output is `.java` under `demos/petstore/target/generated-sources/openapi/src/main/java/`. Excluded are tests, pages, resources, build scripts, generator and shared runtime dependencies. Java includes both S++ and OpenAPI generation. Reproduce in a clean directory and recount after source/tool changes.

|Category|Files|Physical Lines Including Blanks/Comments|Code Lines|
|---|---:|---:|---:|
|SPP|63|1,104|999|
|Enums|2|25|18|
|APP|4|126|117|
|PHY|4|222|214|
|Inputs total|73|1,477|1,348|
|Generated Java|962|131,107|100,151|

Models account for 64,431 code lines, services 21,031, interfaces/handlers 14,535, and mapping/configuration 154. Model and request/response expansion is substantial; every line is not independently designed business logic.

This script removes blank, line-comment and block-comment lines while preserving comment symbols in strings and brace-only lines. It fits this source, not every language construct:

```python
from pathlib import Path
import re

pattern = re.compile(
    r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/'
)

def code_lines(source):
    def remove_comment(match):
        token = match.group()
        if token.startswith(("//", "/*")):
            return "\n" * token.count("\n")
        return token
    source = pattern.sub(remove_comment, source)
    return sum(bool(line.strip()) for line in source.splitlines())

source_root = Path("demos/petstore/src/main/spp")
java_root = Path("demos/petstore/target/generated-sources/openapi/src/main/java")
for suffix in (".spp", ".enum", ".app", ".phy", ".java"):
    root = java_root if suffix == ".java" else source_root
    files = sorted(root.rglob("*" + suffix))
    sources = [path.read_text(encoding="utf-8") for path in files]
    print(suffix, len(files),
          sum(len(source.splitlines()) for source in sources),
          sum(code_lines(source) for source in sources))
```

SPP can place multiple declarations/calls on one line, while Java formatting, accessors and request/response types expand lines. This is version-specific scale, not a universal expressiveness, productivity or speed ratio. Exact handwritten Java comparison requires an independent implementation with equivalent business, capability and acceptance.

A comparable hand-written implementation was not measured.

## F8 Recorded Tests by Target

Recorded test runs use different suites across targets. CardDemo passed 4,404 native tests, GENAPP passed 842 and bank deposit passed 90. Petstore ran 42 native tests with one skipped. See the individual run records for target-specific coverage.

At 79f6e73, the Community credit card project contains 24 domain packages and 230 scenarios. Its repository reports 635 passing cases from 62 test files on each of native Java, Spring Boot with MyBatis and TypeScript with PostgreSQL. The Enterprise adapter package is separate.

## F9 Open-Source Slice Demos

The eleven recorded slices contain 153,513 comparison units and 1,784,779 field checks. Units include individual eShop steps. No differences remain unexplained. The comparisons include classified departures. The per-slice figures, pinned commits and out-of-scope parts are in the downloadable `oss-slices.csv` on the Performance and test data page. The public examples repository includes the comparison drivers and recorded results.

|Upstream project|Demo directory|License|Slice|Comparison units|
|---|---|---|---|---|
|Apache Fineract|[`demos/fineract`](https://github.com/lidonge/spp-examples/tree/main/demos/fineract)|Apache-2.0|Loan repayment schedule generation|2,880|
|Kill Bill|[`demos/killbill`](https://github.com/lidonge/spp-examples/tree/main/demos/killbill)|Apache-2.0|Recurring and fixed invoice items, proration|7,697|
|Formance Ledger and Numscript|[`demos/formance`](https://github.com/lidonge/spp-examples/tree/main/demos/formance)|MIT|Numscript posting semantics|7,620|
|eShop Ordering.Domain|[`demos/eshop`](https://github.com/lidonge/spp-examples/tree/main/demos/eshop)|MIT|Order, order item and buyer aggregates|69,669 steps|
|Apache OFBiz manufacturing|[`demos/ofbiz-bom`](https://github.com/lidonge/spp-examples/tree/main/demos/ofbiz-bom)|Apache-2.0|Bill of materials explosion|9,800|
|Solidus|[`demos/solidus`](https://github.com/lidonge/spp-examples/tree/main/demos/solidus)|BSD-3-Clause|Promotion calculators, default tax, eligibility rules|9,000|
|Hyperswitch|[`demos/hyperswitch`](https://github.com/lidonge/spp-examples/tree/main/demos/hyperswitch)|Apache-2.0|Amount conversion, surcharges, status rules|29,041|
|Cbox Tax|[`demos/cbox-tax`](https://github.com/lidonge/spp-examples/tree/main/demos/cbox-tax)|MIT|EU VAT place of supply, rate bands, invoice rounding|3,840|
|Kamra PMS|[`demos/kamra-pms`](https://github.com/lidonge/spp-examples/tree/main/demos/kamra-pms)|Apache-2.0|Hotel inventory, pricing, cancellation fees, folio|4,846|
|LoyaltyOS|[`demos/loyaltyos`](https://github.com/lidonge/spp-examples/tree/main/demos/loyaltyos)|MIT|Points earn, redeem, expire, reverse|4,800|
|ClaimPilot|[`demos/claimpilot`](https://github.com/lidonge/spp-examples/tree/main/demos/claimpilot)|MIT|Insurance rating, endorsement planning, claim handling|4,320|

These are differential tests on seeded grids. They are evidence, not a proof of equivalence.

---

<a id="section-53"></a>

# Appendix G — S++ Language Quick Reference (Release 26.12 "Altair")

This appendix is a compact reference for the language as the 26.12 compiler accepts it. Every example in it compiles with the 26.12 compiler (checked with `spp-basic check` on the Basic main at `3b233968`). A construct that is not listed here is not promised: check it with the compiler before relying on it. The chapters explain why the language is shaped this way; this appendix says what to write.

## G1 Files and Declarations

A domain has three files, each starting `domain x;`: `.spp` (business), `.app` (technical mapping) and `.phy` (facilities).

|Construct|Example|
|---|---|
|Entity (stored, has identity)|`Entity Account short account, accounts { String code; decimal(15,2) balance; }`|
|Role (field-less roles take their facts from the player)|`Role Origin short origin;` and `Role View { String code; }`|
|Contract (request and agreement facts)|`Contract Transfer short transfer { long amount; }`|
|Reference (another domain's entity, read-only)|`Reference BillingAccount from cardbilling.BillingAccount { String accountId; }`|
|Enum (`other` keeps an unknown raw code)|`Enum Rej { NOT_FOUND: "E01", BAD, ODD: other }`|
|Constant|`const int LIMIT = 10;`|
|Check (`require`, never changes facts)|`atomic check present(Account) { require(account, Rej.NOT_FOUND); }`|
|Calculate (changes in-memory facts)|`atomic calculate bump(Account) { account.balance += 1; }`|
|Query (bodyless, APP binds it)|`atomic query listAccounts(Account, Account[]);`|
|Implicit CRUD (every Entity has it, never declare it)|`findAccount`, `insertAccount`, `updateAccount`, `deleteAccount`|
|Quantum update (the only place for `->`)|`quantum update move(Origin, Dest, Transfer) { origin.cash -> dest.cash : transfer.amount; }`|
|Prefab function (a pure numeric rule for transfer amounts, Chapter 20)|`prefab decimal(18,2) feeWithMinimum(decimal amount, decimal rate, decimal minimum) { return max((amount * rate).roundHalfUp(2), minimum); }`|
|Scenario (front-end entry, orchestration only)|`Scenario pay(Account, Req) { findAccount by req; identify(account); transaction { updateAccount; } }`|
|Read-only scenario|`readonly Scenario showAccount(Account, Req) { findAccount by req; identify(account); }`|
|Scenario alias|`Scenario applyPromotion = flatPercentItemTotal;` exposes one atomic service of the same domain as a scenario|

Parameters are **types only**. `f(Account, Req)` is legal; the body uses the short name, which defaults to the lower-camel type name (arrays add `s`). `f(Account a)` and `f(Account, Account)` are errors: model a second participant of the same type as a Role (`take Account as Dest;`). A scenario that updates needs a `Contract` participant. A scenario cannot loop, and service and type names that differ only in the case of the first letter clash.

Scenarios are serial by default; write `Scenario parallel name(...)` only for a parallel one. Control forms inside a scenario are `if ... else`, `serial { }`, `parallel { }`, `transaction { }`, `transaction REQUIRES_NEW { } fail { }` and the guarded call `present { updateAccount; };`. A failing plain check directly inside `transaction { }` rolls it back; `present, breakTransaction;` rolls back from any depth.

Keyed reads use participant short names:

|Form|Meaning|
|---|---|
|`findAccount by req;`|The key fields flow from the participant through `take`; APP declares the primary key|
|`findX by a, b.field = CONST;`|Keys from several participants and a constant|
|`findAccount by account.code = "X";`|A literal key|
|`repository ticket where (owner.email == search.email) using records byOwner;`|APP: a query key may be a performer fact or a reference path; declare the indexes (Chapter 12)|
|`unique findAccount by req else Rej.BAD;`|Exactly one row, otherwise the named rejection|

### A complete minimal domain

The three files below compile together. They declare one quantum update with two transfers (one debit with several credits is several transfers, one per line) and the scenario that calls it.

```spp
domain ledger;
Entity Account { String code; String owner; quantum long cash; quantum long hold; }
Role Origin short origin;   Role Dest short dest;
take Account as Origin;     take Account as Dest;
Contract Transfer short transfer { long amount; }
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.hold -> origin.hold : transfer.amount;
}
Scenario transferCash(Origin, Dest, Transfer) {
    transaction { move bounds { origin.cash: [0, null]; dest.hold: [0, null]; }; }
}
```

```app
domain ledger;
application basicLedger { environment develop { deploy ledger; transactions { mode: LOCAL; resource: ledgerResource; } } }
tables entities { table ACCOUNT(Account) { primarykey(Account.code); index byOwner(Account.owner); } }
transactions { default at resource ledgerResource; }
scope { local { repository account where (code == account.code) using records findAccount; } }
play Origin by ledger.Account { code = code; cash = cash; hold = hold; }
play Dest by ledger.Account { code = code; cash = cash; hold = hold; }
```

```phy
domain ledger;
phy { environment develop {
    repository records { adapter jdbcObjectRepository; config default = true; config appDdlTables = true;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; config table = "records"; }
    backend ledgerDb { adapter localJdbc; at ledgerResource; repository records; quantumStore q;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
    quantumStore q { adapter jdbcQuantum; config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver";
        config journalStore = "com.servpp.service.transaction.JdbcQuantumJournalStore"; config journalTable = "journal"; config valueTable = "vals"; }
} }
```

## G2 Types and Literals

|Type or literal|Notes|
|---|---|
|`int`, `long`, `boolean`, `decimal`|Integers `12`, `1_000`; decimals `0.5`, `3.0`; a sign only on a `const`|
|`String`, `String(10)`, `"x"`|`BLANK` is the abstract empty text: `x == BLANK`, `x = BLANK` or `x.isBlank`; APP decides padding|
|`decimal(15,2)`, `decimal(15,0,DOWN)`|Scale and rounding are declared on the field or local; a plain `a / b` rounds once on assignment|
|`Date`, `DateTime`|Dates use operators (G3). Literals `Date("2026-12-10")` and `Date(2026, 12, 10)`; `isDate(y, m, d)` tests parts without rejecting. `DateTime` is a UTC instant: literal `DateTime("2026-12-10T10:00:00Z")`, units `hours`, `minutes`, `seconds`, `days`; the difference of two instants is floored, a `Date` difference is truncated (Chapter 16, "Instants: DateTime")|
|`quantum long x`, `quantum decimal(16,0) x`|Changed only by `->`|
|`T[]`|Arrays of participants, numbers, Strings and enums|
|Nullable numeric field|`int? count;`, `long? quota;`, `decimal(15,2)? amount;`. APP may also declare `nullable Rate.amount, Rate.quota;`.|
|Enum member|`Rej.BAD` and `Rej(text)`. In `Enum Rej { BAD, UNKNOWN: other, MISSING: null }`, unknown codes keep their wire value and null selects `MISSING`. With only `: other`, null selects that member too. A member named `OTHER` alone has no fallback effect.|
|Enum with values|`Enum Period(int months, int days) { MONTHLY(1, 0), WEEKLY(0, 7) }`; `p.months` reads that member's value from a compile-time table|

These forms were removed in 26.12 and the compiler reports `SPP_LEGACY_SYNTAX` for them: the types `short float double char BigInteger BigDecimal`; hexadecimal, octal and binary literals, the `L` suffix, `1e3`, `.5` and `'a'`; bit operators and `++`/`--` (write `x += 1`); 8-digit integers as dates and the helpers `isGregorianDate dateYear dateMonth dateDay dateEpochDay addUtcMonths` (keep a `Date` field and write `d.year`, `d.month`, `d.day`, `d + n months`); `isAsciiDigits` and `parseUnsignedInteger` (write `s.isDigital`, `#s`); `pick`, `copy(x)`, `append(xs, x)`, `abs(x)`, `floor(x)`, `x.round(n)` and `|x|` (use the member forms in G3); `TypeName.field` for a participant (use the short name); and the filter `[a = b]` (write `==`). The migration tool `spp-migrate` reports these calls.

```spp
domain datesdemo;
Enum Period(int months, int days) { MONTHLY(1, 0), WEEKLY(0, 7) }
Role Plan { Period period; int months; Date start; Date due; String note; boolean blank; boolean late; }
atomic calculate describe(Plan) {
    plan.months = plan.period.months;
    plan.due = plan.start + 2 months;
    plan.late = plan.due > Date("2026-12-31") || plan.due > Date(2026, 12, 10);
    plan.blank = plan.note.isBlank;
}
```

## G3 Operators

There is no function library: text, dates and math are operators.

|Group|Forms|
|---|---|
|Arithmetic|`+ - * / %`, `x ^ 2` (power, right associative: `2 ^ 3 ^ 2` is 512; `x ^ 0.5` is a root), `x.ln`, `x.abs`, `x.sign`, `x.floor`, `x.ceil`, `x.roundDown(n)`, `x.roundUp(n)`, `x.roundHalfUp(n)`, `x.roundHalfEven(n)`, `x.clamp(lo, hi)`, `e`, `min(a, b)`, `max(a, b)`, `+= -= *= /=`. Results are deterministic decimals|
|Compare and logic|`== != < <= > >=`, `&& \|\| !`, `c ? a : b`, `a ~= b` (Strings, ASCII case ignored)|
|Membership|`x in arr` (numbers, Strings, enums), `s in t` (substring), `d in [d1, d2]` (Date only, inclusive; for numbers write `n >= 1 && n <= 5`)|
|Constant set|`x in {A, B, C}` and `x not in {A, B, C}`: elements are enum values, literals or named constants of x's type; an equality chain is emitted|
|Array filter|`lines[status == Status.OPEN]`: inside `[]` a bare name is an element field and `==` is the only equality|
|Filter terminals|`.first`, `.last` (no value when nothing matches), `.one` (exactly one, else rejected), `.exists`, `.empty`, `.length`|
|Projection and aggregates|`lines.amount` (array of the field), `lines[cond].amount.sum` (exact decimal, 0 when empty), `.min`, `.max` (no value when empty: guard with `.exists`). Every chain is one loop|
|String|`s<i>` one character, `s<i:j>` from i inclusive to j exclusive, `s<:j>`, `s<i:>`, `s.length`, `a + b`, `s.isDigital`, `#s` (text as number), `s.isBlank`, `s.lower`, `s.upper`|
|Date|`d + 5 days`, `d - 2 months`, `d + 1 year`, `(b - a) / 1 day` (or `month`, `year`), `d.monthEnd`, `d.monthStart`, `d.yearEnd`, `d.daysInMonth`, `d.year`, `d.month`, `d.day`, `d.dayOfWeek`, `d.isLeapYear`|
|Array|`xs.length`, `xs += {amount: 5, code: "FEE"}` (new element, other fields default, quantum fields 0), `xs += x`, `xs -= x`, `x.copy` (snapshot), `for (Line l : xs) { }`, position `xs[i]` (from 0)|
|Flow in a calculate|`long n = 0;`, `Line l = new Line();`, `if else while for switch break continue`|

```spp
domain opsdemo;
Enum Status { OPEN, DONE }
Role Line { Status status; decimal(15,2) amount; String code; }
Contract Doc { Line[] lines; String text; String name; decimal(15,2) total; decimal(15,2) biggest; int count; String head; String mid; long number; boolean hasOpen; boolean match; }
atomic calculate sample(Doc) {
    doc.total = doc.lines[status == Status.OPEN].amount.sum;
    if (doc.lines[status == Status.OPEN].exists) { doc.biggest = doc.lines[status == Status.OPEN].amount.max; }
    doc.count = doc.lines.length;
    doc.hasOpen = doc.lines[0].status in {Status.OPEN};
    doc.head = doc.text<:3>;
    doc.mid = doc.text<1:3>;
    if (doc.text.isDigital) { doc.number = #doc.text; }
    doc.match = doc.name ~= "abc" && doc.text in doc.name;
    doc.lines += {amount: 5, code: "FEE"};
}
```

`s<i>` and `s<i:j>` are String operators (zero-based code points; out of range rejects `SPP_TEXT_RANGE`); arrays have no slice. Write a space in `s<i> == t`. `#s` rejects `SPP_TEXT_NOT_NUMBER` unless guarded by `s.isDigital`. `s.lower` and `s.upper` return the text with the ASCII letters A-Z (or a-z) converted and every other character, including accented letters, `ß` and Chinese, unchanged, as `a ~= b` ignores ASCII case only; an unset text is the empty text, as for `s.length`. A date needs a unit: `d + 5`, `5 days + d` and `d += 5 days` are errors, and string and date operators are compile errors in quantum amounts. The brackets of `xs[...]` hold a filter when the expression is boolean and a position when it is a number; a position outside the array rejects `SPP_ARRAY_RANGE`, so test `xs.length` first. `xs[i] = v` is not supported.

Absent values: `d == null` and `x != null` work, also inside a filter (`xs[note != null]`); dates accept only `==` and `!=`; an unset `boolean` is `false`; a missing number defaults to `0` unless its field has `?`, which preserves null for requests, stored rows and list literals; a list left out of a request is an empty list, never null.

## G4 Data Idioms

|Need|Write|
|---|---|
|Project a participant|`take Account as View { mapsame; }` then `View v = account;`|
|Rename or compute while mapping|`take Req as Account { String code = acctCode; }`|
|Capture and restore a scalar|`take Account as Image { mapsame; }` and `take Image as Account { mapsame; }`, then `image = account;`|
|All source facts plus your own|`take Funds as Wallet { takeall; quantum long amount; }`|
|Append a line|`page.lines += {debit: 1.00};`|
|One element by key|`items[acct == "A"].one`, or `.first` and `.last`|
|Keys from other participants|`findAccount by selection, pub;`|
|Call a calculate per element|`for (Item i : cart.items) { priceItem(i); }`: a loop variable is passed explicitly|
|Rejection code|`require(c, Rej.BAD)` or an enum value; never a string|
|Persist|`transaction { insertPayment; updateAccount; deleteAccount; }`|
|Explain a technical-looking field|`business("Transaction number from the channel") String transactionId;` removes the `SPP_TECHNICAL_FIELD_NAME` warning|

The same idioms in one compiled domain:

```spp
domain idiomdemo;
Entity Account short account { String code; String owner; decimal(15,2) balance; }
Role View { String code; String owner; }
take Account as View { mapsame; }
Role Image { String code; String owner; decimal(15,2) balance; }
take Account as Image { mapsame; }
take Image as Account { mapsame; }
Role Line { String code; decimal(15,2) debit; }
take Account as Line { mapsame; }
Contract Page { Line[] lines; View shown; }
Role Item { int qty; decimal(15,2) amount; }
Contract Cart { Item[] items; }
atomic calculate priceItem(Item) { item.amount = item.qty * 2.00; }
atomic calculate show(Account, Page, Image) {
    View v = account;
    image = account;
    account = image;
    page.lines += {debit: 1.00};
    Line line = account;
    page.lines += line;
}
atomic calculate priceAll(Cart) {
    for (Item i : cart.items) { priceItem(i); }
}
```

## G5 Quantum Rules

- `a -> b : x` is the only way to change a quantum field. `=` and `+=` on one are compile errors.
- `->` is legal only inside a `quantum update`: not in a calculate (`QUANTUM_TRANSFER_IN_CALCULATE`) and not in a scenario. A calculate computes the amounts into facts, the quantum update moves them and the scenario calls the update inside `transaction { }`.
- A multi-leg movement is several transfers, one per line. There is no multi-leg syntax.
- One update is one command and every read sees the positions as they were when it started. An earlier transfer of the same update does not change what a later statement reads. To act on the result of a transfer, read it after the update. Inside the update only transfers, the control flow that selects them, block-local variables and new rows that are transfer endpoints are allowed; any other statement is reported as `QUANTUM_UPDATE_STATEMENT` (a migration warning by default, and such a body keeps the earlier running reads). Block-local variables read their own running value, and a top-level `check(expr)` constraint is evaluated after the update's transfers are staged and before they are booked. An amount or a condition must not read a position the same update transfers (from 27.01, any position at all, transferred or not; see G8), directly or through a block-local variable: `a -> b : a / 2; a -> c : a / 2;` is ambiguous (a snapshot gives `c` half of the original, a sequential read a quarter). Amounts are parameters or results computed before the transaction (compile error `QUANTUM_AMOUNT_READS_POSITION`).
- A store that supports balance-dependent transfer amounts evaluates them against the command-start values. The typed and logical QService vote paths carry fixed deltas. A hosted (push) group always runs in primary-space mode: the primary space evaluates the expression and the other spaces apply its transfer groups, because vote mode is refused for hosted groups. Chapter 20 lists the supported amount expressions and `SPP_QUANTUM_AMOUNT_UNSUPPORTED`.
- Every debited position needs a call-site bound, `bounds { origin.cash: [0, null]; }`, where `[null, null]` means unlimited. Without it the compiler reports `SPP_QUANTUM_BOUND_REQUIRED`.
- Reads and calculations that prepare inputs run before the transaction. A calculation followed by a quantum update on the same path inside the transaction raises `CALC_BEFORE_QUANTUM` (a migration warning by default; `-Dspp.rule.CALC_BEFORE_QUANTUM=error` makes it an error).
- `SPP_XA_MULTI_DATASOURCE` reports a Community AT or XA block that requires writes through more than one data source. Use one data source or an S++ Enterprise transaction coordinator (Chapter 19).
- Two positions of one entity are two Roles of it. The same endpoint on both sides is an error; different fields of one object are fine (`origin.cash -> origin.hold`).
- Across domains the provider domain owns the position. The consumer declares a field-less role and plays it in APP, so one update moves both domains' quanta and is checked as a whole.
- A LOCAL rollback discards uncommitted changes. In split storage, recovery can require a reverse transfer for a committed quantum movement. A committed hosted push can survive failure of a mixed block (Chapter 19). A business reversal (冲正) is its own quantum update with the arrows flipped.

```spp
domain quantumdemo;
Entity Account { String code; quantum long cash; quantum long hold; }
Role Origin short origin;   Role Dest short dest;
take Account as Origin;     take Account as Dest;
Contract Transfer short transfer { long amount; }
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.hold -> origin.hold : transfer.amount;
}
quantum update payBack(Origin, Dest, Transfer) {
    dest.cash -> origin.cash : transfer.amount;
}
```

## G6 Service Call Rules

The compiler enforces these rules.

- Only the front end calls scenarios. A scenario never calls a scenario and there are no helper scenarios.
- A scenario calls atomic services. Atomic services never call each other, except that a calculate may call a calculate.
- There is no query inside a loop and no loop in a scenario: read the set with an array query and loop in a calculate.
- There is no bare database operation, in the domain or across domains. Reads and writes go through the owning domain's atomic service or implicit CRUD.
- `require` belongs in `atomic check`. A quantum update takes only `check(expr)` on a quantum attribute.
- Aggregates, history and summaries are `atomic query` services that APP maps to SQL (`query totals using mybatis "mappers/x.xml#totals" totalsFor;`), never a calculate over found rows.

## G7 Names

Keywords are contextual. Every keyword (`domain const Enum Entity Reference Role Contract from business String short take as takeall mapsame Scenario serial parallel atomic quantum query check calculate update insert delete require if else while for switch case default break continue new transaction REQUIRED REQUIRES_NEW NESTED identify bounds other boolean int long decimal`) is a legal field, local, member and argument name, yet it still starts a declaration or statement where one is expected, so a type or service cannot be named after one. Still reserved are the literals `null true false` and a field named `class`. Names are escaped for the target language and quoted for SQL, so words such as `order`, `group` and `value` are fine as field names.

## G8 Changes in 27.01

- An amount or a condition in a quantum update may not read any quantum position, transferred or not (`QUANTUM_AMOUNT_READS_POSITION`, an error by default). In 26.12 a position the update did not transfer could be read. Compute such values before the transaction.
- A calculation before a quantum update inside a transaction is reported as `CALC_BEFORE_QUANTUM` (a warning by default, an error with `-Dspp.rule.CALC_BEFORE_QUANTUM=error`).
- A top-level `check(...)` in a quantum update is evaluated after the transfers are staged and before they are booked. A body with statements other than transfers is reported as `QUANTUM_UPDATE_STATEMENT` and keeps the earlier running reads until it is migrated.
- Every hosted (push) group runs in primary-space mode; vote mode is refused for it.
- A missing value in `.min`, `.max` or `.first.field` assigns null to an optional number and zero to an ordinary one.

---

<a id="section-54"></a>

# Appendix H — Emit Targets, APP Keys and Implementation Bindings (Release 26.12 "Altair")

This appendix collects the technical choices that change how a domain runs without changing what it means. Business SPP never changes for them. They are made in three places: the build target on the command line, APP keys and bindings, and PHY facilities. One rule governs all of them: **the compiler has no hidden switches**. It applies no optimisation that APP did not select. If you leave a key out, the generated output is byte-identical to the output of a source that never mentioned the key.

## H1 Choosing an Emit Target

The compiler reads one business source and emits one of three things (Chapter 22). The choice follows what you need to own afterwards.

|You need|Choose|Command|
|---|---|---|
|The full S++ runtime: several domains in one application, role performers, hosted services, the native test runner, every APP feature|Native (S++ Community)|`mvn` build of the generated sources, or `spp build` without `--target`|
|A standalone Java project that maintainers can extend in Spring and MyBatis, with no S++ runtime library|`spring-mybatis`|`spp build --target spring-mybatis --source src/main/spp --out target/spring-app --group-id com.example --package com.example.shop`|
|A standalone Node 22 project on PostgreSQL 16, with no S++ runtime|`ts-nest`|`spp build --target ts-nest --source src/main/spp --tests src/test/spp --out target/nest`|
|Several processes, distributed transactions or QService|S++ Enterprise (any target)|PHY chooses the technology; asking a target for it without Enterprise fails with `SPRING_TARGET_ENTERPRISE_REQUIRED` or `TS_TARGET_ENTERPRISE_REQUIRED`|

Rules that hold for every target:

- The target lowers each construct independently (a `check`, a `calculate`, a role projection, a date or decimal operation). It never reinterprets the business meaning.
- A construct a target cannot yet express is a build error that names it. A half-translated project is never published.
- In S++ Community, Spring and TypeScript run in one process with LOCAL transactions on one database; S++ Enterprise adds SAGA with the unified QService store for Spring (see H9). A quantum update becomes one local database transaction: rows are locked in a fixed order, the final balance of each position is checked against its bounds, and the writes and the transfer journal are committed together.
- Spring and TypeScript lower only transfers, `if`, `each`, `pick`, blocks and a top-level `check(...)` inside a quantum update. A quantum update that also assigns facts, creates participants, or appends to collections (as an order-matching engine does) is reported by the compiler as `QUANTUM_UPDATE_STATEMENT` (a migration warning by default); these two targets cannot lower it and stop the build with an error that names the statement and the quantum update. Compute those facts in a calculate before or after the update, or use the native target.
- On Spring and TypeScript a foreign key to a composite key gets one column per key part; a quantum leg on a composite-key row names every key part, and the transfer journal uses the same row name as the native runtime; several PHY repositories are accepted when they share the one JDBC datasource; a stored scalar array is one JSON `TEXT` column.
- A target translates the `.spptest` files, so the same cases run against each backend and compare HTTP status, reply, rejection and database state. The Nest target runs its Vitest suite with four workers so that PostgreSQL schema locks are not exhausted.
- An APP query may use a performer fact or a reference path as its key (`owner.email == search.email`): native, Spring and TypeScript support a local foreign key or a mapped performer key (equality and `in`); an external or independent performer path is supported by the native runtime only, and TypeScript reports `TS_TARGET_UNSUPPORTED` for it. A transfer in a branch that is skipped needs no identity of its players on any target, and on Spring a composite key that is not complete names no row until its transfer executes. Role players with a composite key work on every target, TypeScript included.
- Spring: a MyBatis query mapper named in APP must be under the `--source` directory.
- OpenAPI: `@parameter(tag=...)` regroups operations; derived request bodies are grouped per participant, and `@payload` keeps a flat mapping (Chapter 22). A scenario may be listed in several `@parameter`/`@payload` blocks, one operation per block (`<scenario>_2`, ...); two blocks with the same method and path are a compile error. Spring and Nest need an explicit `path` and `@payload` request on each further block, and accept explicit routes to scenarios with collection participants (Chapter 22).
- Rules change in the S++ source, never in generated files.

Build the compiler on JDK 25. The Spring target emits Java 21 bytecode by default.

## H2 Where a Technical Choice Lives

|Choice|Layer|Form|
|---|---|---|
|How a collection or row store is implemented|APP|`bind Owner.field implementation "class" { key: "value"; };`|
|How a decimal is stored|APP|`decimal Type.field as long(P,S);`|
|Hosted (QService) optimisation|APP|`hosted.<name> = <value>;`|
|Concurrency control of a table|APP|`concurrency: snapshot;` inside the table|
|PostgreSQL storage parameters of a table|APP|`storage: fillfactor=70, autovacuum_vacuum_threshold=200;` inside the table|
|Which indexes a table has|APP|`index name(a, b);` : exactly the declared indexes, none derived|
|Scenario code path|APP|`scenarioPath: straight;` or `scenarioPath: direct;`|
|Which environment is built|Command line or property|`--environment name`, or `-Dspp.environment=name`|
|Pooling and statement caches of a JDBC resource|PHY|`config connectionPool = "true";` and similar keys on the backend or repository|

A new optimisation is added as a documented key or an `implementation` binding, never as a switch inside the compiler.

## H3 Implementation Bindings for Collections and Rows

Every collection declared in SPP, such as `BookQueue[] bids ordered by price unique;`, has a default implementation (an ordered FIFO ring). APP can bind it to another class. The results must be identical for valid input.

```spp
domain exchange;
Entity MarketAccount short market {
    String(16) symbol;
    quantum decimal(32,14) cash;
    BookQueue[] bids ordered by price unique;
    BookQueue[] asks ordered by price unique;
    QueueItem[] fresh;
}
Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
    retire when items.length == 0;
}
Role QueueItem {
    long acceptNo;
    quantum decimal(18,10) qty;
}
Entity Position { String code; quantum decimal(32,14) balance; }
```

```app
domain exchange;
decimal Position.balance as long(19,10);
bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind MarketAccount.asks implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind BookQueue.items    implementation "spp.lib.MonotonicFifoRing" { capacity: "64"; };
bind MarketAccount.fresh : ring;
bind Position rows implementation "spp.lib.LongColumnStore" { columns: "balance"; capacity: "4096"; };
```

- `implementation` names a class with a public no-argument constructor that implements `spp.lib.SppCollection<E>`. The block `{ key: "value"; }` goes to the class uninterpreted.
- `bind MarketAccount.fresh : ring;` selects the default ring without generating a collection interface.
- A collection bound with `implementation` gets a generated Java interface named `<Owner><Field>Collection` that carries the binding. A hand-written class may implement it.
- The system library `spp.lib` holds `MonotonicFifoRing` (the order key only grows, every insert is an append, a lower key fails with `SPP_COLLECTION_NOT_MONOTONIC`), `SteppedOrderedMap` (a unique decimal key on a grid is addressed directly, any other key goes to a sorted fallback, so it is correct for any keys) and `LongColumnStore` (fixed-capacity 64-bit fields with reusable row positions).
- A ladder (`SteppedOrderedMap`) holding queues (`MonotonicFifoRing`) lets the hosted lane store the book as per-level rings of record words. Size the heap for each executor’s active levels and queue capacities. Each replica has its own rings. The ladder’s `slots` sets the initial price directory and the queue’s `capacity` sets the initial slots per level ring. The compiler chooses by capability, never by class name or business field name. All bound ladders share `step`, `low` and `slots`; the queue takes `capacity` and the layout hints `layoutCold`, `layoutColdArrays`, `layoutOrderIndex`, `layoutOrderIndexCapacity` and `layoutRingGrowth`.
- `bind Type rows implementation ...` binds the row store of a participant. Each column must be a scalar quantum decimal with explicit 64-bit storage. A full store fails with `PUSH_ROW_COLUMNS_FULL`.
- [Appendix I](#section-55) shows how to write your own collection or row-store class, test it against the default and bind it, with S++ Exchange as the worked example.

## H4 Decimal Storage

`decimal Type.field, Type.other as long(P,S);` stores each named field in one 64-bit word at scale `S` (`P` at most 18, or 19 for the full signed range). Moves between two such fields use one word update per side. Omitted, the field keeps its declared representation. The default for all decimals of a domain can be declared with `decimal default (32,14) as long128;`, with narrower overrides such as `decimal (18,10) as long;`. The 64-bit declaration is the base for columnar rows and static-book slots.

## H5 Hosted Keys

On QService main after 26.12.1, check `error.code` even when the hosted push response has HTTP status 200. If it carries `IDEMPOTENCY_IN_DOUBT`, resend with the same request key. If it carries `HOSTED_STALE_GENERATION`, resend that same key to the new primary. The envelope includes the original `key`.

A hosted setting is one line in APP: `hosted.` followed by a dotted name, `=`, a value and `;`. An unknown key under the prefix is a generation error. The supported keys are:

|Key|Values (default first)|Effect|
|---|---|---|
|`hosted.reports`|`rows`, `tuples`|Report rows are written as fixed tuples in per-round buffers|
|`hosted.reports.async`|`false`, `true`|A report thread encodes replies from committed outputs|
|`hosted.lanes.fused`|`false`, `true`|The round reads only the lane participants it needs|
|`hosted.calls.typed`|`true`, `false`|Typed lane entry per service|
|`hosted.entry.cells`|`Type.field, ...` (empty)|Folded per-caller cells for clearing fields|
|`hosted.matcher.idle`|`spinThenPark`, `spin`|Matcher thread idling; scheduling only|
|`hosted.rollback`|`journal`, `reverse`|Rollback by reverse transfer on the typed matching path|
|`hosted.reconcile.fresh`|`array`, `single`|One hidden slot instead of the unordered fresh array|
|`hosted.atomic.typedTransfers`|`false`, `true`|Typed code for 64-bit quantum moves on the matching thread|
|`hosted.atomic.coalesceCredits`|`false`, `true`|Sums the deferred credits of one command per row and field; needs `typedTransfers`|

Since hosted interface version 2 the space holds every quantum value, and each quantum move is one transfer by ordinal. `hosted.atomic.typedTransfers`, `hosted.atomic.coalesceCredits`, `hosted.entry.cells`, the quantum half of `hosted.rollback = reverse`, quantum columns of a row binding and static-book slot words for quantum fields are still read and their preconditions checked, but they no longer change quantum code: each one that is set warns `PUSH_APP_KEY_NO_EFFECT` at generation. Remeasure any tuning that depended on them.

Each key has preconditions (for example, lanes need the typed static book) and a semantic guarantee: the same results, replies and committed state as without the key. Some keys measured no gain on the measured hardware and are kept off by default. The former `hosted.book.*` and `hosted.rows.*` keys no longer exist; the geometry now comes from the bindings in H3 and an explicit old key is a compile error.

Hosted pushdown is a QService (S++ Enterprise) feature. S++ Community runs the same services through its general translation with the same semantics.

### Placing the matcher and its ingress lanes

Lanes (`hosted.lanes.capacity`) and the matcher are threads, and where the operating system runs them matters on machines whose last-level cache (L3) is split into groups of cores. AMD EPYC and Ryzen server parts are the common case. On the Zen 5 server parts we tested, one L3 group has 8 cores.

- **Keep the matcher thread and its ingress lanes in one L3 group.** An order that a lane wrote is read by the matcher straight from the shared cache. When a lane runs in another group, every order crosses between caches and the matcher's cost per order rises.
- **Do not add lanes beyond what the group holds.** One lane already accepts orders much faster than one matcher can finish them, so a handful of lanes is enough: about 6 on a Zen 5 group of 8 cores, which leaves room for the matcher, the report thread and the log hand-off thread. More lanes raise how fast orders are accepted but not how many are completed, and once a lane no longer fits in the matcher's group, completed throughput falls.
- **Pin the process to one group.** Restrict the QService process to the cores of one L3 group (for example with `taskset -c` or a systemd `CPUAffinity=` setting, or by sizing a container to that group). Check the group layout with `lscpu -e=CPU,CORE,CACHE` or `lstopo`.
- **Machines with one L3 for all cores** (a single shared last-level cache) have no other group to fall into, so this rule does not apply; measure before choosing the lane count.

Configure `hosted.lanes.capacity` (the per-lane capacity, with zero disabling lanes) and `hosted.lanes.round` (whether a round processes typed lane records in place) in the QService deployment. CPU placement changes scheduling. The S++ rules and the committed results stay the same.

## H6 Table and Scenario Keys

```app
tables entities {
    table CARD_ACCOUNT_MASTER(CardAccountUpdateRow) {
        concurrency: snapshot;
        primarykey(CardAccountUpdateRow.id);
    }
}
```

By default every APP-mapped table carries a version column `spp_version` and a write is one versioned `UPDATE`; zero rows gives `PERSISTENCE_VERSION_CONFLICT`. `concurrency: snapshot` compares a snapshot image of the row instead, so a write by another system that does not touch a version column is still detected. Use it only for tables that other systems also write; it costs four more statements per written row. Spring keeps its revision column and TypeScript uses `spp_version` (or PostgreSQL's `xmin` for snapshot tables).

Optimistic retry is set in APP: `@optimisticRetry(retries="3") { }` gives the number of replays after the initial attempt (three by default, zero disables replay). A step is replayed after `PERSISTENCE_VERSION_CONFLICT`, and a step that ends at a quantum transfer also after that transfer's `QUANTUM_BOUND_REJECTED`. `@rejectionStatus(PERSISTENCE_VERSION_CONFLICT="409") { }` maps the technical error returned when the budget is used up. This works on the native, Spring MyBatis and TypeScript Nest targets.

`scenarioPath: straight;` at domain level (default `generic`, which is also the way to switch it off) generates a straight-line path for declared LOCAL transactions whose steps are lock reads of typed tables, plain calculates and versioned upserts. `scenarioPath: direct;` adds a direct body for a whole scenario made of checks, calculates, key reads, `if` and serial blocks, and a LOCAL transaction of inserts with at most one fixed-amount quantum update. Anything that does not qualify runs the generic body of the same transaction, with the same failure codes and the same rollback.

### Indexes and storage parameters

The compiler creates exactly the indexes the APP declares, plus the primary key and the unique indexes you declare. It never adds an index per column of a composite index: `index bookPrice(Order.side, Order.live, Order.price);` is one three-column index. An anonymous `index(Order.price);` is one index named from its columns. If a query needs an index, declare it; a column that is not the leading column of any declared index is not indexed.

`storage:` sets PostgreSQL table storage parameters; the compiler emits one `ALTER TABLE ... SET (...)` after the table is created. Other databases ignore the key, and the compiler notes this (`APP_TABLE_STORAGE_POSTGRES_ONLY`).

```app
tables entities {
    table BOOK_ORDERS(Order) {
        primarykey(Order.seq);
        index bookPrice(Order.side, Order.live, Order.price);
        storage: fillfactor=70, autovacuum_vacuum_scale_factor=0, autovacuum_vacuum_threshold=200,
            autovacuum_analyze_scale_factor=0, autovacuum_analyze_threshold=200;
    }
}
```

|Parameter|Value|
|---|---|
|`fillfactor`|integer 10 to 100 (leave room on a page so that updates stay on it)|
|`autovacuum_enabled`|`true` or `false`|
|`autovacuum_vacuum_threshold`, `autovacuum_analyze_threshold`|integer, 0 or more|
|`autovacuum_vacuum_insert_threshold`|integer, -1 or more|
|`autovacuum_vacuum_scale_factor`, `autovacuum_vacuum_insert_scale_factor`, `autovacuum_analyze_scale_factor`|decimal, 0 to 100|
|`autovacuum_vacuum_cost_delay`|decimal, -1 to 100|
|`autovacuum_vacuum_cost_limit`|integer, -1 to 10000|

Any other name, a value outside its range, or a second `storage:` in one table is a compile error (`APP_TABLE_STORAGE_UNKNOWN`, `APP_TABLE_STORAGE_VALUE`, `APP_TABLE_STORAGE_DUPLICATE`). A table that is updated at a high rate (an order book, a quantum value table) benefits from a lower `fillfactor` and from autovacuum and autoanalyze thresholds that do not grow with the table: with the default scale factors a small, hot table is vacuumed and analysed late, and the planner works from stale statistics in the meantime.

The quantum store tables are named in the PHY, so their parameters are PHY keys of the `quantumStore` block, with the same names and checks: `config journalTableStorage = "autovacuum_vacuum_scale_factor=0,autovacuum_vacuum_threshold=200";` and `config valueTableStorage = "fillfactor=70,autovacuum_vacuum_threshold=200";` (a comma-separated `name=value` list; PostgreSQL only; an invalid entry is the compile error `PHY_QUANTUM_STORAGE_INVALID`).

## H7 Compiler Properties

The compiler reads a `spp.*` system property only if it is listed here.

|Property|Effect|
|---|---|
|`spp.environment`|Selects the deployment environment of APP `environment` blocks (default `develop`); also the option `--environment`|
|`spp.rule.<rule>=warning`|Turns a named migration rule error into a warning|
|`spp.lint.<key>`|Sets a numeric lint threshold of the review lint|
|`spp.lint.strict`|`true` makes lint findings errors|
|`spp.straight.debug`|Prints the straight-line scenario path decisions; diagnostic only|
|`spp.migrate.allLiterals`|The `spp-migrate` tool rewrites every literal, not only the ambiguous ones|

Optimisations are never selected by a property. A guard test fails the build if the compiler reads an unlisted property.

## H8 Community and Enterprise

|Capability|S++ Community|S++ Enterprise|
|---|---|---|
|Compiler, language, all three emit targets|Yes, unrestricted|Same compiler|
|Process model|One process, LOCAL transactions, one database|Several processes and databases|
|Distributed transactions (Seata AT and TCC, DTM TCC, Saga)|Not offered|Open-source engines with generated fences and compensation|
|QService (memory mode or Disk edition, with space coordinator and hosted pushdown)|Not included|Yes|
|Hosted `hosted.*` keys and lane entry|The services run through general translation, same semantics|Yes|

The compiler is never crippled in Community: limits apply only to the distributed and high-performance modules.

## H9 Changes in 27.01

- Stored collection members: the key is unique per array and owner (column `SPP_OWNER`). A member in two arrays needs a global key (`SHARED_MEMBER_GLOBAL_KEY_REQUIRED`). The default member table layout changed, so production data needs a migration.
- Read cache: quantum values are never cached. Native invalidates by table epoch; Spring evicts by written primary key and drops the whole table for an unknown key. A per-process cache can hide rows inserted by another process.
- Nest supports local foreign keys and mapped performer keys (equality and `in`) and composite player keys; external or independent performer paths report `TS_TARGET_UNSUPPORTED`.
- Prefab functions are compiled into typed methods of the generated `<Domain>Prefabs` class; nothing is deployed to a store.
- S++ Enterprise adds SAGA with the unified QService store for Spring (`transactions { mode: SAGA; } quantum { system: UNIFIED_SERVICE; }`), with one application instance per domain for resident collections.

---

<a id="section-55"></a>

# Appendix I — Moving Work into APP: Writing Implementation Classes (Worked Example: S++ Exchange)

This appendix is for developers who write business SPP and APP and may write Java, but who do not have the compiler source. It shows how to make a domain faster by changing only APP and, where needed, one Java class of your own. The worked example is the matching engine of S++ Exchange, rebuilt from the open-source OPEX exchange (Chapter 38; source in the public repository `lidonge/opex2spp`).

## I1 The Principle

**The platform hides no optimisation inside the compiler.** Every optimisation is an explicit, documented APP item, either a key (`hosted.reports = tuples;`) or a binding (`bind ... implementation "Class" { ... };`). With the item omitted, the generated code is byte-identical to the code without it. The compiler selects a fast path by a capability a class declares, never by a class name or a business field name. The optimisation keys and bindings are listed in [Appendix H](#section-54); the repository reference pages are `docs/reference/app-performance-keys.md` and `docs/reference/app-collection-bindings.md` in the S++ Community source (`spp-basic`).

Three rules follow for the person doing the work:

1. **Business SPP does not change for speed.** SPP says who transfers what to whom and in which order. How an ordered collection is stored, or whether a balance lives in an object or in a `long[]` column, is technical and is decided in APP. After any tuning, `git diff -- '*.spp'` must be empty.
2. **Only do what the SPP semantics allow.** `BookQueue[] bids ordered by price unique;` promises order by `price` and unique prices. Any structure that gives the same results as the default for valid input is allowed: an array grid, a skip list, a ring. A 64-bit decimal (`as long(P,S)`) never rounds; a value outside its precision fails with `DECIMAL_OVERFLOW`.
3. **A class you write must prove it is the same.** It passes the conformance test against the default implementation (I4) and a zero-difference run of your own business tests (I6).

"Sinking" means taking a technical concern out of the business code and placing it in an implementation that APP references. The concerns sunk in S++ Exchange are the order-book data structure (price ladder and FIFO queues), the column storage of balances, the rollback method and the report encoding. S++ has no `implement` keyword; in this appendix "implement" means writing a Java class and naming it with the APP keyword `implementation`.

## I2 The Business Source Stays As It Is

The S++ Exchange model declares only what the business needs:

```text
Entity MarketAccount short market {
    String(16) symbol;
    quantum decimal(32,14) cash;
    Position baseFee;
    Position quoteFee;
    BookQueue[] bids ordered by price unique;
    BookQueue[] asks ordered by price unique;
    QueueItem[] fresh;
}
Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
    retire when items.length == 0;
}
Role Position short pay {
    String(64) account;
    String(64) trader;
    quantum decimal(32,14) balance;
}
```

Trades and fees are quantum transfers in the same transaction as the match. For example `ask.qty -> bid.qty : q;` and `bid.claim -> market.baseFee.balance : buyerFee;`. They stay on the matching thread whatever the storage. The default APP binds every collection to the default ring:

```text
bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
bind MarketAccount.fresh : ring;
```

## I3 What the Compiler Generates and How a Class Is Bound

### Syntax

```text
bind Owner.field[, Owner.field2 ...] : ring;
bind Owner.field[, ...] implementation "pkg.Class" { key: "value"; ... };
bind Type rows implementation "pkg.Class" { key: "value"; ... };
```

The first form is the default ring. The second binds a collection. The third binds the row store of a participant type. The values in the braces are strings that the compiler does not interpret; they reach your class unchanged. Binding one field twice is a compile error.

### The generated interface

For each collection field bound with `implementation`, the compiler generates `<package>.<domain>.collection.<Owner><Field>Collection`. For `MarketAccount.bids` it is:

```java
public interface MarketAccountBidsCollection
        extends spp.lib.SppCollection<com.servpp.generated.opexv11.model.BookQueue> {
    String IMPLEMENTATION = "spp.lib.SteppedOrderedMap;step=0.01;low=50.00;slots=10000";
    boolean UNIQUE = true;
    static Object orderKey(com.servpp.generated.opexv11.model.BookQueue member) { return member.getPrice(); }
    default com.servpp.generated.opexv11.model.BookQueue findByKey(Object key) { /* ... */ }
}
```

Your class may implement this interface (typed elements and `orderKey`) or be a generic class shared by several fields; the system-library classes are generic.

### The parent interface `spp.lib.SppCollection<E>`

Module `calc-engine` defines every operation S++ needs from a collection:

```java
public interface SppCollection<E> extends List<E> {
    void configure(Map<String, String> params);                  // called once after construction; the APP parameters
    void insertOrdered(E element, Function<E, ?> key, boolean unique);  // a null key appends
    boolean removeIdentity(Object element);                      // retire by object identity
    boolean containsIdentity(Object element);
    E findByKey(Object key, Function<E, ?> keyOf);               // first member in order with an equal key
    default E best()  { /* first */ }
    default E worst() { /* last */ }
    Rollback checkpoint();                                       // start recording; finish(false) restores exactly
    SppCollection<E> copy();                                     // independent copy, same members and order
}
```

The default implementation `com.servpp.calc.RingList` implements the same interface.

![Figure I.1 — How an implementation class replaces a collection without touching the S++](../en/figures/appendices/i-binding-path.svg)

*Figure I.1 — How an implementation class replaces a collection without touching the S++.*

### How your class is loaded

The generated code asks `spp.lib.CollectionBinding.of("pkg.Class;k=v;...").create()` for the collection. It loads the class with the thread context class loader, checks that it implements `SppCollection`, calls the public no-argument constructor and then `configure(params)`. A missing class fails with `COLLECTION_IMPLEMENTATION_NOT_FOUND`; a class of the wrong type, or a constructor that throws, fails with `COLLECTION_IMPLEMENTATION_INVALID`.

### Two execution paths

|Path|Where the collection is stored|What your class does|
|---|---|---|
|Ordinary generated path (the S++ Community runtime)|In **your class**|Every insert, lookup, retirement, rollback and copy calls it|
|QService hosted push path (S++ Enterprise)|In the static order book (`spp.lib.RecordLadder` with one `spp.lib.RecordRing` per price level) for hot-book classes; in **your class** for any other bound `SppCollection`; otherwise in the host's own arrays|See the hosted path rules below|

**The hosted path.** A collection bound with `bind X.f implementation "Class"` takes effect on the hosted push path. The capability markers `spp.lib.HotBookCapability.Ladder` and `spp.lib.HotBookCapability.Queue` (carried by the system-library classes `SteppedOrderedMap` and `MonotonicFifoRing`) still select the static order book. A collection bound to any other class (a class that implements `spp.lib.SppCollection` and has no hot-book marker) is stored in an instance of that class:

- The generated hosted unit names the binding and the host builds the array from it, exactly as the ordinary path does.
- Members are ordered by the declared key, first in first out among equal keys. One checkpoint per command makes a failed command roll the collection back.
- A bound array serves no key lookup, so generated range reads fall back to their filter. This costs speed, never results. A class that wants the speed of the static book implements the capability markers.
- A unit with such a binding runs on the host's generic engine, not the fast engine.

The compiler fails with `PUSH_COLLECTION_BINDING_UNSUPPORTED`, never a silent default, when:

- the class is not on the compiler classpath;
- the class does not implement `SppCollection`;
- the class has no public no-argument constructor, or rejects its parameters;
- the group also needs the host's fast engine: a static book, `hosted.atomic.typedTransfers`, `hosted.lanes.fused`, `hosted.rollback = reverse`, `hosted.reports = tuples` or a bound row store.

With no such binding the generated unit is byte-identical to the unit without it.

## I4 Writing a Collection Class

### The contract

1. **Type.** Implement `SppCollection<E>`. The least work is to extend `spp.lib.AbstractJournaledCollection<E>`: it already implements checkpoints, `copy`, `add`, `remove` and `findByKey`. You write `doInsert`, `doRetire`, `undoInsert`, `undoRetire` and `emptyLike`, plus `size` and `get`.
2. **Constructor.** A public constructor without arguments.
3. **Parameters.** `{ capacity: "256"; }` arrives in `configure` as the key `capacity` with the string value `256`. Validate it yourself and throw `IllegalArgumentException` with a clear reason for an unknown or invalid parameter. Parameters named `layoutXxx` are hints for the hosted record layout; an object implementation ignores them (`AbstractJournaledCollection.isLayoutHint`).
4. **Behaviour, identical to `RingList` for valid input.**
   - Iteration order is ascending by order key. Equal keys keep insertion order (FIFO). An insert without a key appends.
   - With `unique`, a duplicate key throws `IllegalStateException("PARTICIPANT_ARRAY_DUPLICATE_KEY")` and leaves the collection unchanged.
   - A null element throws `NullPointerException("PARTICIPANT_ARRAY_NULL_ELEMENT")` (the base class does this).
   - `removeIdentity` compares with `==` and returns false for a non-member.
   - `findByKey` returns the first member with an equal key, compared with `compareTo` (for `BigDecimal` the scale is ignored: `50.00` equals `50.0`).
   - After `checkpoint()`, `finish(false)` restores members and order exactly. One checkpoint at a time.
   - Parameters are performance hints and never change the result. For example, `SteppedOrderedMap` sends a price outside its grid to a sorted fallback and stays correct.
   - Input the class cannot handle must fail loudly with a coded exception, never reorder silently. `MonotonicFifoRing` does this with `SPP_COLLECTION_NOT_MONOTONIC` when a key decreases.
5. **Threads.** The class has no locks and no threads. The runtime provides concurrency and transaction isolation.

### Example: a sorted-array collection

This class keeps the members in an array ordered by key and finds the insert position by binary search. It conforms to `RingList`; `capacity` is only a sizing hint.

```java
package com.example.lib;

import java.util.ArrayList;
import java.util.Map;
import java.util.function.Function;
import spp.lib.AbstractJournaledCollection;

public final class SortedArrayCollection<E> extends AbstractJournaledCollection<E> {
    private ArrayList<E> members = new ArrayList<>();
    private Function<E, ?> keyOf;

    public SortedArrayCollection() { }

    @Override public void configure(Map<String, String> params) {
        for (var entry : params.entrySet()) {
            if (isLayoutHint(entry.getKey())) continue;
            if (!entry.getKey().equals("capacity"))
                throw new IllegalArgumentException("SortedArrayCollection: unknown parameter " + entry.getKey());
            int capacity = Integer.parseInt(entry.getValue());
            if (capacity < 1) throw new IllegalArgumentException("SortedArrayCollection: capacity must be positive");
            members = new ArrayList<>(capacity);
        }
    }

    @Override public int size() { return members.size(); }
    @Override public E get(int index) { return members.get(index); }

    /** First position whose key is greater than the given key: equal keys insert after, which keeps FIFO. */
    private int upperBound(Object key) {
        int low = 0, high = members.size();
        while (low < high) {
            int mid = (low + high) >>> 1;
            if (compare(keyOf.apply(members.get(mid)), key) <= 0) low = mid + 1; else high = mid;
        }
        return low;
    }

    @Override protected int doInsert(E element, Function<E, ?> key, boolean unique) {
        if (key == null) { members.add(element); return members.size() - 1; }
        keyOf = key;
        Object k = key.apply(element);
        int at = upperBound(k);
        if (unique && at > 0 && compare(key.apply(members.get(at - 1)), k) == 0)
            throw new IllegalStateException("PARTICIPANT_ARRAY_DUPLICATE_KEY");
        members.add(at, element);
        return at;
    }

    @Override protected int doRetire(Object element) {
        for (int i = 0; i < members.size(); i++)
            if (members.get(i) == element) { members.remove(i); return i; }
        return -1;
    }

    @Override protected void undoInsert(E element, int token) { members.remove(token); }
    @Override protected void undoRetire(E element, int token) { members.add(token, element); }

    @Override protected AbstractJournaledCollection<E> emptyLike() {
        var copy = new SortedArrayCollection<E>();
        copy.keyOf = keyOf;
        return copy;
    }

    @Override public void clear() { members.clear(); }
}
```

Bind it in APP in place of the default ring for the two book sides:

```text
bind MarketAccount.bids, MarketAccount.asks implementation "com.example.lib.SortedArrayCollection" { capacity: "256"; };
```

### Conformance test

The system library is held to one standard: `SppLibCollectionsTest` drives the default `RingList` and the candidate class with the same random sequence of operations (inserts, duplicate keys, retirements, retirements of non-members) and compares after every step all members by identity, `best`, `worst` and `findByKey`. It also checks that rollback restores the collection exactly, that `copy` is independent, and the same operations through `ParticipantCollections.boundInsert` and `boundRemove`, which is the entry point the generated code calls.

**The test ships as source only.** It is in the `spp-basic` source tree at `appframe/src/test/java/com/servpp/service/runtime/SppLibCollectionsTest.java`. There is no test jar of it (the `testing` jar of `appframe` holds only the atomic-service testing helpers). To run the system library's own test from a checkout of the source, on JDK 25:

```text
mvn -pl appframe -am -Dtest=SppLibCollectionsTest -Dsurefire.failIfNoSpecifiedTests=false test
```

To test your own class, copy the test's pattern into the `src/test` of your module. A minimal version builds both sides from the same entry point as the generated code and fails on the first difference, including the failure code:

```java
SppCollection<Item> reference = new RingList<>();
SppCollection<Item> candidate =
    CollectionBinding.of("com.example.lib.SortedArrayCollection;capacity=8").create();
// per random step:
String a = failure(() -> reference.insertOrdered(item, KEY, unique));
String b = failure(() -> candidate.insertOrdered(item, KEY, unique));   // the failure codes must match too
same(reference, candidate, where);                                      // member by member, by identity
mark.finish(commit); refMark.finish(commit);
if (!commit) same(saved, candidate, "restored");                        // rollback restores exactly
```

Run it for `unique` true and false, many seeds, and many checkpoint blocks that randomly commit or roll back. A deliberately wrong class, for example one that inserts equal keys before earlier ones, must fail this test on the first seed; if your test cannot catch that, it is too weak.

## I5 Writing a Row-Store Class

A row-store binding (`bind Type rows implementation ...`) replaces the per-object fields of a participant with columns of a class that implements `spp.lib.LongRowStore`:

```java
public interface LongRowStore {
    void configure(Map<String, String> params);   // validate yourself; IllegalArgumentException when invalid
    List<String> columns();                       // stored row fields, without the type name; valid after configure
    int capacity();
    int size();
    long[] addColumn(long initialValue);
    int tryAllocate(long initialValue);           // every word reset to initialValue; -1 when full
    void release(int position);
}
```

Requirements: a public constructor without arguments; column arrays and the positions of live rows stay unchanged for the lifetime of the row; a reused position starts from the default value in every word. The compiler instantiates and configures your class when it generates, to read `columns()` and `capacity()`, so the class must be on the compiler's class path and, at run time, on the host's. It checks what it can: each column is a scalar quantum field declared `decimal ... as long(...)`, and the slot type of a static book cannot bind rows again. Row-store bindings are honoured on the hosted path. The system-library implementation is `spp.lib.LongColumnStore`; its tests include one that compares the column store with a map of rows.

## I6 Packaging and the Order of Work

1. Put the class in its own Maven module that depends on `calc-engine` (it provides `spp.lib.*` and `com.servpp.calc.RingList`) and keep the conformance test in that module's `src/test`.
2. Add the jar to the compiler class path when you generate. This is required for row stores. Example: `java -cp spp-basic-cli-1.0-SNAPSHOT.jar:my-lib.jar com.servpp.sdk.basic.Main generate --source <sources> --output <out> --package com.servpp.generated`.
3. Put the jar on the application's run-time class path (and on the QService host's, if you use row stores there).
4. Reference the class by its fully qualified name in the APP binding.

The order of work for one optimisation:

1. **Measure one segment** (for example price-level lookup, one transfer, report encoding) on one thread with an isolated benchmark. Do not stress-test.
2. **Look for an existing item.** Check the system library `spp.lib.*` and the two reference pages first; bind it if it is there. Write your own class only otherwise.
3. **Bind in APP only.** The `.spp` files stay as they are. A parameter is a hint: changing it must not change a result.
4. **Run the conformance test** for a class of your own.
5. **Run your business tests and your request replay against the default APP and the new APP** (default is `: ring` and no row binding). All replies and the final state must match exactly. In S++ Exchange the check is identical reply bytes and an identical snapshot hash.
6. **Measure and state the hardware.** Same machine, same script, median of several runs, with the spread. Every published number carries a hardware line. If a build is slower than the previous one beyond the noise, stop and fix it before measuring on.
7. **Check** that `git diff -- '*.spp'` is empty and that each new binding is documented in the project.

## I7 What Is Not Allowed or Needed

- Do not change business logic to gain speed. If APP cannot express what you need, ask for a new APP key or system-library class.
- Settlement of fills and fees stays inside the match transaction on the matching thread. Reports may be encoded on another thread; settlement may not move.
- A class of your own must pass the conformance test and the zero-difference run. A parameter may change speed only, never a result.
- You do not need to change the compiler, set JVM switches or find a hidden mode. If an optimisation is not in the two reference pages, it does not exist.

## I8 The S++ Exchange APP, Item by Item

The S++ Exchange APP below was generated with the compiler on the current `main` of `spp-basic` (JDK 25). The business SPP is the unchanged file of the S++ Exchange model.

```text
domain opexv11;
decimal default (32,14) as long128;
decimal (18,10) as long;
decimal MarketAccount.cash, QueueItem.budget, QueueItem.qty, QueueItem.claim, QueueItem.improvement, OrderRequest.quantity, OrderRequest.budget, Position.balance, Market.quantityTick, Market.minOrder, Market.maxOrder, Fill.quantity, Fill.buyerFee, Fill.sellerFee, Remainder.quantity as long(19,10);
application opexv11App { deploy opexv11; }
push group OrderBook services recordBuy, recordSell, matchBooks, settleBooks, closeOrders, cancelOrder;
check pushdown strict;
bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind MarketAccount.asks implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" { capacity: "64"; layoutCold: "QueueItem.price"; layoutColdArrays: "true"; };
bind MarketAccount.fresh : ring;
group value OrderBook Market on MarketAccount.symbol;
schedule matchBooks(config, market, report) after recordBuy, recordSell;
schedule settleBooks(market, report) after matchBooks;
schedule closeOrders(market) after settleBooks;
/* quantumStore localValues { ... } and primary { ... } declare local quantum attributes and primary keys; they are not performance keys */
hosted.reconcile.fresh = single;
hosted.atomic.typedTransfers = true;
hosted.atomic.coalesceCredits = true;
bind Position rows implementation "spp.lib.LongColumnStore" { columns: "balance"; capacity: "1048576"; };
bind MarketAccount rows implementation "spp.lib.LongColumnStore" { columns: "cash"; capacity: "4096"; };
hosted.reports = tuples;
hosted.lanes.fused = true;
hosted.rollback = reverse;
```

Since hosted interface version 2 the space holds every quantum value, and each quantum move is one transfer by ordinal. `hosted.atomic.typedTransfers`, `hosted.atomic.coalesceCredits`, `hosted.entry.cells`, the quantum half of `hosted.rollback = reverse`, quantum columns of a row binding and static-book slot words for quantum fields are still read and their preconditions checked, but they no longer change quantum code: each one that is set warns `PUSH_APP_KEY_NO_EFFECT` at generation. Remeasure any tuning that depended on them.

Everything from `push group` onward is the S++ Enterprise hosted path (QService). The items and what each one relies on:

|APP item|What it does|Precondition and guarantee|
|---|---|---|
|`decimal ... as long(19,10)`; `decimal (18,10) as long`|Stores the named decimals in one 64-bit word at scale 10; a quantum transfer is one word update per side|The business declaration is unchanged. A value out of precision fails with `DECIMAL_OVERFLOW`; nothing is rounded. The base for most items below|
|`push group OrderBook ...`; `check pushdown strict`|Pushes the six services of the group to the hosted path; `matchBooks`, `settleBooks` and `closeOrders` run as scheduled steps in the order of the `schedule` lines, one market after another on one matching thread; `strict` turns pushdown warnings into generation errors|`group value OrderBook Market on MarketAccount.symbol` groups by market|
|`bind ...bids/asks implementation "spp.lib.SteppedOrderedMap" {step, low, slots}`|A price ladder: a price on the grid `low + n*step` is addressed directly|Needs `ordered by price unique`. A price off the grid is correct on the ordinary path (sorted fallback) and is rejected on the hosted static book with `PUSH_STATIC_BOOK_OFF_TICK`, never rounded. All ladders share one `step/low/slots`|
|`bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" {capacity, layoutCold, layoutColdArrays}`|One FIFO ring per price level; an insert is an append|`ordered by acceptNo` must only grow; a smaller key fails with `SPP_COLLECTION_NOT_MONOTONIC`. `layoutCold` keeps a field on the stable row; `layoutColdArrays` keeps the column positions of the cold references in arrays parallel to the ring|
|`hosted.reconcile.fresh = single`|The unordered `fresh` array becomes one hidden slot|At most one append between clears; a second one fails with `PUSH_FRESH_NOT_SINGLE`|
|`bind Position rows` and `bind MarketAccount rows` with `spp.lib.LongColumnStore`|Balances live in preallocated `long[]` columns; the row keeps only a position|Each column is a scalar quantum field declared `as long(...)`. A full store fails closed with `PUSH_ROW_COLUMNS_FULL`; it never grows silently|
|`hosted.atomic.typedTransfers = true`|Typed code for 64-bit quantum transfers on the matching thread|Documented APP key. Matching thread only. On a measurement of its own it was neutral end to end (memory-bound): use it for the shorter matching-thread path, not as a speed claim. `layoutColdArrays` and `hosted.rollback = reverse` depend on it|
|`hosted.atomic.coalesceCredits = true`|Sums the deferred credits of one command per row and field and settles each sum with one compare-and-set|Documented APP key. Needs `typedTransfers`, otherwise a generation error. Credits stay invisible until commit; each one is precision-checked and the sum is checked at settle|
|`hosted.reports = tuples`|Report rows are written as fixed-size tuples, with no array of report objects|Report element types are String and 64-bit decimals only (at most four words and two strings); otherwise generation refuses. Same reply bytes and snapshot as `rows`|
|`hosted.lanes.fused = true`|Each lane service converts only the participants it reads|Needs typed lane rounds. Same order of rounds, results, replies and snapshot|
|`hosted.rollback = reverse`|Rollback is a reverse transfer, newest first, in one pass|Records (slot, signed amount) instead of old values; needs `typedTransfers`|

The keys `hosted.atomic.typedTransfers` and `hosted.atomic.coalesceCredits` are documented APP keys (Appendix H). With both off the generated output is byte-identical to the output without them; with them on, the committed state and replies are the same (checked by replaying the OPEX regression cases with both keys on).

## I9 Measured Result

The APP above was run on the unchanged S++ Exchange business source. The numbers for the final build are published on the S++ Performance page together with their hardware. Read the appendix for the method. Read the Performance page for the figures. This keeps the numbers in one place, so the two never disagree.

## I10 Limits of This Appendix

- A custom collection bound on the hosted path runs on the generic engine and serves no key lookup (I3).
- The conformance test is source only; there is no ready-made test jar (I4).
- A custom collection cannot be combined, in one hosted group, with the static book, typed transfers, fused lanes, reverse rollback, tuple reports or a bound row store (`PUSH_COLLECTION_BINDING_UNSUPPORTED`).
