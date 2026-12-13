# Role-Oriented Service Architecture

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

S++ (SPP): Modeling, Language Mechanisms and Engineering Practice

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
  - [Chapter 19 — Transaction Boundaries, Execution Plans and Deployment Capabilities](#section-22)
  - [Chapter 20 — Quantum Properties, Call Bounds and Conserved Settlement](#section-23)
  - [Chapter 21 — Rollback, Inverse Transactions, Reversals and Compensation](#section-24)
  - [Chapter 22 — Generation, Physical Resources and Runtime Configuration](#section-25)
- [Part V — Separating Business and Technology](#section-26)
  - [Chapter 23 — Benefits of Separating Business and Technology](#section-27)
  - [Chapter 24 — Performance Through Caching and On-Demand Data](#section-28)
  - [Chapter 25 — Encryption, Fingerprints and Security Services](#section-29)
  - [Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution](#section-30)
  - [Chapter 27 — Runtime Governance and Technical Evolution](#section-31)
- [Part VI — Complete Petstore Practice](#section-32)
  - [Chapter 28 — Identifying Roles, Behavior and Services from Requirements](#section-33)
  - [Chapter 29 — Zero Opening, Funding and Inventory Receipt](#section-34)
  - [Chapter 30 — Quotation, Ordering, Payment and Shipping](#section-35)
  - [Chapter 31 — Cancellation, Returns, Reservations and Failure Handling](#section-36)
  - [Chapter 32 — Technical Configuration, Deployment and Integrated Verification](#section-37)
- [Part VII — Advanced Cases and Architectural Methods](#section-38)
  - [Chapter 33 — Bank Deposits, Repayment Allocation and Reversal](#section-39)
  - [Chapter 34 — Migrating an Existing Object-Oriented System](#section-40)
  - [Chapter 35 — Architecture Review and Capability Boundaries](#section-41)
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

The capacities in the second row are called **roles**. A role is not a class of thing. A person is a thing; *buyer* is a capacity in which a person takes part in a purchase. The same person can be a buyer in one activity and a seller in another. Concrete entities, such as a Person record or a Product record, supply the facts a role needs. [Chapter 3](part-01-roles-and-services/03-roles.md) defines roles in detail. The behavior itself is organized as **services** (one responsibility each) and **scenarios** (one complete activity each), which Chapters 2 and 4 introduce.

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

`name`, `email` and `address` come from the person. `membershipNumber`, `tier` and `wallet` exist only because the person is a buyer. (The keyword `quantum` marks a quantity that can only be moved, never overwritten; [Chapter 5](part-01-roles-and-services/05-quantum-services.md) explains it. The `business(...)` text explains why a field that looks like an identifier has business meaning; [Chapter 13](part-03-the-spp-language/13-business-models.md) covers it.)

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

The opposite also happens: different kinds of entity can play the same role. A private person and a company can both be buyers if each meets what the Buyer role requires. This is called role polymorphism; [Chapter 8](part-01-roles-and-services/08-polymorphism-and-separation.md) treats it. This chapter is about how one participating identity is modeled.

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

Roles can also be joined from several sources, or have alternative players, with the keyword `take`. [Chapter 14](part-03-the-spp-language/14-take.md) specifies those rules, and how roles are stored.

## Two Participants of the Same Kind

A service names each participant once, by its role. In a transfer between two cash drawers, both drawers may be the same entity type, but they play different roles: one is the source and one is the destination. The model declares two roles, for example Origin and Dest, so every rule can say which drawer it means. [Chapter 15](part-03-the-spp-language/15-atomic-services.md) shows how services refer to them.

In short, roles separate three questions: *what an entity is*, *how it takes part* in an activity, and *which facts belong to that participation*.


---

<a id="section-04"></a>

# Chapter 4 — Service Categories and Scenario Organization

A business activity should show its separate responsibilities, not hide a whole workflow inside one big operation. S++ sorts business services into a few categories, by the effects each one is allowed to have. Knowing the category of a service tells a reader what it can and cannot do before reading its body.

## Business and Technical Responsibilities

First, separate business from technology. Checking whether a buyer may pay is a business rule: a business person can state it and review it. Checking the digital signature on an incoming message is a technical safeguard: it makes execution trustworthy but says nothing about the business. Protocols, serialization and database connections are also technical. S++ keeps them out of the business services; the technical layers (APP and PHY, introduced in [Chapter 12](part-03-the-spp-language/12-layers.md)) provide them without changing the business rule.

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

The category follows the meaning, not the data type. A selling price is a number, but it is descriptive: the store sets it, and an ordinary update can change it. A stock quantity is also a number, but it is transactional: stock is moved from "available" to "reserved", never just overwritten. [Chapter 5](part-01-roles-and-services/05-quantum-services.md) defines quantum services.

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

The `bounds` part says how far each debited balance may go; Chapter 5 explains it.

## Scenarios Define Completion

The scenario is the only place where services are combined. It decides the participants, the order of the steps, which steps form one transaction and what counts as completion. Not every scenario uses every category. A price quotation, for example, finishes after queries and calculations, without moving any money or stock.

The atomic categories make each effect visible: a reader knows that a check never changes data and that only an update stores anything. The scenario makes the composition visible. [Chapter 7](part-01-roles-and-services/07-business-service-characteristics.md) gives the detailed rules for each non-quantum category, and Part III gives the full syntax.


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

So the service describes *the change*, not the final balance. The executor, the part of the runtime that settles quantum changes, checks the bounds against the authoritative current state and applies the whole transfer, or none of it. A balance the application read earlier proves nothing. [Chapter 20](part-04-consistency-and-execution/20-quantum-execution.md) describes bounds and settlement in detail.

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

Called with `bounds { wallet.balance: [0, null]; topUpSource.balance: [0, null]; }`, this succeeds in the example above, because the net change to `wallet.balance` is +80 − 150 = −70, and 100 − 70 = 30 stays above 0. Two separate updates would depend on which one happened to settle first. [Chapter 20](part-04-consistency-and-execution/20-quantum-execution.md) gives the exact runtime rules.

Commutativity applies only to quantum changes. It does not allow reordering of reads, checks, ordinary saves or any business decision that depends on a result. Appendix B states the conditions under which those can be reordered.

## Entanglement: Conservation Couples Changes

The debit and the credit of a transfer are tied together by conservation:

```text
change at source + change at destination = 0
```

Both parts must share one outcome: both happen, or neither does. This is the borrowed meaning of "entanglement". It is a business rule, not a physical state.

Stock reservation is another example. When two units are reserved, "available" goes down by two and "reserved" goes up by two, for the same item. The two changes are entangled. Dollars and units are separate dimensions, each conserved on its own: a payment of 25 USD for two units does not "balance" the two units.

## Combining Quantum Commands

Suppose account A pays 100 to B and 200 to C. As changes per account, this is:

```text
A: −300, B: +100, C: +200
```

The executor can treat these as one group: one check that A stays within its bound after −300, one atomic decision for all three accounts. Fewer requests travel to the store, and the decision is made once. In S++ this is simply one quantum update with two transfers.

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

So the same check can be a hard stop or a soft one, depending on the scenario. [Chapter 15](part-03-the-spp-language/15-atomic-services.md) shows the exact rules with examples.

A validation does not call other validations or scenarios. Calculations work out amounts; validations decide whether the prepared conditions allow the activity to continue.

## Ordinary Update: Save Complete Facts

Ordinary updates are built-in: every entity and role has `insertX`, `updateX` and `deleteX`, and application authors never write their bodies. They store descriptive facts or a status, using facts prepared earlier by queries, calculations and quantum updates. They do not hide extra queries or calculations.

Inside a transaction, the generated execution plan settles quantum updates before ordinary saves. In the pet store's payment, the money moves first, and only then is the order marked paid and the receipt saved. If some facts can only be prepared after settlement (for example, a receipt that records the settled amount), a serial step prepares them before the save. Saves that are fully prepared and independent can then run concurrently.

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

`take Person as Buyer { mapsame; }` says that a person can play Buyer, and that fields with the same name (`name`, `address`) are copied across. `take Company as Buyer { ... }` says that a company can also play Buyer, and maps its differently named fields. The two `take` lines are alternatives: a given buyer is either a person or a company. ([Chapter 14](part-03-the-spp-language/14-take.md) gives the full rules of `take`.)

`memberDiscount` reads only `buyer.tier`. It works unchanged whether the buyer behind it is a person or a company. The same holds for every check, calculation and scenario written against Buyer.

Substitution is valid only when the role's meaning is really satisfied. Copying a company name into the buyer's name field is not enough if companies have different credit terms, eligibility rules, delivery addresses or ownership rules. The role's contract (its facts and the rules that use them) decides compatibility, not the fact that the fields happen to fit.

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

After settlement, ordinary saves follow the quantum-first plan of [Chapter 7](part-01-roles-and-services/07-business-service-characteristics.md): independent saves may run together once the settlement results and all the facts they need are ready. Saves that write the same record still need protection, and the transaction completes only when all its parts do.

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

A **Role** is a participating identity. Buyer is a shopping identity; Goods is a selling identity. [Chapter 3](part-01-roles-and-services/03-roles.md) introduced roles and [Chapter 14](part-03-the-spp-language/14-take.md) shows how they are composed.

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

- `mapsame;` maps every field that has the same name and a compatible type in both. It must be written; an empty `take { }` block does not imply it. Loading `Product.name` does not by itself make it `Goods.name`.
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

A query need not load the whole role chain. Property analysis and caching can reduce what is read, as described in [Chapter 11](part-02-service-cooperation/11-deployment-granularity.md).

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

To make the fee check a hard stop from inside the nested block, write `feeApplies, breakTransaction;`. The form `check, breakTransaction` rolls back the whole transaction from any depth.

A visible check makes the admission rule clear to readers. But a check that reads a balance does not protect it: by the time the money moves, the balance may have changed. Quantum bounds are enforced at settlement (see below), not by earlier balance reads.

## Calculations Prepare Results

A calculation changes candidate facts through formulas. It may call other calculations, but not queries, checks, updates or scenarios, so it cannot hide side effects.

```spp
atomic calculate priceLine(OrderLine) {
    orderLine.amount = (orderLine.unitPrice * orderLine.quantity).roundHalfUp(2);
}
```

This definition is from the [pricing source](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp). [Chapter 16](part-03-the-spp-language/16-calculation-and-rules.md) covers the language of calculations: rounding, collections, numbers and dates.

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

An array member (`length`, `first`, `last`, `exists`, `empty`, `sum`, `min`, `max`) wins over an element field of the same name. Assigning no value to a number is a business rejection, so guard `.min`, `.max` and `.first.field` with `.exists`:

```spp
if (lines[status == Status.OPEN].exists) { order.biggest = lines[status == Status.OPEN].amount.max; }
order.openTotal = lines[status == Status.OPEN].amount.sum;
```

These replace the `||` chains and search loops that a membership test or a total used to need.

## Absent Values and Nested Lists

A bare name inside a filter may be compared with `null`, so a filter can ask which elements have no text, no date or no enum value. A numeric field is never null (an unset number reads `0`), so `xs[amount != null]` is always true.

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

## Date Literals, Enum Values and Blank Text

A date constant is written `Date("2026-12-10")` or `Date(2026, 12, 10)`. A constant that is not a calendar day is a compile error, a computed one rejects with `SPP_DATE_INVALID`, and `isDate(y, m, d)` tests the parts without rejecting. A date is never an eight-digit integer: keep the field a `Date` and use `d.year`, `d.month`, `d.day` and `d + n months`. The old integer helpers (`isGregorianDate`, `dateYear`, `dateMonth`, `dateDay`, `dateEpochDay`, `addUtcMonths`) and the text helpers `isAsciiDigits` and `parseUnsignedInteger` are reported as `SPP_LEGACY_SYNTAX`; write `s.isDigital` and `#s` for the text ones.

```spp
atomic calculate open(Clock) {
    clock.day = Date("2026-12-10");
    clock.end = Date(2026, 12, 31);
    clock.valid = isDate(clock.y, clock.m, clock.d);
}
```

An enum can carry values. They are declared once on the enum, every member gives every value as a literal, and reading one compiles to a table lookup with no runtime object. `BLANK` is the abstract empty text: `s.isBlank` means `s == BLANK`, and the application's read settings decide what BLANK matches (empty, spaces or NUL).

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

This split has two benefits. Formulas can be tested on their own, without a database. And transactions stay short, because the calculations run before the transaction opens.

The split also has a cost to keep in mind: time passes between preparation and commit. Another request may change the same order in between. Version checks on ordinary records, and bounds on quantum settlement, must prevent a prepared candidate from overwriting a newer state; Part IV explains how.

Collection bounds, the per-member limits on a quantum transfer over a list of participants, are described with quantum updates in [Chapter 15](part-03-the-spp-language/15-atomic-services.md).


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

<a id="section-20"></a>

# Part IV — Consistency and Execution Guarantees

Correct payment formulas are insufficient: participants must be located correctly, competing updates protected, and failures explained. Fact ownership, transactions, quantum settlement, recovery and generation show how those requirements receive real guarantees.


---

<a id="section-21"></a>

# Chapter 18 — Business Facts, Participant Identity and Storage Ownership

Participant identity, fact ownership and storage location are distinct. A Buyer can contain facts maintained by several owners.

## Borrowed and Owned Facts

Customer name is borrowed through role playing and maintained by the customer domain. Tier belongs to Buyer; wallet settlement belongs to quantum storage. Ordinary role insert, update and delete write only their own table, without cascading to players.

This prevents goods updates altering products and cart saves implicitly modifying buyers. Entity maintenance is explicit through the original domain's services.

## Contracts Retain Settlement Facts

An order for “Kitten Food 1kg” must retain that name after the merchant renames it “Kitten Formula Food 1kg.” Current product pages show the new name; the old order describes what was purchased.

Current names and agreed contract names have different duties. Order queries must not overwrite historical names from today's products. APP storage and mapping configuration implements this requirement; ordinary role relationships alone do not imply it.

For example, a bank's failure-disposition record must preserve the deposit or reversal contract at the time of failure, including the system-provided cause, service, phase and recovery status. Saving only an association and later querying current facts can change the record's meaning as balances or contracts change.

APP `snapshot` now preserves explicitly declared associated participants and collections as historical snapshots. Queries do not continue filling those snapshot subtrees through role or association chains, and current quantum balances do not overwrite historical balances inside them. Ordinary live associations still follow their normal completion rules. APP configuration distinguishes these uses; see the [bank snapshot verification](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md).

## Identity and Query Baselines

APP locates participants through keys, business credentials or combinations. The compiler supplies business-invisible entity keys; actual order and membership numbers remain business facts (Chapter 13).

Built-in queries retain internal baselines for subsequent saves. Version comparison uses the originally queried revision, not a fresh revision read just before writing. A missing baseline, changed identity or competing modification requires explicit conflict handling. Chapter 19 describes the execution policy.

## Master-Detail

An order is Master; each line is Detail, recording quantity and agreed unit price. Cart and cart lines use the same structure.

The example preserves detail identities and completes members and related participants via query metadata. Saving Master does not replace explicit insertion, modification or deletion of Details.

Ordering explicitly deletes old cart lines, inserts agreed order lines and saves order and cart. Visible operations identify ownership rather than treating the whole aggregate snapshot as freely overwritable.

## The Lifecycle of Zero Facts

Establishing zero quantum facts differs from crediting nonzero funds. Account opening prepares storage for future transfers; funding requires conserved quantum settlement.

With role and quantum facts in one database, a common local transaction establishes them. With split storage, the built-in runtime commits role records and a durable technical recovery task locally, then creates remote zero records after confirmation. Local rollback removes both. Remote unavailability or lost responses retain the task for retry. Retry creates only missing zero records, never overwrites settled values, and produces no quantum transaction journal entry.

Scenarios still call role insertion without manually splitting opening or writing business compensation. Opening is not fully successful before remote zero records exist. The current mechanism covers built-in JDBC ordinary and quantum repositories; see [split zero-record recovery](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/quantum-opening-recovery.md).

Every fact should have an owner, locator and maintenance entry. See the [transaction and storage specification](../references/transaction-storage-v1.md).


---

<a id="section-22"></a>

# Chapter 19 — Transaction Boundaries, Execution Plans and Deployment Capabilities

“These changes must hold together” is a business requirement; resources and protocols are implementation. SPP expresses boundaries with transaction, APP selects strategy, PHY supplies real resources, and generated plans connect them.

## Ordinary Updates Default to Optimistic Locking

The system retains query baselines. After scenario calculation and validation, built-in updates conditionally write against those baselines. If another request changed ordinary facts, the update reports conflict rather than overwriting them. APP defines retry or recovery.

Two requests read one profile. The first changes address; the second changes phone using stale facts. Its save must detect the changed baseline instead of restoring the old address with the whole old profile. Optimistic locking avoids holding a record lock throughout query and calculation while checking competition at write time.

Finds that load the participants of an updating service are plain snapshot reads, inside or outside a transaction. They take no row locks. Locking happens afterwards, once per transaction, so two scenarios that find the same positions in opposite order cannot deadlock in the database before they reach the quantum step.

|Queried Facts|What Protects Them|
|---|---|
|Ordinary participant|The write locks the row and compares the revision token read at the find. A fact changed by another transaction since then is rejected with `PERSISTENCE_VERSION_CONFLICT`; the caller re-reads and retries the scenario|
|Quantum facts|No ordinary read lock. The transaction locks every position it moves in one sorted order, by attribute and then position key, and checks bounds at settlement|
|Participant with ordinary and quantum facts|Ordinary facts are protected by the revision compare at the write; quantum facts by the sorted settlement lock|
|Query the APP declares `locked`|Keeps its row lock, because the application asked for it; declare it only on one scalar key|

SPP does not write select for update. The runtime locks at the write and at settlement, not at the find. Locking an ordinary record does not mean locking wallet quantum facts. The [transaction reads reference](../references/spp-transaction-reads.md) describes the earlier read-locking design; this chapter reflects the current rule.

## Local Joint Commit

Petstore develop uses LOCAL. Domains share a JVM and the required database, schema and connection resources, so quantum and ordinary changes enter one local transaction. Recovery applies within that resource scope. A LOCAL transaction whose calls make no quantum transfer commits as a plain JDBC transaction on its one shared resource; a quantum transfer in LOCAL still requires that shared resource.

The same database name does not prove a common transaction connection. Separate processes do not gain LOCAL merely by accessing one database. Compilation and startup validate actual identities.

## Phased Execution

Outside LOCAL, a concentrated quantum group may settle first, followed by ordinary groups according to mode. Saga restores committed phases. A later ordinary rollback cannot undo an already committed quantum change.

Plans require explicit recovery capabilities. Unsupported combinations should be rejected rather than inventing compensation. Joint success across phases differs from single-resource atomic commit.

## Conservation Execution Modes

The same quantum services can be executed in three mutually exclusive ways, selected by the PHY profile:

|Mode|Who applies the transfers|Idempotency and reversal|
|---|---|---|
|Central quantum store|One store shared by all domains of the application; cross-domain transfers are local by design|Framework idempotency store|
|QService|A separate conservation executor receives each transaction's transfers as one command|Inside the service: request identity, audit evidence and reversal by negated deltas|
|TCC (S++ Enterprise)|Try/confirm/cancel branches on each domain's own tables: APP names the reserved columns, the compiler generates the three phases and the open-source DTM server coordinates|DTM sub-transaction barrier in each domain database; reversal as the saga's compensating branch|

Switching mode replaces the PHY profile only (TCC also names its reserved columns in the APP tables); SPP models and APP conservation declarations stay unchanged, and the same tests must agree on every mode. A distributed transaction coordinator, open source where possible, is likewise a PHY choice. S++ Community, the open-source edition, runs an application in one process with the standard central quantum store in the application database; QService, the high-performance central quantum store, multi-process deployment and the distributed transaction engines are S++ Enterprise modules.

QService executes each command in several spaces (replicas) and accepts the result by majority. Quantum durability comes from this in-memory replication, not from forcing every transaction to disk; a read answers only when a majority of spaces hold the same value. A single-node deployment without replicas needs a local durable store. Spaces keep no journal of their own, and a space in the minority corrects itself per transaction: it rolls back its own execution and re-applies the authoritative result, rather than copying a whole space. The public exchange demo currently uses an interim memory-mapped request log replayed at start (Chapter 38).

### Arbitration modes

The coordinator sends every command to all spaces of a set and collects their results. Only the arbitration step differs between the two modes, which are selected per service or group in the PHY profile (vote mode is the default).

|Mode|Which result wins|Divergence between spaces|Needs|
|---|---|---|---|
|Vote mode|The majority|A fault; the minority space is corrected per transaction (roll back its own execution, apply the authoritative result)|Nothing beyond the spaces|
|Primary-space mode (design; implementation pending)|The result of the primary space; there is no vote|Expected, not a fault; the other spaces are synced to the primary's result per transaction|A liveness backend (below)|

In primary-space mode the primary is chosen from a successor order configured in advance (for example S1, then S2, then S3) that is identical in every coordinator, so coordinators never disagree about who is primary. Primacy only moves forward: when the primary dies, the next space in the order takes over with a higher generation, and a recovered former primary rejoins at the end of the order. The coordinator logs the primary's result before it answers the caller, so a new primary is synced from that log and nothing is matched twice. The mode suits conflict-heavy work, such as matching a market or settling a hot account, because one space decides the outcome and the uncertainty of concurrent execution is removed.

The cost of primary-space mode is resources, not throughput. Whether a space is dead is decided by a pluggable liveness service outside the transaction path (keepalives are asynchronous and the generation check is a single comparison):

|Liveness backend|Use|
|---|---|
|etcd lease (default)|Production; a three-node etcd cluster. A space that loses its lease fences itself.|
|ZooKeeper (Curator) or Kubernetes Lease|Optional, for sites that already run one|
|In-process timeout|Single-host tests and S++ Community|

### Joining a space and the coordinator log

A new or recovered space joins by a block-by-block rolling snapshot. The coordinator assigns a source space, which freezes one block at a time, forwards the operations it holds for that block, sends the block and unfreezes it; all other blocks keep working. The joining space overwrites the block, applies the forwarded operations and answers for that block from then on, so it comes online partly before it is complete. Until all its blocks are synced it returns results only for synced blocks, and the coordinator corrects any early result per transaction. If the source dies, the join resumes from another normal space.

The coordinator keeps the only flow: a log of every command, written before the command is sent and completed when the results return, and shipped to a hot-standby coordinator. With no standby, the coordinator writes the log itself. There is no coordinator election and no lease between coordinators; a deployment gives the application one address by ordinary hot-standby means. Spaces hold no log and no file of their own.

## Nested Boundaries

REQUIRED joins the current boundary; ending it does not commit separately. Payment uses it for a logical scope, not independently committing payment before order.

REQUIRES_NEW is independent and does not automatically enter the outer recovery chain. Independent account opening may remain completed after outer failure and needs its own handling. Appendix E describes example-backend propagation support.

## Automatic Quantum-First Planning

Ordinary updates are built-in and contain no business query, calculation or validation. Scenarios supply complete facts through preparation and quantum results.

Ordinary saves do not affect quantum inputs or outcomes; fixed quantum deltas can be aggregated or reordered only under the applicable command and settlement constraints. The compiler therefore schedules quantum transactions before ordinary updates within a boundary, allowing unordered or merged execution. Serial groups arrange post-settlement calculations and validations before ready saves run concurrently. Runtime supplies context, resources, joining and failure handling. “After quantum services” describes phases; LOCAL can still commit them together at the end.

## Business Rejection and Technical Failure

SPP omits `try/catch/throw`: business conditions are explicit checks, while APP defines technical-failure policy and runtime/PHY execute it. A failing check exits its enclosing bare block; at transaction scope it rolls back the transaction. `breakTransaction` rolls back from any depth (Chapter 15).

A database failure is not evidence that an order is absent; a payment timeout is not evidence that settlement failed. APP must confirm uncertain outcomes before retry or business disposition. Generated Java and runtime may use exceptions internally. See [participant execution](../references/spp-participant-execution.md).

## Business Failure Compensation

SPP handles business failures: once conditions are known not to hold, what should happen to established results? Different businesses may choose different responses.

Insufficient inventory may lead to waiting for restocking or cancellation and refund. The framework confirms reservations and payment, but cannot choose for parties. `transaction { ... } fail { ... }` expresses post-failure business operations. Technical execution and recovery occur first; the adjacent fail receives failure facts. Its saves use a new explicit transaction.

|Failure|Decision Required from Business Developers|
|---|---|
|Admission rejects before changes|Reject with reason; do not refund a debit that never happened|
|Inventory held but later business validation rejects|Whether to cancel, releasing the actual reservation if canceled|
|Payment settled but fulfillment impossible|Keep payment for later handling, or cancel, refund and release holds|
|Application independently accepted but approval rejected|Keep for retry or mark rejected/canceled, and decide fee treatment|
|Goods delivered but later business cannot finish|Return, refund or another remedy; state changes do not return physical goods|

These are decisions, not a universal instruction to reverse all steps. Uncommitted changes can roll back; quantum services automatically reverse original transactions without a separately written business inverse. Business still decides cancellation, release or continued fulfillment. Later partial refunds or fees are new activities, not erasing original payment history.

Compensation respects layering. Refund eligibility is SPP; timeout executing the refund is APP. SPP defines qualifications, amounts and result; APP confirms, retries and recovers. Timeout is not business rejection.

## Example: Retain an Accepted Reservation and Record Rejection

Petstore saves acceptance before reserving inventory. With ten available and eleven requested, acceptance exists but reservation cannot settle. The scenario retains the original number and records rejection for insufficient stock. From the [actual scenario](../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp), omitting initial checks:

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

The first transaction independently saves acceptance; failure of the later one does not delete it. Success marks RESERVED. Failure first rolls back uncommitted effects or automatically reverses the settled quantum phase, then enters fail.

`ResultInfo` is a built-in scenario participant, not an input declaration. The example acts only for ROLLED_BACK or REVERSED: confirmed rollback or recovery of committed phases. It re-queries stock, calculates rejection and saves state in a fresh transaction, outside the failed boundary.

[Rejection calculation](../../demos/petstore/src/main/spp/petshop/reservation/petshop-35-reservation.spp) marks REJECTED and distinguishes INSUFFICIENT_STOCK from RESERVATION_NOT_COMPLETED using recovered stock and requested quantity. Ten available against eleven yields the same reservation number, insufficient-stock reason and unchanged 10 available/0 reserved. A later ordinary-save fault despite sufficient stock instead records reservation not completed.

fail does not manually add inventory back. System rollback or automatic reversal handles that; fail expresses the business choice to preserve acceptance and record final rejection.

Unknown outcomes give RECOVERY_REQUIRED, so this example does not declare safe rejection. fail may record pending verification facts, but technical failure continues to APP and is not considered recovered merely because fail ran. After successful handling, status remains FAILED with handled true, rather than converting the original transaction to success. Current support is outer transaction fail in serial scenarios; multiple input contracts use `fail(targetContract)`. See [failure and system results](../references/spp-transaction-failure-handling.md).

## Technical Recovery Policy

APP defines original-request confirmation, permitted retries, durable recovery tasks and escalation. A timeout alone does not trigger cancellation or refund. The same policy applies to compensation execution: confirm actual effects and prevent duplicates before reporting completion.

## Report Actual Results

Request failure may mean no commit, partially committed phases or an unknown outcome. Settlement and recovery evidence determine actual state; an HTTP error alone does not prove rollback everywhere.

Explicit transaction semantics and deployment capabilities turn boundaries into reliable promises. Appendices D and F state detailed support.


---

<a id="section-23"></a>

# Chapter 20 — Quantum Properties, Call Bounds and Conserved Settlement

Balances and inventory frequently face concurrent changes. “Enough when queried” is insufficient; actual settlement requires bounds and consistency. Quantum properties and services make that need explicit.

## Properties and Deltas

Petstore declares wallet quantum and defines bilateral funding:

```spp
quantum update transferWalletFunds(
    Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

The arrow moves one amount from the first position to the second. The amount is evaluated once, a negative or null amount is rejected, and zero has no effect. The compiler rejects a direct assignment or increment of a quantum field, so a transfer is the only way to change one. Two roles of one entity can move the same attribute between different keys, and writing the same endpoint on both sides is an error. Several transfers in one service are several movements, each with its own amount. The service states the relationship; bounds specify this call's range. Limits generally belong to wallet-role properties, so scenarios query them before passing them. One transfer service can serve wallets with different limits.

## Transfers over a Collection

A slip with several lines moves each line's units between two holders. The quantum update loops over participant collections and each iteration is one conserved transfer; the whole slip is all or none:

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

The two collections can be roles of one player, or one collection of the player. Each element is a distinct position of the player's conserved attribute. A transfer endpoint must be a participant parameter or an element of a loop over a participant collection parameter, otherwise compilation fails with `SPP_QUANTUM_LOOP_ENDPOINT`. A position is one object: key it once in its collection however many lines move it, because a key that occurs twice is rejected with `QUANTUM_COLLECTION_IDENTITY_REQUIRED_OR_DUPLICATED`.

Instead of the nested loops and `if`, the transfer can name its two positions with a filter and `.one`:

```spp
quantum update moveSlip(Slip, Giving[], Receiving[]) {
    for (SlipLine line : slip.lines) {
        Giving source = givings[owner == slip.giver && kind == line.kind].one;
        Receiving target = receivings[owner == slip.taker && kind == line.kind].one;
        source.pieces -> target.pieces : line.units;
    }
}
```

Each `.one` yields exactly one element of the collection parameter, and the local is that element, usable as a transfer endpoint. A line with no matching position is `QUANTUM_MATCH_MISSING`, and one matching two is `QUANTUM_MATCH_AMBIGUOUS`; either rolls back the whole slip, where the nested loops would silently do nothing or transfer twice. The key must cover the whole position identity, otherwise the compiler reports `PICK_KEY_INCOMPLETE`; fields that the find hydrating the collection already fixes may be left out. `.first` and `.last` state which of several matches to take. The same expression reads one element in a calculate or check.

The transaction locks positions in a consistent order, by attribute and then position key, to avoid cyclic lock acquisition. Bounds are checked once per command for each constrained position, against its authoritative starting value plus the net delta of all legs in that command. Intermediate leg balances are not separate admission conditions. If any bound fails, the entire command is rejected without applying any leg. Every position a call can debit, including the elements of a loop, needs an explicit entry in the call's `bounds` block, named by the scenario argument; an unlimited debit is written `[null, null]`, and a missing entry is the compile error `SPP_QUANTUM_BOUND_REQUIRED`. The limit is a fact of the business transaction, usually read from the contract, so it is not declared on the account. Credit-only positions need no entry. An empty slip applies no transfer and is rejected. A boolean fact that nothing set is `false` in generated models.

With S++ Enterprise, several domains can be composed in one application on one QService: the application binds every domain's quantum store to the same endpoint and namespace, and a consumer domain whose quantum roles are all played by other domains declares no store of its own. One transaction then reaches the service as one command covering every store it touches; stores bound to a different service are still reported as a distributed transfer that is not yet supported. Each domain contributes its own quantum definitions to the shared store; an attribute declared by several domains must be declared identically, or deployment fails with `QUANTUM_DEFINITION_CONFLICT` naming both domains. A play that moves no quantum needs no coordinator in any transaction mode, because the consumer only reads the provider's record. The service also enforces call bounds itself, inside the command, so no leg is applied when a bound is violated; the committed value of one quantum can also be read from the service without taking part in a transaction. The client reads the quantum facts of repository objects through that committed read, so a scenario sees its own settled commands, and a position is opened, idempotently, once the owner object has committed.

## One Update Is One Command

A `quantum update` is one command. An amount that reads a quantum field reads the value the position held when the command started, whatever the order of the statements. An earlier transfer of the same update does not change what a later statement reads:

```spp
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.cash -> origin.hold : dest.cash;
}
```

With `dest.cash` equal to 30 and `transfer.amount` equal to 10, the second transfer moves 30, the old value, not 40. The legs of the command net as one group and the bounds are checked once on the net result. To use the result of a transfer, read it after the update, in the scenario or in a later update.

## Transfers Stay in Quantum Services

The arrow appears only in a `quantum update`. A calculate computes amounts and a check decides admission; neither moves value, and the compiler rejects a transfer inside a calculate with `QUANTUM_TRANSFER_IN_CALCULATE`. Scenarios only orchestrate.

A quantum update may use locals, `if`, bounded `for`-each loops, `break` and `continue`; `while` is not allowed, so every service terminates. Control flow may depend on quantum values read at execution time, which lets an amount that depends on a current balance be evaluated where the balance is held instead of read first and transferred later. A service may create array elements with `new`, add them to a participant array and transfer into them in the same command. Non-quantum outputs such as a match report are ordinary participants. The S++ Exchange (rebuilt from the open-source OPEX exchange) order book in Chapter 38 uses these forms; one reconcile round is one quantum update containing many transfers.

## Query Wallet Limits First

A normal wallet may range from zero to 10,000 US dollars, while overdraft permits −500. Such facts belong to particular wallets rather than a hard-coded universal nonnegative transfer rule.

Payment queries the source lower bound; funding queries the destination upper bound; transfers obtain both sides' relevant limits. Adding 300 to 9,800 with a 10,000 maximum violates the range.

Limit queries retrieve settlement rules; balance queries support display or preliminary judgment. The scenario passes the limits, and execution checks them against actual settlement values. An earlier balance cannot guarantee success.

## Bounds Apply at Settlement

Two requests see 100 and each pays 80. Both preliminary checks can pass, but at most one settles without overdraft. The quantum implementation processes current values and checks constraints before commit.

Limits are evaluated before the call; null disables that direction's check. It does not mean unknown amount or replace a legitimate funding source. Eligibility remains explicit validation.

For each constrained position q, let x(q) be its authoritative value and Δ(q) the sum of incoming amounts minus outgoing amounts in the command. Admission requires L(q) ≤ x(q) + Δ(q) ≤ U(q), omitting an unbounded side. For example, a position at 100 with lower bound 0 can send 150 and receive 80 within one command: its net delta is −70 and its final value is 30. The intermediate −50 is not a rejection condition. Separate commands do not share this netting permission; concurrent commands still require correct admission and atomic settlement. Conservation and all other constraints remain mandatory.

## Conserve Actual Relationships

Payment source decrease and destination increase match. Reservation moves available to reserved; shipping reserved to sold. Each goods identity conserves separately; another product's increase cannot hide this one's loss.

Money and inventory use different dimensions, not one numerical conservation equation. They can cooperate under a scenario with separate conservation groups and an overall transaction or recovery plan.

## Settlement Results and Participant Completion

The framework fills participants with settlement results. These describe the transaction's facts, not a global simultaneous snapshot across sources. Later transactions can continue changing values.

Ordinary prepared inputs remain stable as agreed; dynamic quantum facts belong to quantum execution. Business must not bypass it to save nonzero balance changes.

## Automatic Inverse Transactions

Recovery applies opposite deltas to the original settlement participants, preserving later changes rather than restoring old balances. The system owns identity, deduplication and technical recovery. Chapter 21 distinguishes this automatic inverse from business reversal and compensation.

## Coordinator Log and Restart Recovery (S++ Enterprise)

The QService coordinator answers a retried request with the result of the first attempt. It keeps recent results in memory and appends every result to a log that a background thread writes to disk, never once per request. Seven runtime keys shape this, each documented with its default in the QService runtime-keys reference that ships with S++ Enterprise:

|Key|Default|Effect|
|---|---|---|
|`qservice.log.dir`|empty (memory only)|Directory of the coordinator's persisted log. One coordinator per directory; files older than the idempotency validity are deleted.|
|`qservice.log.flushMillis`|20|How often the log thread writes what accumulated. A crash loses at most this interval from the file; no request waits for it.|
|`qservice.log.payloadCapBytes`|67108864|Size bound of the stored response payloads of order requests, so a retry returns the same fills. The oldest payloads age out; a retry of one of them is answered as in doubt and never executed again.|
|`qservice.seq.ring`|4096|Records in the coordinator's in-memory ring of recent results; older ones are answered from the log. Needs its own CPU core for the log copier thread.|
|`qservice.seq.serial`|off|Layout of the requester serial (`sep:<c>` or `fixed:<n>`) that lets the coordinator number requests instead of hashing keys. Change it only with the log empty or retained.|
|`qservice.space.seqRing`|16384|Records a space keeps per coordinator of the sequence numbers it applied, used to rebuild the tail a restarting coordinator did not flush.|
|`qservice.lane.groups`|true|Lets the typed transfer lane run groups of three or more plain legs; `false` sends every group through the generic path.|

After a restart the coordinator reads its log files, so retries are answered from them and numbering continues above the earlier incarnation. It also asks a majority of the spaces for the highest sequence number they applied and for the records its log did not flush, and numbers above them. Exactly-once across the crash of one coordinator rests on its hot standby holding the entry markers.

There is one documented window. If both coordinators die together within the last `qservice.log.flushMillis`, the guarantee is best effort. A retry from a sender the log knows, whose number lies just above its last flushed number, is answered `IDEMPOTENCY_IN_DOUBT` and is not executed; the guard answers at most as often as the unflushed tail is long, so a genuinely new request in that range can be refused the same way, but never executed. A sender the log has never seen, whose first requests fell inside the unflushed tail, is not guarded, and its retry can be executed again. The window is at most `qservice.log.flushMillis` of traffic.


---

<a id="section-24"></a>

# Chapter 21 — Rollback, Inverse Transactions, Reversals and Compensation

“Undo” hides distinct duties: uncommitted rollback, settled-fund reversal, new business reversal and external compensation. Distinguishing them explains failure outcomes and recovery scope.

## Rollback Undoes an Unfinished Transaction

Technical rollback removes the current transaction's effects, retaining evidence and other independent committed results. Resources and protocols determine scope.

Committed Saga nodes are outside their original local transactions. The failed node can roll back its uncommitted effects; prior successful nodes need separate recovery.

## Ordinary Updates Can Also Be Automatically Reversed

Built-in ordinary updates contain no calculation or query for completion. They save already prepared facts. Systems can retain before facts and resulting versions to undo writes without a reverse service recalculating old values.

An address changes from A at v8 to B at v9. Recovery can restore A only if current version still equals this write's v9, and must produce a new version. Reverting the marker to v8 could wrongly accept formerly stale requests.

If another request produced C at v10, recovery cannot overwrite it. Even if values happen to return to B, the new version still matters. Version check and restore must be one atomic conditional operation, not a check followed by unconditional write.

Quantum reversal negates a delta while retaining later deltas; ordinary recovery restores facts only while the version qualifies, without later writes. Conflict requires APP confirmation and handling, not overwriting subsequent results.

## Recovering Mixed Cross-Domain Transactions

One SPP boundary may update different domains, processes and databases. It expresses joint business requirements, not a shared local database transaction. APP plans and PHY capabilities determine restoration.

Consider four updates:

|Update|Effect|Domain|
|---|---|---|
|Q1|Buyer wallet −100, merchant funds +100|Payment roles' domains|
|Q2|Available stock −1, order hold +1|Inventory|
|U1|Save order and agreed lines|Order|
|U2|Save processing receipt|Receipt owner|

Q1 and Q2 conserve different dimensions. Roles can belong to separate domains while configured unified quantum execution handles deltas. Ordinary repositories may be called remotely. Current non-LOCAL plans complete the quantum group, execute ordinary phases and retain commit records. Multiple quantum requests can settle together; ordinary updates follow configured coordination.

**If the quantum group does not settle, ordinary execution stops.** A balance or stock bound can reject the whole group. Its resource removes uncommitted effects and U1/U2 do not proceed. A purchase cannot debit without stock or save a success receipt for no settlement. Unknown quantum commit requires confirmation, not definite rejection.

**If quantum settlement succeeds but ordinary commit fails, restore both appropriately.** Suppose Q1/Q2 settle, U1 executes and U2 reports a definite conflict. If U1/U2 belong to a supported XA or Seata AT ordinary scope, that coordinator first restores its writes, then the mixed plan automatically reverses the quantum group. Executing U1 is not proof it committed independently; status follows its phase.

```text
Q1 + Q2 settled
  → Execute U1 and U2
  → U2 definitely fails
  → Undo unfinished ordinary transaction
  → Automatically reverse settled quantum group
  → Confirm every recovery result
```

**Independently committed ordinary phases need their own recovery.** Under Saga, U1 may commit before U2 fails. Roll back U2's unfinished transaction, restore U1 in reverse committed-phase order, then reverse quantum changes. U2's rollback cannot remove U1. Version-protected restoration uses U1 before facts and written version; if no later version exists it can restore without business recalculation. Otherwise retain a recovery conflict under APP policy.

**Unknown phase outcomes require confirmation first.** A remote U2 timeout may mean the receipt committed or never ran. Current mixed plans retain pending recovery instead of immediately reversing earlier commits. APP queries the original request, then completes or restores according to actual records. Otherwise funds and stock could be undone despite successfully saved order and receipt.

**Recovery failure means recovery remains incomplete.** Failed U1 restoration or lost quantum-reversal response retains original and recovery evidence. Current implementation records a failed recovery phase and still attempts others, potentially producing partial recovery. Every result must be checked; “recovery started” is not “fully undone.” APP defines later confirmation, retry and handling. Quantum inverse deduplication prevents duplicate refunds, and permitted business during recovery follows explicit policy.

Rollback concerns the uncommitted phase; quantum inverse restores committed deltas; ordinary reversal restores qualifying versions. A later bank reversal is new business, not this automatic failure recovery.

These capabilities need before facts, versions, records and backend protocols. Shared databases do not imply shared connections, and naming XA, Seata AT or Saga does not prove deployment guarantees. Multi-process deployment and the distributed transaction engines (DTM, TCC, Seata) are S++ Enterprise modules; S++ Community runs in one process. See [environments](../references/deployment-environments-and-physical-defaults.md) and [storage contracts](../references/transaction-storage-v1.md).

## Local Rollback and Split-Storage Recovery in the Bank Case

The bank case in Part VII, Chapter 33 provides a concrete comparison: cash reversal has already applied reverse fund movements when saving reversal postings fails.

|Deployment and Failure Point|Actual Funds and Ordinary Facts|System Outcome|
|---|---|---|
|Shared local transaction resource; reversal postings fail to save|Funds, the original-transaction flag and reversal contract roll back together; the original remains unreversed|`ROLLED_BACK`|
|Separate quantum and ordinary storage; posting save fails after some ordinary stages commit|Quantum inverse transactions restore funds; ordinary flags or reversal contracts may remain|`RECOVERY_REQUIRED`, `handled=false`|
|Saving the failure-disposition record also fails|Preserve the original failure, actual recovery state and secondary disposition failure|Entering `fail` does not establish successful disposition|

The case's split-storage repository has not yet implemented automatic recovery for committed ordinary stages. This does not change the principle of version-guarded automatic reversal, but shows that the backend protocol must actually be implemented and verified. Recording reconciliation facts is failure disposition; restoring funds and ordinary records is transaction recovery.

Tests also change an original contract's version after it has been queried, verifying that reversal cannot overwrite a later change. Even when split-storage funds have been restored, earlier ordinary stages may remain. The system preserves the pending-recovery result rather than allowing a direct retry to hide it. The [case verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) documents the persisted outcomes.

## Automatic Inverse Transactions Retain Later Results

Starting at 100, +50 then +20 gives 170. Reversing the first subtracts 50, leaving 120. Restoring a snapshot of 100 would erase the second activity.

The system inverses original settlement components and maintains participant identity, duplicate protection and confirmation. APP handles technical confirmation and recovery. Failure of the inverse request does not prove the inverse did not settle.

## Technical Compensation Is Declared in APP

Restoring committed ordinary phases is technical work, so the scenario does not orchestrate it and the front end does not drive it. APP names the compensating service for each phase. A compensated service and its compensation both declare the resource they run in and the argument snapshots that serve as recovery evidence (the call-time image before, the image after):

```app
at resource(shopRecords) snapshot(before, wallet.credit) snapshot(after, wallet.credit) compensate(releaseCredit) reserveCredit;
at resource(shopRecords) snapshot(after, wallet.credit) releaseCredit;
at resource(shopRecords) snapshot(before, stock.available) snapshot(after, stock.available) compensate(restoreInventory) deductInventory;
at resource(shopRecords) snapshot(after, stock.available) restoreInventory;
at resource(shopRecords) snapshot(before, salesOrder.total) snapshot(after, salesOrder.total) compensate(cancelSalesOrder) openSalesOrder;
at resource(shopRecords) snapshot(after, salesOrder.total) cancelSalesOrder;
```

The compiler checks that each target is a registered local update with recovery evidence (an after-image snapshot of its arguments), and that compensation targets do not chain further compensation. With `sagaImplementation = SEATA_SAGA` in PHY, the scenario's transaction group is compiled to an Apache Seata state machine, which runs the steps and, on failure, calls the declared compensations in reverse order; a missing coordinator or state store fails at startup instead of falling back silently. Pure quantum services take no object compensation: their reversal is the negated-delta request handled inside the quantum service.

## Business Reversal Is a New Activity

A bank reverses a completed transaction for business reasons by querying the original, checking eligibility and forming a new result. Original principal and interest components must be restored, not recalculated under today's policy.

It has its own transaction and failure handling. Cross-day rules, later dependencies, disbursed funds and external effects may constrain eligibility. This differs from technical rollback before original commit.

## Compensation Requires Business Decisions

Consumed goods or irreversible external effects may require another remedy. Content, triggers and completion criteria must be agreed; systems execute, record and retry the defined rules.

Automatic quantum inverses and version-qualified ordinary restoration do not decide physical returns or substitute fulfillment. Database restoration cannot erase external effects, and later ordinary versions prohibit forced old-value restoration.

## APP Converts Definite Technical Failures into Business Failures

Conversion requires a known outcome and agreed business meaning. A definitely rejected unique-key write may become “number already taken”; optimistic conflict may become “information changed; reconfirm.” SPP handles the result without database error types. APP defines these mappings explicitly, rather than classifying every error as one rejection.

Timeout, disconnection or lost commit confirmation can occur after commit. They indicate absence of a definite response, not business failure. APP confirms before returning success or rejection; until then, retain uncertainty and technical recovery, without triggering business compensation.

Separation therefore permits cross-layer failure information: definite, meaningful failures become business failures; uncertain ones require confirmation first.

## Evidence and Coverage

Stable request identity and result lookup are essential when confirmation is lost. Appendix F distinguishes implemented recovery paths from unresolved coordination and compensation coverage.


---

<a id="section-25"></a>

# Chapter 22 — Generation, Physical Resources and Runtime Configuration

Declarative models must become executable code, interfaces, repositories and resource access. Generation performs this conversion and checks model-implementation contracts. Reading output reveals declarations' effects.

## From Models to Runtime Artifacts

The compiler combines models, calls, role relationships and transaction boundaries with APP/PHY to generate Java models, services, mappings, OpenAPI, DDL and runtime catalogs. Chapter 12 explains the review benefits of deterministic generation.

Maintain rules in source directories and configuration, not generated Java in target: direct edits may be overwritten by the next build.

## Generation and Startup Checks

Generation detects undefined facts, ambiguous binding, illegal calls, unsupported propagation and contradictory resources. Startup checks actual override parameters, environments, identities, provider contracts and readiness.

Resolution does not depend on file names. All domains are validated before any is generated, and APP files are compiled in two passes (tables first), so a provider may sort before or after its consumers, two domains may play each other's roles, and one domain's tables and scope may be split over several APP files. A table or service declared twice is reported with both declaring files.

Static checks do not prove current remote settlement capability, and startup does not replace concurrency or fault tests. Each supplies different evidence.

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

`@parameter` selects the method (GET, POST, PUT, PATCH or DELETE; PUT without it), `@payload` maps path, query and body names to participant fields and back, and `@rejectionStatus` maps the rejection codes of a domain to statuses, with technical failures always 500. Names are checked at compile time. The generated OpenAPI carries the declared methods, query parameters and statuses, and a runtime dispatcher serves them. For the other direction, a PHY `remote` declaration with `adapter openApiClient` calls another REST service while the remote atomic stays unchanged in SPP and APP; business outcomes such as an absent party are mapped from status codes. Money travels as a plain decimal with its scale preserved (120.00 stays 120.00) in requests, responses and path or query values.

## Hosted Pushdown into QService

Some quantum services read and change a structure that lives with the balances, such as an order book. APP can declare them a push group so that they execute inside QService (an S++ Enterprise module) next to the data. From the S++ Exchange (rebuilt from the open-source OPEX exchange) case:

```app
push group OrderBook services recordBuy, recordSell, reconcile, cancelOrder;
check pushdown strict;
group value OrderBook Market on MarketAccount.symbol;
schedule reconcile(config, market, report) after recordBuy, recordSell;
```

Services that share a non-quantum structure move together; the compiler warns when a group is incomplete and `check pushdown strict` makes that an error. The scenario sends parameters in one command and receives the report or ticket in the reply; configuration, logs and history stay in the application. `schedule` declares that a reconcile round follows each entry; S++ source itself contains no endless loop.

The publish build reads the checked S++ bodies and generates the group's Java methods. The hosted loader verifies the signed archive, links the group and runs signed smoke vectors before registering it. No server code is written by hand for the group, and without QService the same services run through S++ Community's general translation with the same semantics, though without the same efficiency. Chapter 38 reports the parity checks and measurements.

## One Source, Several Runtimes

The business source stays the same when the runtime changes. The compiler takes the same SPP, APP and PHY and emits one of three things.

|Target|Command|Emitted project|
|---|---|---|
|Native S++ Community runtime|The Maven build above|The generated Java application of this book's demos|
|Spring Boot and MyBatis|`spp build --target spring-mybatis`|A standalone Spring Boot 3.5, MyBatis, Java 21 project: controllers, services, mapper XML, schema, OpenAPI and JUnit tests translated from the `.spptest` files|
|TypeScript on NestJS and Kysely|`spp build --target ts-nest`|A standalone Node 22 project: Nest controllers and services, typed Kysely repositories, PostgreSQL schema and Vitest tests|

**Choosing a target.** Take the native runtime when the application needs several domains in one process, role performers, hosted services or the native test runner. Take `spring-mybatis` when the maintainers will own a plain Spring Boot and MyBatis project, and `ts-nest` when they will own a Node 22 and PostgreSQL project; both emit ordinary code that needs no S++ runtime library. Anything distributed is S++ Enterprise whatever the target. Technical settings that are not business rules, such as implementation bindings, 64-bit decimal storage, hosted keys and the concurrency mode of a table, are APP declarations and never compiler switches; [Appendix H](#section-54) lists them with the commands.

The message is that **S++ is the source and Spring or Nest is a target**. The emitted project is ordinary code in a widely used stack, and it needs no S++ runtime library. Leaving S++ is therefore always possible; that is a statement of trust, not a recommendation. Rules still change in the S++ source, never in generated files.

Every `check`, `calculate`, `query`, `update`, quantum update, role projection, enum, date and decimal operation is lowered independently for each target, so the target never reinterprets the business meaning. A construct a target cannot yet express is a build error that names it; the build never publishes a half-translated project. A quantum update becomes one local database transaction: rows are locked in a fixed table and key order, the legs are staged, each position's final balance is checked against its declared bounds, and only then are the writes and the transfer journal committed. A bound violation rolls back and returns the same business rejection as the native runtime.

### Community runs in one process; Enterprise distributes

S++ Community emits and runs a single process with LOCAL transactions on one database. Distribution is S++ Enterprise. Asking a target for a distributed deployment without it fails with a diagnostic (`SPRING_TARGET_ENTERPRISE_REQUIRED` or `TS_TARGET_ENTERPRISE_REQUIRED`) and never falls back silently. The compiler reads the unchanged business source; PHY chooses the technology, and an Enterprise module emits the deployment, wiring and migrations.

Two decisions are kept apart, and the book's two coordinators map onto them.

- The **transaction coordinator** decides whether a source transaction completes or compensates across its participants. Enterprise uses established open-source engines (Seata, DTM) rather than a home-made one, and the generated code carries the fences and the compensation that such engines require: reserved columns and Try, Confirm and Cancel for TCC, undo images for ordinary rows with Seata AT, saga steps with their inverses.
- The **space coordinator** decides the outcome of one quantum group across the replicated spaces of QService. It stays in Java. The generated TypeScript client contains no voting or correction logic: it encodes a command, sends it with a stable idempotency key, receives the receipt and subscribes to pushes.

|Deployment|Spring Boot + MyBatis|NestJS + Kysely|
|---|---|---|
|LOCAL (S++ Community)|Supported source shapes|Supported source shapes|
|Seata TCC and AT; DTM TCC (S++ Enterprise)|Implemented for the Petstore slice; reverse-transfer TCC planned|Seata has no Node client and is not offered; DTM is in development|
|QService, topology T2 (S++ Enterprise)|Planned generated wiring|Planned generated wiring: a Java space-coordinator sidecar on the application host plus the thin TypeScript client|
|Central quantum store, SAGA, Temporal|Planned|Planned|

Topology T2 has three process roles: the application, the Java space-coordinator sidecar and the independent space servers. The two hops are mutually authenticated TLS 1.3. Durability comes from replicated in-memory spaces, not from a disk write per transaction, so the spaces belong in independent failure domains. A focused proof ran the Petstore payment and refund through a Java client and through a generated-style TypeScript client against the same sidecar and two space servers. Both clients, each with an identically seeded wallet, saw the same steps:

|Step|Receipt|Wallet (cents)|Merchant (cents)|
|---|---|---:|---:|
|Pay 3.75 from a 10.00 wallet|SUCCESS|625|1375|
|Resend the identical payment|SUCCESS, original receipt|625|1375|
|Try to pay 99.00|BUSINESS_FAILED (bound rejected)|625|1375|
|Refund with a new reversal key|SUCCESS|1000|1000|

This proof covers one journey over the existing Java boundary. It is not generated wiring, a full application or a physical-host failure test, and it carries no performance claim.

### Parity

Each target runs the same business cases as the native runtime. The cases translate the `.spptest` assertions and the Java acceptance cases, compare HTTP status, reply, business rejection and the stored database state after each case, and run on H2 and on PostgreSQL 16.14. Counts from the Basic main at `816d0569` (release 26.12 "Altair"):

|Demo|Cases|Native (H2)|Spring (H2)|Spring (PostgreSQL 16.14)|
|---|---:|---:|---:|---:|
|Petstore (several domains)|68|68|68|68|
|Bank Deposit|90|90|90|90|
|Invoicing|12|not listed|12|12|
|Wallet ledger|11|not listed|11|11|
|Booking|9|not listed|9|9|

The NestJS target is newer: the acceptance gate defined for it is the same Invoicing and Wallet ledger cases on PostgreSQL 16, and the book gives no TypeScript count for those cases until that run is published; the credit card case below is the only TypeScript count reported. The Spring parity run covers one database per application; multiple databases, network failures and the distributed modes above are outside it.

> **Case: an open credit card platform.** [`spp-credit-card`](https://github.com/lidonge/spp-credit-card) is an issuer-side credit card platform written in S++ under the Apache-2.0 licence and mapped to the BIAN 14.0 service landscape. Its sixteen domain packages hold 111 scenarios, and the S++ sources are the requirements: no separate rule catalogue exists. It has 269 native S++ tests, built and run in CI against the public S++ Community SDK. It runs on the native S++ Community runtime, and the same 269 tests pass on the TypeScript target (Node 22 with PostgreSQL 16) and on the Spring Boot with MyBatis target (H2 and PostgreSQL 16, none skipped). A cross-domain call that has neither a fake nor a locally deployed provider fails loudly instead of passing. The S++ Enterprise deployment is planned, not yet available.


## Numbers and Resources

PHY selects representation and capacity; APP organizes technical mappings. SPP specifies rounding; inexact unsupported conversion must fail rather than silently alter meaning. An application may also declare the in-memory decimal representation in APP, for example `decimal default (32,14) as long128;` (Chapter 24).

develop and testing can use different deployments and plans for one scenario. Compare selected environment, generated catalog and startup arguments rather than using artifacts from one to prove another.

## Verify That Declarations Are Honored

A successful build establishes source-generation checks, not actual business completion. Execute scenarios and verify results. The later Petstore practice follows requirements through fund and stock movement to show the architecture as a complete system.


---

<a id="section-26"></a>

# Part V — Separating Business and Technology

Business scenarios describe participants, calculations, settlement and failure handling. We now examine the technical capabilities surrounding them: performance, security, reliability, observability, governance and evolution.

Using different needs of one order, this part introduces caches, on-demand data, protection, idempotency, duplicate guards and governance. APP selects strategies and interception scope; PHY binds Java technical services, resources and protocols. New technical implementations can extend capabilities without technical calls in SPP. Chapter 23 shows how APP binds a collection to a library implementation and describes the planned interceptor for changing service inputs or outputs. Chapter 27 builds a custom service hook.


---

<a id="section-27"></a>

# Chapter 23 — Benefits of Separating Business and Technology

Technical capabilities should be reusable without changing business contracts. Chapter 12 defines the layer boundaries; this chapter shows how APP interception and PHY bindings implement that separation. It ends with the two mechanisms behind it: the interceptor, a wrapper above a service, and the implementer, a wrapper below a declaration.

## Review, Adaptation and Reuse

A discount change belongs to SPP; a new customer endpoint belongs to APP/PHY. A replacement provider must preserve facts, effects and failure semantics, not merely types: timeout cannot become “not found.”

Shared request identification, encryption, tracing and throttling reduce duplicated technical implementations across orders, reservations and funding. Configuration selects the scope; implementation and verification establish the guarantees.

## Bind Java Technical Services Through APP Interception

Capabilities need not all be built into the compiler. Technical developers can implement Java services and bind them around scenario or atomic calls. SPP remains business; APP chooses targets and stages; PHY chooses classes and parameters.

To record all shop-service durations without modifying each payment, order or query, Petstore's [technical APP](../../demos/petstore/src/main/spp/petshop/technical-services.app) declares:

```app
technical services { invocationTrace; }
intercept services {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}
```

`invocationTrace` names a capability. `intercept services` matches all generated services in this domain, including scenarios, ordinary CRUD and quantum services. `intercept scenarios` limits it to scenarios; `intercept findBuyer, reserveShopPet` selects named services. This is a technical binding, not a business call to a logging atomic service.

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

The interface exposes read-only service identity, kind, trusted headers, duration, validation result and technical error, not mutable participants. It directly supports observation and identity-based control. Data rewriting, query replacement or response changes need suitable adapters. Java capability can evolve while business ownership stays explicit. See the [interception protocol](../references/app-technical-services.md).

## Two Ways to Separate Business from Technology

A service hook wraps a business call from above. APP selects the call and the stage, and PHY names the technical class. A collection implementer works below a declaration. APP selects the data structure that will hold the collection.

### Interceptor: A Wrapper Above

An interceptor leaves the service's internals unchanged and adds technical behaviour at its input and output boundary. The design covers four uses:

- **Transform input or output**: encrypt a field, mask a card number.
- **Route**: send reads to a replica and writes to the primary, or choose a shard.
- **Short-circuit**: answer from a cache, or refuse a call that exceeds a rate limit.
- **Observe**: record metrics, audit trails and traces.

Why any business service can be intercepted follows from the S++ theory: all business decomposes into b*p, a behaviour applied to a participant. The behaviour of a technical concern is itself a b*p. Composing a technical b*p onto a business b*p yields a new, independent technical b*p, and the business b*p is not edited. Sharding, read/write splitting, caching and metrics are therefore compositions, not special language features.

The wrapper must preserve the business result. With the service hooks shown above, a read-cache handler can check for a hit in `before`. On a hit it can call `event.call().complete(cachedResponse)` to return the saved response. On a miss it lets the read run.

**Planned (A-400).** A general wrapper that can rewrite service inputs or outputs is planned, with explicit opt-in for the quantum path.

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
| Quantum path | Explicit opt-in planned for the general wrapper | Allowed |
| Correctness shown by | The technical b*p leaves the business result unchanged | Same business tests pass on default and bound implementation |

Use an interceptor when a technical concern must be added around a service; use an implementer when the declared semantics are right but the default representation is not the fastest for your workload.

With full separation, the contract between business and technology is the S++ declarations together with the business tests. Whether a swapped technical implementation is still correct, whether an implementer or an interceptor that must not change results, is decided by those tests. Test sufficiency therefore matters more than a quality metric: when every mutant of the business logic is caught by the tests, a technical swap that passes them cannot have altered the business, and that is the guarantee of decoupling.

## Optimization Must Honor Business Agreements

Display names may tolerate caching; payment cannot overwrite balances based on caches. Lists may return summaries, while returns need eligibility facts.

Business defines fact purposes and results; technology chooses strategies. It cannot omit checks or relax quantum bounds for speed or success rate. Freshness, recovery and outputs must honor agreements.

The next chapters discuss performance, security, reliable execution and governance. Facilities may reside in runtime, integration or adapters, without each becoming a remote microservice.


---

<a id="section-28"></a>

# Chapter 24 — Performance Through Caching and On-Demand Data

Optimize repeated access, read sets and output sets independently of business service granularity (Chapter 11).

## Observe Performance Before Choosing an Optimization

APP after/failure can collect query and scenario names, durations and faults, identifying whether product access or saving dominates. No timing code enters SPP. A Java collector can integrate metrics through PHY.

Current interceptors only expose invocation metadata. They cannot modify participants or return a cached answer while skipping a query. Observation fits directly; caches, field selection and response projection belong in query, repository or output adapters.

## Caches Reduce Repeated Access

Ten cart lines may reuse product information. Request caches reuse facts within a call; process caches share across requests; shared caches reduce source-domain reads across application instances.

Remote product names and categories can be cached locally. Business still calls role queries; technical cache hits complete facts without explicit “cache first, database next” in scenarios.

Keys must distinguish participant identity, loaded fields and version. Having a name does not imply having price and status. Freshness follows purpose: name display may tolerate age, while settlement needs authoritative mechanisms. Cached balances can support display or preparation, not settlement.

## On-Demand Queries Reduce Read Sets

A role chain may expose many properties while quotation needs only tier, price and quantity. Compile-time use analysis can form a required set, with queries retrieving its sources.

Buyer may include name, avatar, address and tier. Discount only needs tier; ordering adds address. Role granularity remains Buyer while loaded volume decreases.

Retain identity, internal baselines and loaded-property markers. An unloaded address must not become an empty saved address. Partial loading and saving need a protocol, not merely shorter SQL.

## On-Demand Responses Reduce Output Sets

Calculation input and display needs differ. Quotation may use addresses and complete pricing facts while showing only names, quantity, unit price and total.

APP can define output sets per entry: order summaries, detailed lines, or payment receipt and system result. Roles and contracts retain meaning; output adapters select allowed needed fields.

Queries determine retrieval; response selection determines disclosure. Internal sensitive facts need not reach the page. Selection must cooperate with permissions, masking and replay.

Current generated web interfaces mainly return completed input objects and result information. General projection, role-use query pruning and multilevel caches need further implementation and scope verification. These are optimization methods, not universally completed capabilities. Appendix C13 specifies conditions.

## Batching and Execution Paths

Independent goods can use batch or parallel queries. Quantum services can merge requests. Ready ordinary updates can save concurrently.

Calculations and validations normally run in the scenario process, avoiding network calls for small work. Compressing large payloads saves bandwidth but adds encoding cost and should follow measurement.

Measure full latency, read/output volume, cache hits and source calls. Faster lists that cause many later detail reads may need adjusted data sets. Appendix C gives experiments.

## Optimisation Layers

Performance work never edits business source. It happens in three places:

|Layer|What it may do|Example|
|---|---|---|
|Compiler, general|Lowerings that S++ semantics already grant to every program|Decimals by declared precision: up to 18 digits as a scaled `long`, up to 38 as an exact 128-bit value, wider as BigDecimal; overflow is an error, never a wrap|
|APP selection|Representation and structure choices for one application|`decimal default (32,14) as long128;`, `bind BookQueue.items : ring;`, a push group (Chapter 22)|
|Platform library referenced from APP|A general structure supplied by the platform (QService platform libraries are S++ Enterprise components), loaded by a versioned identifier|`sink orderPool using "qservice.order-book/1" { ... }`, an order-book index for an ordered row pool|

The compiler applies only what the language grants. A field that is too wide for a fast path is reported, not narrowed: precision is a business or APP decision. A structure the language does not imply, such as a columnar layout, is not introduced by the compiler; it must be selected in APP or supplied by a platform library. A platform library is general: the order-book sink serves any pool whose named queries read an ordered collection by partition, side, status and price, and the same checked queries run on the general index when the library is absent.

Hand-written versions are useful as lower bounds for estimating what remains, not as published results. Chapter 38 reports generated-code measurements together with the hardware they ran on.


---

<a id="section-29"></a>

# Chapter 25 — Encryption, Fingerprints and Security Services

Security protects requests, facts and results. Technical authentication and integrity do not replace business eligibility.

## Protect Transfer and Storage

Customer addresses may travel across domains and be stored. Integration can protect transport and select field encryption without business handling ciphertext, key choice or decryption calls.

Transport and at-rest encryption have distinct scopes and do not replace each other. Specialized facilities manage keys; PHY supplies endpoints and configuration. Rotation and upgrades affect adaptation while meaning stays stable.

Authentication and decryption may precede business; output encryption follows. Technical ordering has its own dependencies and is not arbitrarily exchangeable because business atomics can be concurrent.

## Fingerprints Identify Content; Integrity Protection Verifies It

A content fingerprint is a normalized digest for detecting change. A request number first transferring 100 and later 200 is not a retry; comparing facts or fingerprints detects the conflict.

Cover relevant content, including parties, not just amount. Consistent normalization avoids treating reordered fields as changed business. Identity identifies the call; fingerprint checks its content against the original.

A plain digest does not authenticate a sender or stop an attacker replacing both content and digest. Use authenticated message checks or signatures when protection requires origin and integrity. SPP receives verified facts; integration establishes trust.

Biometric fingerprints also belong to authentication. If business explicitly requires verified identity, that qualification and result enter business rules. Means and eligibility have separate places.

## Authentication, Permissions and Business Eligibility

Authentication establishes who calls, access control what entries and data they may access, and business validation whether this activity is eligible.

A logged-in buyer may query only authorized orders. Refunds additionally check ownership, delivery and deadlines. APP supplies trusted identity and protection; SPP expresses relationships and qualifications.

A submitted Buyer object is not proof of its identity, and a browser duplicate marker is not authentication. Integration verifies origin and binds trusted identity to participants before business processing.

## Technical Access Control with before

An internal entry may accept only specified verified callers. A Java technical service reads trusted headers in before and rejects unauthorized calls before business starts. APP selects entries, PHY selects implementation, and SPP needs no technical identity code.

before failure prevents invocation and enters failure with the original technical error. Trusted headers must already be established by authentication; arbitrary user values cannot become credentials. Ownership and payment eligibility remain SPP checks.

Current metadata excludes addresses, amounts and message contents. Field encryption, content fingerprinting and masking need data or communication adapters. Interception can audit calls, but committed-transaction evidence must also use transaction/storage records.

## Output Control and Audit

Order details may show a telephone number while lists show a masked one. APP can combine permissions, selected fields and masking, including logs and replay rather than only normal responses.

Technical audit records callers, entries, verification and traces. Business contracts record parties, amounts and processing results. Correlated identities support distinct safety and business inquiries without exposing keys or unnecessary sensitive facts.

Facilities can serve many scenarios, but algorithms, key management, authentication and permissions require implementations and scope verification. This chapter does not assume all security infrastructure is built in.


---

<a id="section-30"></a>

# Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution

A repeated request must not duplicate business effects. Distinguish request identity, business duplicate rules, concurrent writes and uncertain outcomes.

## Idempotency Identifies the Same Request

A 100-dollar payment may settle without its response reaching the page. Retrying the same identity and content should restore the result, not debit again.

Current remote-update protocols identify caller, caller serial and target service. Identical content replays original participant facts and result; changed amount or payee under the same serial conflicts. Registration tracks running, completed and recovery-needed requests, not just a seen flag.

An order number and technical request serial differ. One order has many processing activities; a retry must retain the original call identity. New serials on every retry prevent recognizing the same payment.

## Duplicate Guards Identify Repeated Operations

Transport idempotency concerns one request; UI guards also catch similar clicks with different serials. Repeated “add to cart” may be one accidental action.

APP declares identity keys, facts and a window, such as buyer, goods and quantity. After expiration, another addition can be legitimate; rejection must not be permanent.

Whether an order can be paid again is SPP business eligibility. Expired technical windows do not make it payable or imply no previous settlement. Both protections cooperate.

Current remote idempotency and UI guards are separate. Local calls do not repeat transport registration; quantum deduplication belongs to its backend. Queries do not replay through the update protocol; query caches are distinct. See [call idempotency](../references/app-call-idempotency-and-duplicate-guard.md).

## Optimistic Locking Protects Competition Between Different Requests

Two legitimate profile edits may share stale facts without being duplicates. Conditional updates compare query baselines and reject overwrites after new versions. Quantum services apply deltas and actual bounds.

Deduplication, versions and quantum settlement protect repeated calls, competing replacement and quantitative change respectively. One duplicate key cannot replace all three.

## Confirm Outcomes Before Retrying

Timeout may mean uncommitted work or lost confirmation of committed work. APP queries original execution or retains recovery status. Repeating an entire uncertain scenario can duplicate debit or acceptance.

Confirmed full restoration with no independent stage committed may permit retry. Partial or unknown completion needs continued original recovery. Quantum inverses are automatic; ordinary restoration follows version contracts; business handling follows rules. Part IV, Chapter 21, distinguishes them.

Retries need deadlines, limits and backoff. Exhaustion does not create a compensation policy; preserve evidence and enter defined technical handling.

## Interceptors Observe; Execution Protocols Confirm

Java services can correlate request identity, target and failures. Scenario entry events may include idempotent replay; if replay does not execute atomics, it produces no repeated atomic execution events.

Two entry events do not prove two debits; atomic after does not prove outer commit. Registration, journals and receipts establish actual duplication.

Current after/failure are observation stages, and failures do not replace original results/errors. There is no arbitrary retry, result mutation or independent commit callback. failure must not simply rerun payment. Execution protocols retain confirmation and reversal responsibility; interception supplies diagnostics.

## Durable Records Survive Restart

Memory-only registration can forget requests after restart. Required update recovery uses durable identities and results coordinated with actual settlement.

The framework supports memory and JDBC stores with different capabilities. Unknown or partially committed records cannot expire into brand-new requests. Split zero creation also uses durable technical tasks rather than new business compensation. Central strategies keep scenarios focused on results rather than rewritten retry protocols.


---

<a id="section-31"></a>

# Chapter 27 — Runtime Governance and Technical Evolution

Runtime governance protects capacity and makes failures observable without changing business meaning.

## Traces and Metrics Locate Problems

Slow ordering may reflect product queries, stock settlement waiting or ordinary-save conflicts. “Order failed” alone identifies none.

Trace scenarios, domain calls, phases and recovery. Measure duration, errors, cache hits, version conflicts and pending requests. Distinguish settled quantum work, failed ordinary work and unconfirmed inverses.

Contracts answer what was bought, paid and processed; traces answer paths, failures and recovery progress. Correlation avoids exposing connections or threads as page business state.

## Add a Slow-Call Observer in Java

Suppose calls over 200 ms need a separate record. Add a technical service without changing scenarios. This example uses current TechnicalService (maintainer reference: `../../appframe/src/main/java/com/servpp/service/technical/TechnicalService.java`) and TechnicalInvocation (maintainer reference: `../../appframe/src/main/java/com/servpp/service/technical/TechnicalInvocation.java`):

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

All-service matching applies only to its declaring domain. A shop proxy and product provider are separate calls; observing provider internals requires product configuration. Declaration and phase-list order determines execution. Duplicate service-stage-technical-service matches fail compilation.

before may block invocation. after faults become diagnostics while later observers continue. failure faults attach to the original error while others continue, without replacing it. Logging failure cannot rewrite an already normally returned business result.

Method return also differs from commit. Quantum return may precede outer settlement; one scenario after cannot represent several sequential commits. Current interfaces have no independent commit callback. Execution records determine settlement and recovery.

Technical services are not registered as SPP atomics, avoiding recursion under all-service matching. Business completes activities; technical services surround calls with facilities.

## Throttling and Isolation Protect Resources

A slow external catalog can occupy connections and threads until other business suffers. Limits, deadlines and isolated pools reduce propagation.

Throttling limits admission rate, isolation separates resources, and circuit breaking pauses access to persistently failing dependencies. These improve handling but cannot interpret unavailable dependencies as missing goods or guarantee whole-business success.

Timeout ending page waiting does not stop background updates. Confirmation and execution status must cooperate with response-time policy.

## Degradation Must Preserve Meaning

Unavailable recommendations can be omitted and failed images replaced. Display adaptation can handle these.

Unavailable price sources cannot silently cause old-price settlement, nor payment faults mark orders paid. Agreements define optional output, acceptable cached facts and mandatory suspension. Technical methods honor business-approved outcomes.

Async notification is similar. Queues may carry notices, but an order-success promise cannot silently precede confirmed stock and funds. If business accepts now and processes later, SPP explicitly defines phases and contract states.

## Conversion and Environment Adaptation

Adapters normalize external field names, formats and number representations into agreed facts. Dates, serialization and compression can be shared.

A protocol change still supplies goods-role facts. Localization can use constants and resources. Currency conversion and rounding alter business amounts and are not mere formatting.

PHY supplies environment endpoints, storage, caches and keys. Operators configure existing capabilities; naming an unimplemented option does not make it work.

## Verify Evolution

Each change needs objectives and coverage. Caches require freshness/invalidation; durable guards concurrency/restart; transaction deployments commits/inverses/unknown results; security trusted identity and output protection.

Technical tests honor capability contracts while business tests retain calculations, qualifications and agreements. Separate reviews meet at shared requirements. Petstore next connects roles, services, scenarios and integration into complete practice.


---

<a id="section-32"></a>

# Part VI — Complete Petstore Practice

The first five parts established models, cooperation, language, consistency and technical separation. We now apply them to one buyer's complete journey through Petstore models, scenarios, APP and PHY: zero facts, funding, inventory receipt, quotation, ordering, payment, shipping and subsequent handling or failure.

Illustrative amounts and quantities can be checked step by step; snippets link to real files. Existing implementations and evidence are distinguished from proposed caching, on-demand data and full security/governance extensions. Experiments and detailed arguments remain in the appendices.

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

A rough Spring Boot + MyBatis + Lombok estimate is:

|Java Scope|Maintained Code and Configuration|
|---|---:|
|Conventional monolith for 34 scenarios using local transactions|About 6,000–10,000 lines|
|Including this example's domain calls, conserved transactions, durable idempotency and recovery responsibilities|About 10,000–20,000 lines|

Java, SQL/Mapper and necessary configuration are counted together, as with S++ source plus configuration. Dependencies, tests, pages and generated accessors are excluded. Existing frameworks and components are assumed to handle repetition; developers need not rewrite generated output line by line.

The rough comparison is thus about 1,350 maintained S++ lines versus ten to twenty thousand conventional Java-project lines. Java ranges are responsibility-based estimates, not independently measured implementations. One hundred thousand is actual generated volume, a different quantity. [Appendix F7](#section-52) gives methods and assumptions.

## Connecting to the First Five Parts

|Practice|Principles Applied|
|---|---|
|Identify roles, contracts and responsibilities|Part I completeness and polymorphism; Part III models and services|
|Arrange queries, calculations, validations and saves|Part II dependencies and concurrency; Part III scenarios|
|Settle money/inventory and handle failure|Part I quantum services; Part IV transactions, conservation and recovery|
|Configure storage, requests, security, performance and deployment|Part III layers; Part IV guarantees; Part V technical capabilities|

Check objective completeness, ready inputs, consistent settlement and storage, and whether technical strategies honor them.


---

<a id="section-33"></a>

# Chapter 28 — Identifying Roles, Behavior and Services from Requirements

Follow one illustrative Petstore lifecycle: a VIP buyer funds 500 USD, buys two goods at 60 each, pays and receives shipment. These inputs are not fixed demo seeds.

## Describe Complete Activities First

“Buyer purchases goods” is too broad. Expand it:

|Activity|Participants|Completion Result|
|---|---|---|
|Funding|Buyer, settlement source, funding contract|Wallet increases; source decreases equally|
|Ordering|Buyer, cart, goods, stock, order|Terms saved, stock reserved, cart maintained|
|Payment|Buyer, merchant, order, payment contract|Funds transferred, order paid, receipt formed|
|Shipping|Buyer, order, inventory, shipment contract|Reserved becomes sold; shipping recorded|
|Return request|Buyer, order, request contract|Reason and processing state recorded|
|Return approval|Buyer, merchant, order, inventory, refund contract|Funds returned, stock replenished, result saved|

Payment deserves its own scenario because wallet debit is only one part. Payee, eligibility, amount, status and receipt determine completeness. Starting from Buyer methods can scatter cooperation; starting from payment exposes participant duties. This is the emphasis of Part I, Chapters 1–2.

## Separate Entities, Roles and Contracts

Person belongs to customer and Product to product. Buyer, Merchant and Goods express shop identities; inventory owns StockLine and supply. The shop does not acquire ownership of all customer/product facts.

Person plays Buyer; Product plays Goods; buyer and goods jointly play CartLine, owning relationship quantity. Goods forms OrderLine with agreed name, quantity, price and amount. ShopOrder is an ordering contract; Receipt an evidence entity.

Current name differs from agreed name. “Pet Food A” later becoming “Pet Food A — New Packaging” must not change the old order. APP uses `current(Goods.name)` and `snapshot(OrderLine.name, OrderLine.unitPrice)`, developed in Part VI, Chapter 32.

Membership and order numbers serve customers, not merely tables. `business` states that use; keys, versions and duplicate identifiers belong to technology. Part III, Chapters 13–14, now have concrete applications.

## Classify Scenario Responsibilities

|Responsibility|Petstore Example|Work|
|---|---|---|
|Query|findBuyer, findMerchant, findShopOrder|Complete existing facts|
|Validation|checkOrderOwner, checkPaymentEligibility|Check ownership and qualification|
|Calculation|preparePayment, preparePaymentAgreementReceipt|Prepare amount, state and receipt|
|Quantum update|payOrderFunds|Transfer wallet funds to merchant|
|Ordinary update|updateShopOrder, insertReceipt|Save prepared facts|

Systems supply queries and ordinary saves; developers write calculations, validations and scenarios. Updates do not retrieve amounts or calculate discounts internally. Visible preparation concentrates rules in readable flows while persistence can be implemented separately.

## Role-Based Reuse

Quotation consumes Buyer tier, Goods price and CartLine quantity. A new player can reuse it only when its role contract and mappings satisfy the same meaning (Chapter 8).

## Follow Both Business and Technical Source

Read [requirements](../../demos/petstore/docs/implementation-path.md), then the [payment scenario](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp) and its named calculations/checks. Ask what each uses, produces and waits for.

Then read [APP](../../demos/petstore/src/main/spp/petshop/petshop.app) and [PHY](../../demos/petstore/src/main/spp/petshop/petshop.phy) for storage, guards, transactions and resources. Functional directories organize source without changing domain identity or requiring a particular deployment machine.

Next establish participants and resource sources, then follow one set of amounts and quantities.


---

<a id="section-34"></a>

# Chapter 29 — Zero Opening, Funding and Inventory Receipt

Opening establishes identities and zero quantum facts; funding and receipt move resources from explicit sources.

## Opening Prepares Identity and Zero Facts

New wallets, available/reserved/sold stock and sources begin at zero. Creation generates no nonzero transaction journal, and retries must not reset funded balances.

Business establishes identities; technology prepares records and quantum addresses. Durable split-storage tasks confirm and recover zero creation without per-scenario database retries. Part IV, Chapter 18, and Part V, Chapter 26, explain lifecycle and persistence.

After opening but before funding, the buyer exists with zero balance: an interpretable state.

## Funding Shows a Conserved Pair

Funding 500 increases `buyer.wallet` by 500 and decreases `settlementAccount.balance` by 500. From zero, results are 500 and −500, still summing to zero.

The negative source is a counterpart within the demo boundary. Real integration must confirm funding source, payment and settlement eligibility; this does not permit unconditional gifts.

[Funding source](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-fundShopWallet.spp) states:

```spp
quantum update transferWalletFunds(Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

The minimum responsibility is this pair's complete change. Splitting into unrelated remote updates loses the meaning of one funding activity.

## Query Facts, Check Actual Bounds at Settlement

From the same source:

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

Check inputs, prepare relationships, query buyer and source. Inputs are ready and independent, permitting concurrency. The transaction handles prepared transfer without looking up the amount inside the update.

Queried balances do not replace actual bounds: other funding or payment can intervene. This example uses a zero wallet lower bound and writes `[null, null]` for the settlement source, which is debited and so needs an explicit bound. Role-owned limits, if required, must be queried and passed to the quantum call.

## Inventory Receipt Uses the Same Structure

Receiving ten decreases StockSupply.balance by ten and increases StockLine.available by ten. The properties differ from money but still need source, destination, quantity and settlement bounds.

The [receipt scenario](../../demos/petstore/src/main/spp/petshop/catalogue/petshop-scene-receiveShopStock.spp) confirms goods, prepares stock/source, queries both concurrently and calls `receiveInventory`, whose facade binds to [inventory quantum definitions](../../demos/petstore/src/main/spp/inventory/inventory.spp). No database address or protocol enters business calls.

Similar structure does not require a generic action. Funding and stock receipt have different units and qualifications; distinct names preserve meaning.

## Record a Checkable Baseline

|Fact|After Opening|After Funding and Receipt|
|---|---:|---:|
|Buyer wallet|0|500|
|Settlement source|0|−500|
|Available / reserved / sold|0 / 0 / 0|10 / 0 / 0|
|Supply source|0|−10|

Check negative-amount rejection, absent-identity nonsettlement and original-request replay without another credit. UI guards and transport idempotency do not replace positive-amount rules. Part VI, Chapter 32, gives configuration.


---

<a id="section-35"></a>

# Chapter 30 — Quotation, Ordering, Payment and Shipping

With wallet 500 and available stock ten, a VIP buys two units at 60. Follow the distinct completion conditions of each stage.

## Quotation Forms Candidate Terms

Subtotal 120, discount 12, discounted amount 108 qualifies for free shipping, so total is 108. See [calculations](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp).

Queried prices, quantities and tier produce a candidate, not persistent settlement. Lines retain names, quantities, unit prices and amounts; the order retains discount, shipping and total. Numerical price is descriptive quotation input, not automatically a quantum property.

Later price changes leave old agreed lines unchanged. Business requires historical terms; APP snapshots implement saving and querying them.

## Ordering Connects Terms and Reservation

The [order scenario](../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp) has four dependency phases:

1. Prepare selection and query buyer/catalog concurrently.
2. Locate and query cart, validate it and calculate quotation.
3. Prepare inventory identities, query and validate reservation, prepare order/cart changes.
4. Save lines, order, cart and receipt with inventory reservation in the transaction.

Initial queries are independent. Stock query needs goods relationships prepared from the order, so cannot arbitrarily join the first parallel group.

Two units move from available to reserved: 8/2/0. Supply stays −10 and this goods total zero. Preliminary availability does not prevent competing orders, so actual bounds remain mandatory.

The compiler schedules quantum and ordinary work by preparation dependencies. `preparePurchaseReceipt` is inside the current transaction; not every statement can execute as a simultaneous save. Calculation precedes dependent receipt insertion. Built-in saves do no hidden completion.

## Payment Makes Amount and Parties Explicit

Payment reads the formed order instead of cart or recalculating discounts. It verifies ownership and eligibility, prepares 108 and receipt, then transfers and saves.

From [payment](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp):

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

Wallet becomes 392 and merchant gains 108. Quantum services conserve funds; ordinary services save order and receipt. Their ready inputs permit parallel saving under supporting configuration.

Inner REQUIRED joins the outer logical boundary, not an independent settlement. APP/PHY determine joint physical commit or phases and recovery. SPP alone does not prove two databases share a transaction.

## Shipping Uses Another Inventory Pair

[Shipping](../../demos/petstore/src/main/spp/petshop/fulfillment/petshop-scene-shipShopOrder.spp) queries buyer/order, prepares and queries inventory, checks status and reserved quantity, then prepares agreement and receipt.

Two move reserved to sold: available 8, reserved 0, sold 2. Ordinary saves retain state, tracking and receipt. Payment conserves money; shipping conserves quantities, with different completion conditions.

## Check Each Stage

|Stage|Wallet|Merchant Delta|Available / Reserved / Sold|Ordinary Facts|
|---|---:|---:|---|---|
|Ordered|500|0|8 / 2 / 0|Lines, total 108, unpaid|
|Paid|392|+108|8 / 2 / 0|Paid state, receipt|
|Shipped|392|+108|8 / 0 / 2|Shipping state, tracking, receipt|

These expected illustrative results do not replace runtime evidence. Unknown payment cannot be shown as definitely failed or successful; APP confirms settlement and saves. Next distinguish recovery from subsequent business.


---

<a id="section-36"></a>

# Chapter 31 — Cancellation, Returns, Reservations and Failure Handling

Cancellation and return are new business activities; automatic recovery restores a failed activity (Chapter 21).

## Follow Established Facts

These are alternative branches, not consecutive steps on one order:

|Starting Point|Activity|Money|Inventory|
|---|---|---|---|
|Ordered, unpaid|Cancel unpaid order|None|Two reserved become available|
|Paid, unshipped|Cancel paid order|Refund 108|Two reserved become available|
|Delivered, return eligible|Request return|None|None; record request/reason|
|Request qualifies for approval|Approve return|Refund agreed amount|Corresponding sold units become available|

[Return request](../../demos/petstore/src/main/spp/petshop/returns/petshop-scene-requestShopReturn.spp) needs buyer, original order and request. [Approval](../../demos/petstore/src/main/spp/petshop/returns/petshop-scene-approveShopReturn.spp) adds funds and stock. Policies requiring physical receipt first need that fact and eligibility; demo rules are not universal.

Use confirmed amounts and quantities, not old wallet/stock snapshots that erase later business.

## Business Refund Versus Automatic Inverse

Canceling a successful payment is new refund business with eligibility, contract and receipt. Undoing a payment that failed during execution restores its original effects; quantum inverses need no separate business service.

Ordinary restoration protects later versions under Part IV, Chapter 21. The current implementation still requires corresponding compensation capability; simple save logic is not proof all deployments already provide automatic conditional inverse updates.

If quantum funds settle but cross-resource order save fails, APP recovers committed phases. Full confirmed recovery permits declaring reversal; partial failure remains pending. SPP does not take over remote result queries and database retries.

## Reservation Intentionally Retains Acceptance

The [reservation scenario](../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp) first saves acceptance and number, then reserves and confirms in a second transaction. Competition may cause the second to fail while acceptance survives.

With ten available and eleven requested, quantum bounds reject reservation. After confirmed rollback or inverse execution, the scenario records rejection while keeping the number for queries.

The second boundary is:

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

The fresh stock query supports reason selection: insufficient current stock versus another incomplete reservation. [Model and calculation](../../demos/petstore/src/main/spp/petshop/reservation/petshop-35-reservation.spp) define it. Business does not catch database exceptions; it handles accepted applications after recovery confirmation.

## Three Different Failure Paths

|Situation|Facts|Handling|
|---|---|---|
|Invalid quantity|No settlement|Validation rejects before stock transaction|
|Reservation fails; recovery confirmed|Acceptance retained, reservation undone|fail saves business rejection and reason|
|Reservation/recovery unknown|Resource changes unconfirmed|APP confirms and recovers; no definite rejection|

Definite meaningful technical failures can reach business handling. Timeout is not automatically insufficient stock and must not make fail reserve again. The guard prevents that error.

If the rejection save fails, do not pretend it persisted. Preserve evidence and continue confirmation. ResultInfo describes this execution; stored status and reason describe the application.

## Verify Completion with Faults

Check insufficient stock, ordinary-save failure after quantum changes, and unknown results. The first two require stock, application state and reason checks; unknown requires recovery records and no repeated reservation.

See [failure evidence](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/reservation-failure-handling.md). LOCAL tests alone do not prove every real cross-domain recovery. Check resources and evidence together next.


---

<a id="section-37"></a>

# Chapter 32 — Technical Configuration, Deployment and Integrated Verification

Verify the preceding Petstore scenarios against their actual APP/PHY configuration, deployment and persisted results.

## Put the Layers Together

|Layer|Payment Content|Files|
|---|---|---|
|SPP|Eligibility, amount, transfer, order and receipt|Scenario, models, calculations and validations|
|APP|Storage, request policy, bindings, transactions and environments|petshop.app|
|PHY|Database, quantum storage, routing, timeout and adapters|petshop.phy|

Business reviews parties, amount, eligibility and handling; developers review storage/calls; operators resources. AI helps each, but understanding payment does not require reviewing all generated Java and drivers. Runtime evidence still verifies guarantees.

Snippets come from [APP](../../demos/petstore/src/main/spp/petshop/petshop.app) and [PHY](../../demos/petstore/src/main/spp/petshop/petshop.phy).

## Retain Agreed Facts Through Mapping

```app
table SHOP_ORDER_LINES(OrderLine) {
    primarykey(OrderLine.lineNumber);
    auto OrderLine.lineNumber prefix "ORDER-LINE";
    foreignkey(OrderLine.goods) references Goods;
    snapshot(OrderLine.name, OrderLine.unitPrice);
}
```

Goods name uses `current(Goods.name)`. Save an order, change product name and selling price, then query goods and old order. Current facts change, historical name/price remain. This tests Part III mapping and Part IV ownership together.

## Protect Repeated Processing

Global and payment-entry declarations occur in requests and scope local:

```app
requests { idempotency retention 3 days; duplicateWindow 5 seconds; }
```

```app
duplicate key(Buyer.membershipNumber, ShopOrder.orderNumber)
    facts(ShopOrder.orderNumber) payShopOrder;
```

PHY uses `config requestIdempotencyAdapter = "jdbc";`. UI guards handle quick repeated actions; remote idempotency handles repeated transmission. SPP still checks eligibility.

Verify no second payment for repeated clicks, original results for same-identity/content remote replay, and conflict for changed content. LOCAL calls do not register remote transport requests and cannot substitute for its tests. See [protocol](../references/app-call-idempotency-and-duplicate-guard.md).

Check actual durable data sources and restart records. Three-day retention does not allow unknown requests to become new payments when time expires; unresolved recovery needs explicit treatment.

## Compare Concentrated and Split Deployment

develop deploys four domains in one process:

```app
transactions {
    mode: LOCAL;
    resource: shopRecordsResource;
    ordinaryUpdates: PARALLEL;
}
```

PHY binds ordinary and quantum resources locally. Ready independent ordinary saves run concurrently; unprepared steps retain scenario dependencies.

testing separates customer and product processes while inventory and shop share a process. Ordinary and quantum databases are separate; PHY supplies routes/timeouts, APP chooses unified quantum storage and recovery for ordinary resources.

Domains stay the same while paths/resources change. LOCAL rollback is not cross-resource rollback. Quantum-first settlement followed by save failure requires phase confirmation and recovery, not relaxation of consistency.

Web, restart/conservation and failure evidence is in Appendix F. Recorded paths are neither all-fault proof nor a performance benchmark.

## Apply Performance Methods to Queries

Goods browsing can cache names, descriptions and display facts. Property-use analysis can limit quotation to pricing/eligibility and listings to display, avoiding complete recursive loads.

Order lists need number, state and total; detail needs lines. Measure on-demand reads and responses separately, and never save partial objects as complete snapshots.

These proposals from Part V, Chapter 24, are not proven complete multilevel caches, compiler pruning or generic output projection in this example. Add keys, invalidation, permissions and unloaded-field save contracts, not just fewer scenario queries.

Display caches for wallets and availability do not replace actual payment/reservation bounds. “Two cached items” cannot guarantee buying two.

## Extend the Existing Logging Example

[Technical APP](../../demos/petstore/src/main/spp/petshop/technical-services.app) binds invocationTrace to shop services with intercept services, while [PHY](../../demos/petstore/src/main/spp/petshop/technical-services.phy) supplies generic Java logging. SPP has no added logging calls.

Business reviews payment, status and rejection reasons; technology reviews events. A fail-handled reservation normally returns AFTER even though reservation failed. Logs omit customer/order contents.

Part V, Chapter 27, shows custom Java metrics, alerts and controls through APP/PHY. Query caches and output masking need data adapters. See [technical example](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/technical-services.md).

## Apply Security and Governance to Entries

testing has an interdomain token, not a complete authentication, authorization and data-protection system. Production work includes:

|Capability|Location|Verification|
|---|---|---|
|Authentication/access control|Page and domain entries|Trusted caller; no impersonating another buyer|
|Encryption/masking|Transfer, addresses, logs and output|No unauthorized sensitive disclosure|
|Content fingerprints|Request registration|Changed content under same identity detected|
|Tracing/metrics|Query, settlement, save and recovery|Locate delays and establish phase results|
|Throttling/isolation/breakers|Browse/update entries and remote resources|Contain faults while confirming accepted updates|

These are design tasks, not a claim all exist. Content fingerprints and ownership checks do not authenticate callers, as Part V, Chapter 25, explains.

Recommendations/images may degrade; payment cannot falsely report success or rejection after timeout. Correlate original requests, journals, ordinary saves and recovery, without SPP network catches.

## Produce an Integrated Record

Check Chapters 29–30 numeric tables, then cancellation, return or reservation branches. Verify states, receipts, conservation, duplicates, versions, insufficient stock and unknown outcomes.

Keep performance comparison focused: serial versus parallel independent queries under identical business and resources, recording latency, overlap, throughput, errors and use. Add separate cache/projection comparisons if implemented. Appendix C holds detailed methodology.

Record source version, APP strategy, PHY resources and coverage. Business correctness, honored configuration and confirmable deployed results together complete the practice.


---

<a id="section-38"></a>

# Part VII — Advanced Cases and Architectural Methods

Bank deposits and reversals illustrate complex rules, followed by system migration, design review and the expression of complex requirements. We distinguish role-oriented modeling, commercial service architecture and current language implementation, using a hash table to show how simple concepts form complex algorithms. The cases yield reusable methods for participating identities, behavior, ownership and execution evidence. Chapters 36–38 report conversions of three public systems: AWS CardDemo, IBM GENAPP and, partially, S++ Exchange (rebuilt from the open-source OPEX exchange). Chapter 39 checks the project's claims against scenarios from those cases.


---

<a id="section-39"></a>

# Chapter 33 — Bank Deposits, Repayment Allocation and Reversal

The bank deposit case tests complex admission, authorization, repayment allocation, interest, accounting and reversal rules.

This chapter uses the repository's [bank deposit case study](../../demos/bank-deposit/README.md). Business logic is expressed in SPP, APP and PHY; tools generate the production Java code. Tests only prepare inputs, invoke generated services, assert outcomes and inject technical faults. Business rules and demonstration configuration have distinct sources; they do not represent every policy of the original bank system.

## Distinct Participating Facts

Accounts, debts, product policies, business dates, authorization evidence, funding sources, processing plans and original transactions all participate. Account balance, interest-bearing amount, interest owed, principal owed and overdraft exposure have different meanings. Their common representation as amounts does not justify combining them into one field.

Front-office cash acceptance and core calculations may also have different amount conditions. Requiring a positive amount at the front office does not justify deleting a zero-amount repayment path in the core. Service contracts must preserve these differences between calling layers.

The current case separates accounts, eligibility, calculations, fees, accruals, postings, deposits and reversals into capability directories. Each scenario has its own file and directly organizes queries, checks, calculations and updates. A single umbrella scenario does not hide every step. The [source navigation](../../demos/bank-deposit/docs/language-tour.md) identifies these capabilities.

## Repayment Allocation and Actual Fund Destinations

Normal debt and impaired debt can have different principal and interest repayment priorities. Business calculations first produce explicit components; the scenario then organizes account changes and postings. Eligibility and authorization checks remain visible in the scenario, while APP and PHY connect queries and storage.

Suppose a cash deposit of 100 US dollars repays 10 US dollars of interest and increases the customer's balance by 90 US dollars. The actual fund movements are:

```text
Cash settlement account       −100
Customer account               +90
Bank interest-income account   +10
Total fund movement              0

Interest owed separately falls by 10: this is a debt-settlement fact.
```

Treating a ten-dollar reduction in interest owed as the destination of funds is incomplete. Reducing debt explains how much less the customer owes; it does not explain where the money actually received by the bank is held. The case therefore explicitly introduces three internal accounts: interest income, collection-interest income and principal recovery. Calculations determine the components; quantum settlement updates actual recipients; the contract records the actual accounts and amounts; postings provide corresponding accounting evidence.

Debt and exposure continue to follow the case's quantum-property conventions, but must not be counted again in the fund-conservation group above. Fund conservation and changes in debt express different facts. APP specifies the current fund-conservation group; the runtime still records actual changes, bounds and inverse-transaction information for the other quantum properties.

Components need sufficient precision. Three-decimal interest can follow the agreed business mathematics; physical columns must not silently truncate it. Any required rounding must be explicit business policy. Demonstration parameters must also be distinguished from rules traced to original sources.

## Prepare Through Queries and Calculations, Then Settle Within the Transaction

The [cash-deposit scenario](../../demos/bank-deposit/src/main/spp/bankdeposit/deposit/bankdeposit-scene-depositCash.spp) first queries the customer account, eligibility, funding counterparties and accrual facts in parallel. It then checks ownership, eligibility and authorization, and calculates fees, repayment components, postings and accruals. Updates that must hold together belong within an explicit transaction boundary.

Opening an account establishes only a zero balance; depositing cash creates actual fund movements. The bank's internal recipient accounts must also be opened first. A first interest repayment cannot create nonzero funds from nothing.

Within the transaction, quantum settlement comes first. Subsequent calculations of accrual and processing information prepare facts for ordinary saves, which persist account metadata, the deposit contract and postings. These calculations have dependencies preserved by the serial flow; parallel ordinary updates remain subject to their prerequisites. The scenario declares the complete business boundary, while APP and PHY implement it using actual resources.

## Authorization Checks and Resuming After Authorization

Pending authorization is a business outcome, not a generic technical exception. The current case supports eligibility and authorization assessment. Persisting pending applications, choosing the authorization domain and resuming across processes still have boundaries to resolve.

A complete resumption flow should requery and recheck potentially changed eligibility after authorization arrives, then execute against current facts. Existing authorization checks do not constitute that complete workflow. The case's [known issues](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/known-issues-latest.md) records the distinction.

## Reversal Driven by the Original Transaction

The [cash-reversal scenario](../../demos/bank-deposit/src/main/spp/bankdeposit/reversal/bankdeposit-scene-reverseCash.spp) queries the original contract, actual postings and current account facts. It checks original ownership, recipient accounts, reversal eligibility and posting evidence, then derives reverse movements from the original settled components. Changed policies or loan status must not cause reallocation of the original amount.

If 100 US dollars is deposited and another five US dollars arrives later, reversing the first deposit must preserve the later five US dollars. Reversal must not restore the entire account to its old snapshot. Similarly, the original agreement records the fee and internal recipient accounts; current rates or account routing must not select them again.

The contract preserves a snapshot of settled postings. Before reversal, actual postings are compared against that evidence. Corrupted accounts, amounts or records must cause explicit rejection; balanced totals alone do not justify proceeding. Cross-day handling, Mode2, accruals and current eligibility also have their own checks and calculations.

A separate [read-only reversal preview](../../demos/bank-deposit/src/main/spp/bankdeposit/reversal/bankdeposit-scene-previewCashReversal.spp) runs the same preparatory queries, checks and candidate calculations without settlement or persistence. Displaying eight candidate posting lines does not mean accounting facts have changed. Formal reversal must check current facts again.

## Recovery from the Same Failure Under Different Deployments

In develop, related updates share a local transaction resource. If saving reversal postings fails, quantum and ordinary changes roll back together. The original transaction remains unreversed and can be retried after the outcome is confirmed.

In testing, quantum storage and ordinary records are separate. After quantum settlement, some ordinary Saga stages may already have committed. A later posting-save failure can trigger an inverse transaction for quantum funds, while already-committed ordinary facts may remain. The current case explicitly preserves `RECOVERY_REQUIRED` and `handled=false`. Restoring funds is not proof that the whole business activity has been undone.

This demonstrates the implementation boundary discussed in Part IV, Chapter 21. The architectural possibility of version-guarded automatic reversal for ordinary updates does not mean every repository and deployment already supports it. The case's `fail` block saves a failure-disposition record. It records that this transaction's fund movement was not completed only after the system confirms `ROLLED_BACK` or `REVERSED`; a reconciliation record cannot replace actual recovery.

The disposition record preserves the contract and system failure information as they stood at the time. Later queries must still show the original cause, phase and recovery status, without current balances or associations overwriting them. If saving that record also fails, the original transaction failure and actual recovery state must remain available.

## From Web Operations to Verification Evidence

The [Chinese-language deposit workbench](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/web-workbench.md) supports account opening, cash deposits, reversal previews, formal reversals and accounting queries. The page submits participants and displays results; it does not calculate fees or repayment allocation. Communication loss is shown as an unconfirmed outcome, without automatically resubmitting an update or presenting input balances and candidate postings as settled facts.

Verification includes real JDBC storage, rule vectors, failures in two environments, concurrent contention, request idempotency, independent-process restarts and browser flows. See the [latest verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) and Appendix F for configurations, batches and limits. Outstanding ordinary Saga recovery, complete authorization resumption and automatic resolution of unknown settlement outcomes remain separately documented in the [completion audit](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/completion-audit.md).

Complex business becomes manageable by expressing rules, participating facts, processing plans, settlement and recovery separately, then connecting them through scenarios. Existing evidence supports defined paths. Original COBOL execution and bank-confirmed results remain distinct evidence levels; test counts alone cannot establish business equivalence.


---

<a id="section-40"></a>

# Chapter 34 — Migrating an Existing Object-Oriented System

Migrate one complete, verifiable activity at a time, starting from its promised result.

## Choose a Verifiable Business Line

Select clear inputs, durable results and failure rules, such as funding or payment. Preserve normal, rejection, duplicate and competition cases. Existing databases/interfaces can remain technical infrastructure.

The migration unit needs completion criteria. Moving a formula without actual settlement is calculation migration, not replacement of a transaction.

## Identify Participating Identities from Classes

Read requirements and calls to separate User/Product duties by scenario. Identify buyer, payer, owner and fulfillment roles, players, borrowed and owned facts.

DTO fields are clues, not ready-made Roles. Reassess use, ownership and lifecycle; move technical keys and versions to application configuration.

## Make Hidden Cooperation Visible

Identify access, qualification, calculation and persistence and establish atomic contracts. Place whole-activity order and boundaries in scenarios for review.

Pure calculation can migrate first with equal-input comparison, then facts, identity and settlement. Use independent expected results or historical evidence; copying a formula twice is not a correctness proof.

## Control Deployment

Initially co-locate new services and existing adapters, limiting simultaneous changes to models, protocols and resources. Later split according to capacity and team ownership.

Data migration needs its own design for changed role, detail and snapshot structures. Decoding old records does not prove correct identity/ownership. Define authoritative writers during transition to avoid conflicting double writes.

## Legacy-Language Systems

COBOL, RPG and C systems have no class model to start from, so the method above is applied per program, with the original system as the answer key:

1. **Oracle.** Run the pinned original. Our conversion toolkit converts COBOL/CICS programs to executable Java for this purpose; where it cannot yet handle a program, the original is compiled with GnuCOBOL, with OCESQL and PostgreSQL for embedded SQL. A C program can be run natively. Shims that stand in for missing runtime services, such as a date service or a subset of IMS calls, are labelled as such in the evidence.
2. **Fragments.** AST tooling splits each program into paragraphs and sections and produces a rule card (SPEC) and an S++ skeleton. The interface (participants, roles, contracts) is designed first by the lead.
3. **Drafting.** A specialised model drafts S++ per fragment. Whole programs are not drafted in one piece.
4. **Gates.** The compiler, then a differential test (difftest) that runs the original and the generated S++ service on the same inputs and compares output records, file or table after-images, communication areas, exit status and abend class byte by byte.
5. **Review.** The lead corrects drafts and classifies every remaining difference: intentional, converter defect, approved, or environment limit. Source defects are preserved unless a decision says otherwise.
6. **Hand-over.** Accepted difftest cases are exported as `.spptest` suites, so the delivered S++ can be tested without the old system.

Migration adapters (record codecs, file and screen boundaries) are counted as scaffolding, separately from both the legacy source and the S++ business code. Chapters 36 and 37 apply this route to two public COBOL samples; at the time of writing no RPG or C case is published.

## Advance with Evidence

Retain versions, examples, durable outcomes and faults. Generation, local calculation, actual settlement and cross-process recovery represent different progress.

Completion returns to acceptance conditions: clear model, correct behavior, resources and operational recovery. Then new boundaries become maintainable system structure.


---

<a id="section-41"></a>

# Chapter 35 — Architecture Review and Capability Boundaries

Review the modeling method, architectural scope and demonstrated implementation guarantees separately.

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

Key and value are algorithmic participating roles here. They need not be declared as SPP business Roles, nor must every probe become a remote service. This example concerns role orientation as a foundational modeling method. Part III's business roles, atomic services and scenarios are its domain-specific constraints and applications in commercial service systems.

## Reusing Object Implementations for Complex Algorithms

If needed, a general-purpose language could be built around role orientation, providing further expressions for data structures, algorithm composition and execution. Current S++ focuses on commercial business services. Demonstrating the modeling method does not require reimplementing every general computing facility.

Object orientation has already produced extensive data structures and algorithms. Role modeling can reuse these achievements: the business layer states required capabilities and results, APP declares bindings or adapters, and PHY supplies Java implementations and runtime resources. A complex Java object can internally use hash tables, graphs or numerical algorithms while exposing a clear capability contract.

For example, a delivery quotation may calculate distance from prepared locations and a route network. The business layer explains how distance affects pricing; a technical adapter can reuse Java route-search code. Another search algorithm can replace it without changing quotation rules if input, distance meaning and accuracy remain satisfied. Membership discounts, delivery eligibility and who bears the fee remain in SPP.

This integration needs the appropriate calculation or data-adapter interface. The `before`, `after` and `failure` interceptors in Part V receive invocation metadata only. They cannot replace route calculations or rewrite business participants. This discussion identifies the architectural location of complex implementation bindings in APP; actual binding forms depend on the interfaces provided by the implementation.

Complex requirements can thus be divided between explicit business models and reusable technical implementations. Their complexity does not require algorithms, data structures and deployment details all to enter the business language. Review whether responsibilities are clear, composition complete and each layer fulfills its contract.

## Review Model Meaning

Each role explains player, behavior and own facts. Each contract identifies activity, parties and terms. Fields have owners and purposes; business credentials and technical identity have their places.

List-wrapper roles and generic-return contracts need reconsideration. Independently maintained duplicate properties need explicit ownership.

## Review Composition

Services need clear duties; scenarios understandable dependencies and completion. Before parallel, check inputs, read/write conflicts and failure joins; before transaction, scope/resources; after phased execution, recovery owners.

A check failure ends its enclosing block and rolls back only when that block is the transaction; REQUIRED is not separate commit; co-location does not change domains; remote failure does not prove no transaction occurred. Explain these concrete effects.

## Review Benefits and Costs

Roles and declarations reduce mixed logic but concentrate mapping, metadata and plans in tools/runtime. Teams must maintain them and understand output.

Simple business may not justify extra layers. Multiple-party cooperation, complex rules, conservation and environments benefit from explicit contracts. Decide according to real team/system needs.

## Review Evidence Levels

Parsing proves accepted expression, compilation checked artifacts, running tests exercised paths, and faults/restarts specific recovery conditions. Performance also needs workload/resources.

Separating levels avoids claiming all reliability from one build. Maintain limits with versions so promises match capability.

## Keep Architecture Explainable

Trace each activity through identity, behavior, contract, ownership and result. Locate unfinished phases on failure, responsibility on change and critical paths on optimization.

This book connects participants and behavior through roles/services into scenarios, then APP/PHY into running systems. That connection also guides continuous review and evolution.


---

<a id="section-42"></a>

# Chapter 36 — Case Study: AWS CardDemo (COBOL, CICS, VSAM, Db2)

AWS CardDemo is a public COBOL sample of credit-card processing (Apache-2.0). It applies the legacy-language route of Chapter 34 to batch jobs, CICS online flows and Db2 programs. The public material is in the repository's [CardDemo directory](../../demos/carddemo/README.md) and its [report](../../demos/carddemo/REPORT.md).

## Source System and Scale

The upstream is pinned at commit `59cc6c2f`. Its tracked files contain 44 COBOL sources (30,175 physical lines; 25 use `EXEC CICS`, 12 are core batch), 62 copybooks, 55 JCL members and 21 BMS maps. Data lives in VSAM key-sequenced files and, for an extension, in Db2 tables.

The published conversion covers 44 programs: the 12 core batch jobs and 22 online flows, three of which use Db2 (34 programs, 25,640 COBOL lines), and ten further programs added later, each with its own difftest suite and 0 differences (4,535 COBOL lines). Together the 44 programs have 30,175 COBOL lines and use 59 copybooks with 10,467 lines. The ten added programs are: the three IMS authorization programs, the IMS batch utilities (PAUDBUNL, DBUNLDGS, PAUDBLOD, CBPAUP0C), the date-validation utility CSUTLDTC, the wait utility COBSWAIT and the Db2 batch COBTUPDT. The IMS programs run against a DL/I call shim in the oracle, because no IMS runtime is available. All line counts below cover the 44 programs, counted by the same rule on both sides (physical lines of whole COBOL programs against the S++ files that hold their rules).

## Approach

Each program received a rule card and an S++ skeleton generated from its AST. The specialised model drafted S++ from them; the lead corrected the draft, and the per-program record states which parts were kept (in COACTUPC, for example, the draft mixed in Java and was rewritten). Money is integer cents with legacy field widths made explicit; outcomes are enums; balance effects are quantum transfers. A small adapter per program supplies what the original receives from files and the 3270 terminal: keyed access, fixed-width records and screen text. Adapters are migration scaffolding and are not counted as S++.

## Verification

The oracle is the original program compiled with GnuCOBOL 3.1.2 (IBM dialect, Berkeley DB indexed files, frozen clock), with OCESQL and PostgreSQL 14 for the Db2 programs. Our conversion toolkit was tried first for each online program; where it could not yet process one, the GnuCOBOL path was used and the converter defect was recorded. For every case the harness compares output records, file after-images, COMMAREA bytes, exit status and abend class.

|Evidence|Result|
|---|---|
|Differential cases, 44 programs|3,558 cases, 0 differences|
|Native `.spptest` suites exported from the archived runs|146 files, 4,404 tests, all pass|
|Case IDs with a complete native projection|3,467 of 3,558 (13 partial, 78 none)|

Source defects are reproduced, not fixed. In the daily transaction report (CBTRN03C) the last amount is added twice at end of file; in the interest job (CBACT04C) the last account group's totals are not rolled forward. Each such behaviour is listed per program and covered by cases. The fixtures are synthetic and finite: this is differential evidence, not a proof, and z/OS record framing and real CICS/IMS behaviour are outside it.

## What the S++ Looks Like

The daily posting job (CBTRN02C, 731 COBOL lines, 102 S++ lines) decides the outcome in a calculate and moves four balances in one quantum update:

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
        billPaymentPlan.amount = billPaymentAccount.balance % amountModulus;
    }
}
```

The excerpt omits three branches, the initial assignments, the transaction-number line and the modulus constants that reproduce the legacy field widths. The payment itself is a one-line quantum update, `billPaymentAccount.balance -> billPaymentLeg.clearing : billPaymentPlan.amount;`.

## Size and Structure

|Side|Files|Physical lines|
|---|---:|---:|
|COBOL programs (44)|44|30,175|
|Copybooks they use|59|10,467|
|S++ business code|41|3,976: 2,527 logic (scenarios, calculations), 1,128 definitions (entities, roles, contracts, enums), 321 blank|
|APP/PHY platform configuration, counted separately|11|268|

Structure changed more than size. COBOL paragraphs that move records field by field, check file status and format screens became adapter or APP concerns; what remains in S++ is the decision order, the amounts and the transfers. Three indexed listing programs share one 23-line S++ file, configured in APP for one or two output passes, and the two pending-authorization unload utilities share one 12-line file. The first 34 programs alone are 25,640 COBOL lines against 3,372 S++ lines (13.2 %); the ten added ones are 4,535 against 604 (13.3 %).


---

<a id="section-43"></a>

# Chapter 37 — Case Study: IBM GENAPP (COBOL, CICS, Db2 Insurance)

GENAPP is IBM's public CICS sample of a general insurance application: customers and Motor, House, Endowment and Commercial policies, stored in Db2 with VSAM copies. It is licensed under EPL-2.0, so the converted S++ files carry IBM's notice and the same licence. This case uses our conversion toolkit as the oracle, where CardDemo (Chapter 36) mostly used GnuCOBOL.

## Source System and Scale

The upstream [cics-genapp](https://github.com/cicsdev/cics-genapp) is pinned at commit `f6f3f4b2`. It has 31 COBOL programs with 8,982 physical lines, 500 `EXEC CICS` and 56 `EXEC SQL` statements, 13 copybooks (417 lines), 29 JCL members and one BMS map. The Db2 JCL defines 8 tables and 9 indexes. All 31 programs are covered: customer add, inquiry and update; policy add, inquiry, update and delete for Motor, House and Endowment; add, inquiry and delete for Commercial; five headless front-end transactions; statistics, setup and diagnostic-queue programs.

## Approach

The route of Chapter 34 was applied per program: rule card, S++ skeleton, model draft, lead correction, difftest gate. In this pilot S++ holds the business decisions. A Java adapter, generated APP services and an H2 database perform the COMMAREA encoding, Db2 access and VSAM record operations. The adapter and test harness (1,763 lines) are migration scaffolding, counted on neither side below.

## Verification

The oracle is the pinned COBOL converted to Java by our toolkit and run against its own H2 database. Converter defects found on the way, such as a ten-digit number overflowing a nine-digit binary receiving field, were patched and recorded, so the oracle follows COBOL semantics rather than the converter's. Each operation compares the complete 32,500-byte COMMAREA, the abend code, seven business tables and two VSAM mirror tables; front-end transactions also compare response fields and the control queue.

|Evidence|Result|
|---|---|
|Independent cases across 20 entry programs|714, 0 differences|
|Lifecycles (Motor, House, Endowment, Commercial), 8 steps each, using the keys generated in earlier steps|32 operations, 0 differences|
|Total|746 operations, 0 differences|

Compatibility behaviour is preserved and recorded. For example, when the House or Endowment add fails, the original writes its error text into the Motor field, so the House reply carries an empty message; and a Motor update with a stale revision keeps the Db2 row while the VSAM copy is still rewritten. CICS screens, production Db2 concurrency and external named counters are outside the pilot. Native `.spptest` suites have not yet been generated for this case.

## What the S++ Looks Like

The policy insert program LGAPDB01 has 595 COBOL lines, including the SQL for four policy types. Its S++ file has 27 lines; the decision is:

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

The scenario that exposes it is read-only: `readonly Scenario policyInsertResult(StoreFacts, StoreDecision) { decideLGAPDB01; }`. Storage outcomes enter as the enum `StoreResult`, so the rule reads as insurance logic rather than SQLCODE handling.

## Size and Structure

|Side|Physical lines|
|---|---:|
|COBOL, 31 programs (whole files, including branches and terminal control outside the pilot)|8,982|
|S++ business code, one file per program|850|
|Shared S++|73|
|APP declarations, front-end locale resources, counter and statistics configuration, counted separately|7, 58, 77|

Because storage is still performed by the migration adapter, this ratio compares decision logic with whole programs; it is less like-for-like than CardDemo, where much of the persistence is declared in APP.


---

<a id="section-44"></a>

# Chapter 38 — Case Study: S++ Exchange, Rebuilt from the Open-Source OPEX Exchange (Kotlin, Partial Conversion)

S++ Exchange is rebuilt in S++ from the open-source OPEX exchange, a spot exchange written in Kotlin (MIT, (c) 2021 OPEX). Unlike the two COBOL cases, its conversion is **partial**: release 26.12 "Altair" (December 9, 2026) translates 373 of the 401 business REST endpoints. This chapter reports the verified part, the order-book model the conversion produced, and measurements of the generated matching service. The public demo is in the repository's [exchange directory](../../demos/opex-exchange/README.md).

## Source System and Scope

The upstream [OPEX core](https://github.com/opexdev/core) is pinned at commit `c246a3cf`. Its business modules (API, wallet, accountant, market, profile, chain gateway, price management, matching engine and matching gateway) contain about 59.4k non-test Kotlin lines. Technical modules (authentication gateway, user management, OTP, device management, event log) are replaced by open-source components and are not translated.

Coverage is counted per REST endpoint. The original has 476 REST endpoints; 75 are technical and replaced by open-source components, leaving 401 business endpoints. In release 26.12 (December 9, 2026), 373 of them (93.0%) are verified directly: their business logic was replayed against the pinned original at that endpoint. Counting the REST endpoints, the Kafka handlers and the jobs together, 396 of 424 (93.4%) are verified directly. (The previous status, on December 7, 2026, was 291 of 401, 72.6%.) The mapping from endpoint to checkpoint set is a judgement, not a machine proof.

The verified part is the money path: order placement and cancellation, matching, fees, holds and settlement, deposit, the withdrawal lifecycle and limits, internal transfers, vouchers, currency and gateway configuration, the chain deposit gateway, market data, order and trade history, and profile review; it also covers OTC and swap, wallet reads and statistics, the address book and bank accounts. Not translated: 28 REST endpoints (15 configuration, content and user-level endpoints, 11 support endpoints, 1 support attachment endpoint, and the landing external-rate endpoint). Their handlers proxy to opex-config, opex-support and opex-storage, which are absent from the pinned open-source tree, and the route `/v1/rate/{base}/EXTERNAL` has no backend there either, so there is no behaviour to translate or replay. Because the S++ covers only part of the Kotlin scope, no line ratio is given here.

## Verification

The work was cut into slices. Each slice was replayed checkpoint by checkpoint against the pinned OPEX, with differences classified.

|Area (slices)|Comparison|Result|
|---|---|---|
|Trading (1–5)|32 scenarios, 129 commands; 17 stored OPEX traces|28 scenarios exact; 3 differ only in a rejected-order record; 1 reproduces a pinned defect (a zero-priced market buy settles one-sided). All 17 traces reproduced|
|Deposit, withdrawal, wallet configuration, transfers, vouchers (6–7)|126 checkpoints|All exact|
|Accountant (8)|31 checkpoints|27 exact, 4 classified|
|Public and user API (9)|121 checkpoints|All exact; four further live reads reproduce three source defects|
|Price management and wallet valuation (10)|8 comparisons|All exact|
|Profile review and risk boundary (11)|9 comparisons|All exact|
|Blockchain deposit gateway (12)|12 checkpoints|All exact|
|Recovery and full-stack acceptance (13)|Process-halt tests; compact Compose replay of 5 engine steps|Passed; the full Compose comparison against the pinned stack is open|

The table reports each slice at its acceptance. Release 26.12 re-ran every suite on one tree: 82 runs give 2,783 checkpoints, of which 2,728 are exact, 55 are classified departures and none differs unexplained (December 9, 2026; the December 7 run had 1,930 checkpoints in 45 suites). The classified departures are intentional and named, for example where the original crashes or loses information, or where a declared precision limit applies. The full-stack Docker Compose comparison was not part of this run and remains open. Slice acceptance is by feature and checkpoint, not by line coverage; the endpoint count above is the coverage measure.

## Two Books and Reconciliation

Matching was remodelled rather than transcribed. Every order first completes a two-leg conserved transaction with a virtual market account: a buyer hands money to the market and the market lends the goods; a seller hands goods to the market and the market owes the money. The market therefore keeps two books, bids and asks, as arrays (Chapter 16):

```spp
quantum update recordBuy(OrderRequest, TraderContract, Position, Settlement, MarketAccount) {
    // find or create the price level, then append the new QueueItem to it and to market.fresh
    pay.balance -> market.cash : request.quantity * request.price;   // money to the market
    item.qty -> item.claim : request.quantity;                       // market lends the goods
}
```

Matching is reconciliation of the two books. While the best bid is at or above the best ask, one round offsets them; each round is one uninterruptible transaction, and a new order is always a later transaction. The earlier order sets the price. Each fill inside the round is a set of transfers:

```spp
ask.qty -> bid.qty : q;
bid.claim -> bid.receive.balance : q - buyerFee;
bid.claim -> market.baseFee.balance : buyerFee;
ask.claim -> ask.receive.balance : askNotional - feeFromClaim;
ask.claim -> market.quoteFee.balance : feeFromClaim;
if (p < bl.price) { market.cash -> bid.improvement : q * (bl.price - p); }
```

For every offset pair the net change of `market.cash` is zero, and a cancellation moves the two entry legs back. Time-in-force rules are part of the same service: a fill-or-kill order that cannot be filled completely is reversed before any fill, and immediate-or-cancel remainders are reversed at the end of the round. The trading core with these services, its checks and its scenarios is one 429-line S++ file.

The model is implemented in S++ Community (formerly Basic) and hosted in QService (S++ Enterprise). Its parity is checked between the hosted group and Community's local execution of the same S++: 32 cases and 129 checkpoints in four configurations (ring or default collections, binary or Protobuf encoding), and per-command conservation over a 23,266-command workload. The latest revision's replay against the pinned OPEX, with its classified differences, is still being closed.

## Generated Matching Service and Measurements

The order-book services form an APP push group (Chapter 22). The APP also selects representations, with no change to the S++:

```app
decimal default (32,14) as long128;
decimal (18,10) as long;
bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
```

Inputs to every measurement below are the business S++ (read-only, not edited for speed), the APP configuration and the compiler, which generates the pushed-down QService services. There is no hand-written QService server code and no S++ Exchange-specific optimisation; the typed push engine is a general runtime used by every S++ program.

**Hardware:** AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux; cloud host, results vary by about ±20%. Fully generated code (S++ + APP + compiler), no hand-written server code.

**Workload:** one market, 1 million orders, in memory.

**Order matching (QService, S++ Enterprise).** An exchange order book generated from S++: each order is matched, and every fill and fee is settled as conserved transfers inside the same transaction.

|Order matching|Throughput|Basis|
|---|---|---|
|One market, one matcher thread, GC set as in the [GC deployment advice](https://servpp.com/data/gc-deployment-advice.md)|1.56 million orders/s|measured (median of 5 runs, spread 18%)|
|Same, JVM default G1|880,000 orders/s|measured|
|End to end: remote clients, intake, matching, receipt|about 1.2 million orders/s|measured; six remote clients on a second host, six intake threads in the matcher's L3 cache group|
|2 independent markets in parallel, one matcher thread each|3.2 million orders/s|measured (median of 3 runs); 32-vCPU host|
|4 independent markets in parallel|5.7 million orders/s|measured (median of 3 runs); 32-vCPU host|
|8 independent markets in parallel|11.8 million orders/s|measured (median of 3 runs); 32-vCPU host|

The multi-market rows were measured on AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated in four 8-core cache groups, JDK 25, each market in its own JVM with a 6 GB heap on two dedicated cores, GC as advised (one market on this host: 1.6 million orders/s). Throughput rises as more markets run in parallel.

**Balance transfers (S++ quantum transfers).** The basic conserved operation every S++ ledger is built on: one debit and one credit, applied together or not at all.

|Threads, each on its own accounts|Transfers per second|Basis|
|---|---|---|
|1 thread|about 68 million|measured (median of 3 runs, spread 5%)|
|2 threads|about 117 million|measured (median of 3 runs)|
|4 threads|about 235 million|measured (median of 3 runs)|
|8 threads|about 474 million|measured (median of 3 runs)|
|16 threads|about 908 million|measured (median of 3 runs)|
|32 threads|about 1.69 billion|measured (median of 3 runs, spread 14%)|

Hardware for the transfer table: AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated, one thread per core in four 8-core cache groups, JDK 25 (Temurin), one JVM. Throughput rises as more threads run in parallel; above 8 threads the run reaches into a second cache group and each added thread gains a little less. S++ Enterprise will add GPU-accelerated matching in the next release.

Known limits, a CPU ladder (estimated, not measured), correctness counts and data files are on the public page <https://servpp.com/performance/>.

## Demo

The public demo uses the official OPEX web client (MIT) as front end and S++ Exchange behind it, on one market between two demo assets. Since 2026-12-06 the public demo runs on the QService-hosted path (memory-mapped request log): it runs the trading core unchanged in an embedded QService host and adds a small S++ demo layer for credit custody: idempotent moves in and out by transfer id, a one-time grant and a net-out limit. After `kill -9` and restart, balances, open orders and order ids are identical. Fills shown in the page history are still kept in adapter memory and are lost on restart.


---

<a id="section-45"></a>

# Chapter 39 — Feature Scenarios: Claims Checked Against the Cases

The S++ project makes several claims about readability, conservation, performance and verifiable conversion. This chapter takes each claim to a concrete scenario in the cases of Chapters 36–38, shows the S++ pattern, and states what the evidence covers and what it does not.

## Scenario 1 — Several Legs, One Quantum Update

**Claim:** all conservation moves of a transaction are submitted as one atomic command; every leg conserves, with no two-phase commit and no cross-service locks.

The CardDemo posting job moves balance, cycle credit, cycle debit and category balance in one `quantum update` (Chapter 36). In S++ Exchange (rebuilt from the open-source OPEX exchange), a fill moves goods, buyer proceeds, buyer fee, seller proceeds, seller fee and possibly a price improvement in one reconcile round (Chapter 38). Neither contains rollback code. Bounds are checked once per command against the starting value plus the net delta of all legs; if any bound fails, no leg is applied (Chapter 20). Atomicity is a property of the command, not of code the developer writes.

**Covers:** the 76 posting cases of CBTRN02C and the S++ Exchange trading replays. **Does not cover:** distributed transfers across separate QService deployments, which are reported as not yet supported.

## Scenario 2 — A Bound Instead of a Procedural Check

**Claim:** balance-dependent limits are enforced at transfer time, so a read-then-transfer race cannot overdraw; a retry with the same request key returns the first result instead of moving value twice.

The exchange demo limits what a user may move out to what that user has moved in, net (rule CR007). The limit is a quantum position, not a computed check:

```spp
Entity CreditLedger short ledger {
    String(64) trader;
    quantum decimal(32,14) allowance;
    TransferReceipt[] receipts ordered by transferId unique;
}
```

A move in transfers from the gateway's `mirror` into `allowance`; a move out transfers back (`ledger.allowance -> gateway.mirror : move.amount;`). The scenario runs a check `checkNetOut` for a named rejection, and the call declares `bounds { ledger.allowance: [0, null]; ... }`. If two moves out pass the check on the same stale value, the bound rejects the one that would make the allowance negative, with `QUANTUM_BOUND_REJECTED`. A receipt keyed by transfer id makes a replay answer "duplicate" (CR002) and a reused id with different content a conflict (CR009).

**Covers:** the rule set exercised through the generated scenarios and the hosted endpoint, on the QService-hosted public demo. **Does not cover:** a load test of concurrent moves out.

## Scenario 3 — A Matching Engine as a Generated Pushdown Service

**Claim:** rules such as matching and fees can execute inside QService next to the data; the published numbers come from generated code; deployment does not change semantics.

The order book is four quantum services in an APP push group. The compiler generates the hosted services from the checked S++; APP chooses decimal representation and ring-backed arrays (Chapters 22, 24). The same S++ executed by S++ Community locally and by the hosted group agrees on 32 cases and 129 checkpoints in four configurations. Generated order matching on one thread measured 1.56 million orders/s (JVM default G1: 880,000) on AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU, JDK 25, a cloud host with about ±20% variation, with no hand-written server code (Chapter 38 gives the table and its hardware line).

## Scenario 4 — COBOL Paragraphs Collapse into One Calculate

**Claim:** business rules live in one place, concise enough for reviewers to read line by line; redundancy is a defect.

The CardDemo bill payment flow (572 COBOL lines) becomes 74 S++ lines; its decision chain is one calculate whose branch order is the original check order (Chapter 36). Field-by-field record moves, file-status handling and screen formatting leave the business code. Across the 44 published CardDemo programs, 30,175 COBOL lines and 10,467 copybook lines correspond to 2,527 lines of S++ logic and 1,128 lines of definitions; three listing programs share one 23-line file and two unload utilities one 12-line file. In GENAPP, 8,982 COBOL lines correspond to 850 lines of per-program S++, with storage still in a migration adapter.

**Does not cover:** effort or productivity. Physical lines measure what a reviewer must read, not how long the conversion took; APP/PHY configuration (268 lines in CardDemo) is counted separately.

## Scenario 5 — Reversal as Transfers Back

**Claim:** money is never created or lost; totals are checked at runtime and in every test.

An S++ Exchange cancellation moves the two entry legs back: the remaining goods claim returns to the order, the held money returns from the market to the buyer, and any accumulated price improvement is released. A fill-or-kill order that cannot be filled completely is reversed the same way inside the reconcile round, before any fill. Reversal is therefore ordinary transfers under the same conservation and bounds, not a separate restore path. Technical inverses of settled commands negate the original deltas and keep later changes (Chapter 21).

**Covers:** per-command conservation checks over the 23,266-command workload (both assets, holds and claims recomputed from snapshots), and the cancellation cases of the trading replay.

## Scenario 6 — Crash and Restart

**Claim:** QService keeps an asynchronous flow written by the coordinator (shipped to a standby coordinator) and recovers from it; quantum durability comes from replication, not per-transaction fsync.

S++ Exchange slices 4 and 13 stop the writer JVM abruptly after committed trades. On reopening, the live book, order holds, wallet balances and retry markers are compared with the committed flow; a two-market test restores a common checkpoint and continues with cancellations. Slice 5 deletes the derived trade rows and rebuilds them from the reopened flow, comparing every field. In the hosted exchange demo, `kill -9` and restart leave balances, open orders and order ids identical.

**Does not cover:** multi-space replica failure in these cases; the demo runs one space with an interim memory-mapped request log (Chapter 19).

## Scenario 7 — The Old System as the Answer Key

**Claim:** legacy code is converted verifiably, every difference is classified, and the delivery includes an S++ test suite that no longer needs the old system.

CardDemo: 3,558 differential cases, 0 differences, then 4,404 native `.spptest` tests exported from those runs, all passing. GENAPP: 746 operations, 0 differences. Source defects are kept and documented, such as the double-counted last amount in the CardDemo daily report. S++ Exchange shows the classification at work: of 2,783 checkpoints in the 26.12 release, 55 are classified departures and none differs unexplained; rejected-row differences and reproduced source defects are listed, not hidden.

**Does not cover:** proof of equivalence. Fixtures are synthetic and finite, and IMS and real CICS behaviour are outside them.

## Scenario 8 — AI Drafts, Gates Decide, the Lead Reviews

**Claim:** AI-generated code stays short enough for line-by-line review; compiler, difftest and `.spptest` gate it; people review business meaning.

Each CardDemo program record states which parts of the model's draft were kept and what the lead corrected. Some drafts were usable in structure (guard order, branch outcomes); some were rejected, for example drafts that mixed in Java or sample data. No draft reached acceptance without passing the compiler and the difftest gate.

**Does not cover:** a measured share of work done by the model; no such figure is published here.

## Summary

|Scenario|Claim substantiated|Case evidence|
|---|---|---|
|1 Several legs, one quantum update|One atomic command per transaction; all legs conserve|CardDemo CBTRN02C (76 cases); S++ Exchange trading replay|
|2 Bound instead of check|No read-then-transfer race; no double debit on retry|S++ Exchange demo layer CR007, CR002, CR009 (public demo)|
|3 Generated pushdown matching|Rule push-down into QService; fully generated numbers; same semantics on each deployment|S++ Exchange parity 32 cases / 129 checkpoints × 4 configurations; measurements in Chapter 38|
|4 Paragraphs into one calculate|Rules in one reviewable place|CardDemo 2,527 + 1,128 S++ lines for 44 programs; GENAPP 850 lines for 31 programs|
|5 Reversal as transfers back|Money is never created or lost|Per-command conservation over 23,266 commands|
|6 Crash and restart|Asynchronous coordinator flow and recovery|S++ Exchange slices 4, 5, 13; demo `kill -9` restart|
|7 Old system as answer key|Verifiable conversion with a delivered test suite|CardDemo 3,558 / 0 and 4,404 tests; GENAPP 746 / 0|
|8 AI drafts, gates decide|Reviewable AI output|CardDemo per-program draft records|

Claims not listed here, such as QService raw conservation throughput, are outside these cases and need their own benchmark reports.


---

<a id="section-46"></a>

# Appendices

Appendices A–D develop definitions, assumptions, derivations and counterexamples for deeper reading. E provides language/runtime references; F sources and evidence. All equations use plain text.


---

<a id="section-47"></a>

# Appendix A — The Service Model and Formal Derivations

This appendix formalizes the participant–behavior model, composition and the conditions under which equivalence holds.

## A1 Participants and Behavior Jointly Determine an Activity

A transfers 100 US dollars to B. Participant configuration p includes both and the agreement; behavior b defines debit, credit, bounds and results:

```text
B = p × b
p = {source: A, destination: B, agreement: 100 US dollars}
b = complete the agreed transfer
B = the business activity of A transferring 100 US dollars to B
```

p is not an amount vector, and b not a number for arithmetic multiplication. The product expresses constitution. Replacing B with C changes the activity; replacing transfer with balance query changes objectives and results.

“If either is missing the result is zero” means no defined activity forms without necessary participants or behavior. Missing payee is not a successful zero-amount transfer. Rejection differs from numerical zero.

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

Quantum minimum is conservation between two quantum properties; other minimums are role operations. Field reads, expressions and local assignments stay internal rather than becoming smaller business services.

Auxiliary inputs differ from operation targets. A line calculation can use prepared pricing rules but produces a line-role amount. A transfer contract supplies amount while conservation still concerns the balance pair. Collections, calculation reuse and request merging can cover many units without changing the minimum.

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

This defines the contract needed, not a claim arbitrary bare checks already have it. Appendix E and editorial records state expression limits.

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

Built-in updates prevent hidden business access/calls. Serial groups enforce preparation. Complete input and consistent save relations support the proof. Same-identity insert/delete conflicts, foreign-key ordering and physical concurrency are editorial KI-011.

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

Reordering stays within one boundary, without merging independent transactions or turning physical phases into atomic commit. LOCAL can commit common resources; phased backends retain protocols. Editorial KI-012 tracks implementation coverage.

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

These are methods and correctness conditions, not acceptance evidence that current compiler implements generic pruning/caching. Editorial KI-014 tracks scope.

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

Use these language conventions and commands with the authoritative module source and runtime instructions; run commands at repository root.

## Concept Reference

|Concept|Responsibility|
|---|---|
|Entity|Natural entity owned by this domain|
|Reference|External entity, role or contract with explicit source|
|Role|Participating identity and role facts|
|Contract|Parties, terms and scenario results|
|take ... as|Single, joint or further role playing|
|play ... by|APP binding of a role to a player, possibly in another domain|
|short|Short names of a participant type: `short x, xs` (scalar, array)|
|find... by|Read a participant by key from other participants or a constant|
|mapsame|Explicit compatible same-name mapping; not default|
|takeall|Import player properties and generate mappings|
|business|Explain true business use of a suspicious technical ID and remove habitual-ID warning|
|query|Complete participants and support identity confirmation|
|check|Judge conditions without mutation|
|calculate|Prepare candidates and compose pure calculations|
|update|Apply changes through application/resources|
|quantum update|Define deltas and settlement relationships|
|Scenario|Organize complete activities|
|Scenario alias|`readonly Scenario a = b;` gives an atomic service its own front-end entry name; the target is an atomic service, never another scenario|
|`x in {A, B}`|Constant-set membership; `.empty` and `a[cond].length` on filtered collections|
|transaction ... fail|Business handling after execution and technical recovery|
|ResultInfo|Built-in scenario result/recovery participant, not an atomic parameter|

Entries list participant types or collections, once per role; bodies use short names that default to the lower-camel type name. Argument-free calls require unique type binding. There are no business return values. Scalar input identity stays stable, while mutable collection contents can change.

A failing check ends its enclosing bare block and rolls back the transaction when that block is the transaction block; a nested `serial { }` exits only itself. `checkXXX,breakTransaction` rolls back from any depth. Participant execution defines conditions and provisional control flow; the text does not assume universal support across transaction modes.

## Example Backend Coverage

These are concrete baseline capabilities, not new conceptual definitions:

|Feature|Conditions|
|---|---|
|LOCAL|Same JVM and verified common database/schema/connections|
|REQUIRED|Reuse execution and commit context|
|REQUIRES_NEW|Supported homogeneous outer/local combinations; independent results handled separately|
|NESTED|Rejected by example backend|
|Bare check in parallel|Limited stop scope; use supported serial or guard forms|
|Enhanced for|Collection-order iteration, not automatic parallel calculation|
|calculate calls|Pure calculation composition; no cycles or technical effects|
|fail|Outer transactions in serial scenarios; fail(targetContract) for multiple contracts; nested/parallel fail rejected|
|Remote transaction/quantum protocol|Actual coordination and recovery evidence required; otherwise rejected|

Execution, storage and environment specifications define exact checks. Principles establish when combinations make sense; backends still need actual runtime support.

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

This appendix provides concepts, source, execution and performance references. Concepts form one system; remaining cross-document issues are separately tracked in editorial records, outside the narrative.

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
|Subsequent testing bank regression|86 tests; zero failures or errors, two skips|Separate quantum and ordinary H2 data sources in one JVM; two LOCAL-only commit-fault tests skipped|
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

SPP can place multiple declarations/calls on one line, while Java formatting, accessors and request/response types expand lines. This is version-specific scale, not a universal expressiveness, productivity or speed ratio. Exact handwritten Java comparison requires an independent implementation with equivalent business, capability and acceptance. The following is an estimate by responsibility.

### Estimate with Common Java Frameworks

Assume Spring Boot + MyBatis + Lombok, existing reusable components, no separate remote interface for every internal operation and no manually expanded accessors. Lombok provides model boilerplate, MyBatis SQL mapping and Spring declarative transactions. Their source is dependency, not project-maintained code. See [Lombok Data](https://projectlombok.org/features/Data), [MyBatis Mapper](https://mybatis.org/mybatis-3/sqlmap-xml.html) and [Spring transactions](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative.html). Documentation establishes capabilities; estimates are the book's engineering judgment, not vendor benchmarks.

|Maintained Content|Estimated Lines|Basis|
|---|---:|---|
|Models, DTOs and enums|1,000–2,000|Four domains, reused models and Lombok|
|Entries, conversion and mapping|1,000–2,000|34 scenario boundaries|
|Orchestration, calculation and eligibility|3,000–5,000|Approximately 90–150 per scenario including shared rules|
|Persistence, SQL, mappings and schema|2,000–4,000|Facts, snapshots, version conditions and associations|
|Conservation, idempotency and recovery integration|2,000–5,000|Bilateral deltas, bounds, original confirmation and phase recovery|
|Domain calls, environments and technical errors|1,000–2,000|Local/remote adaptation, resources and environment selection|
|Total|10,000–20,000|Java, SQL/Mapper and necessary configuration|

Responsibilities are allocated to avoid duplication: business rejection belongs to scenario/checks; timeout confirmation to recovery/technical handling. Proposed general cache pruning and full security/governance not yet implemented in the case are excluded, as is developing the shared framework itself.

A conventional monolith with local transactions, merged models, less domain adaptation and only local rollback may need 6,000–10,000 lines. That narrower scope omits domain deployment and its confirmation/recovery and is not an equivalent-capability baseline.

Mature accounting, idempotency and coordination middleware reduces handwritten code; building such general facilities can exceed these ranges. Formatting also matters. Ten to twenty thousand describes maintenance scale, not an exact productivity multiplier or development time.

## F8 Test Parity Across Runtimes

Tests passing, with 0 differences against the native run (S++ Community runtime). The Native column was measured on the full CardDemo suite (146 files, 4,404 tests), all of which is in the public demo in this repo, all passing (tools/run-spptest.sh, Basic 26.12). The Spring Boot and TypeScript columns were last measured on the earlier 3,823-test suite (126 files) and have not been re-run.

|Demo|Native|Spring Boot, H2|Spring Boot, PostgreSQL|TypeScript|
|---|---|---|---|---|
|AWS CardDemo|4,404|3,823|3,823|3,823|
|IBM GENAPP|842|842|842|842|
|Bank deposit|90|90|90|90|
|Petstore|42 (+1 skipped)|68|68|28|
|Credit card platform|269|269|269|269|

Petstore counts differ per runtime because each runtime's suite has its own test set; they are not meant to be equal. GENAPP's generated project uses no database tables, so the PostgreSQL run verifies datasource wiring, not DB-backed logic. "pending" means the run is not finished.

## F9 Open-Source Slice Demos

Eleven slices of widely used open-source projects were rewritten in S++ and replayed against the unmodified upstream code at a pinned commit: 153,113 cases and 1,959,885 compared fields, with no unexplained difference. Each demo directory holds the S++ source, the case generator, the oracle driver, the recorded evidence (comparison, mutation check, line counts), the upstream license and a NOTICE; the upstream source is fetched at the pinned commit and is not stored in the repository. Hyperswitch has 624 cases where the original computes money in floating point; those are classified departures against the exact decimal value. OFBiz has 165 classified departures. The per-slice figures, pinned commits and out-of-scope parts are in the downloadable `oss-slices.csv` on the Performance and test data page.

|Upstream project|Demo directory|License|Slice|Cases|
|---|---|---|---|---|
|Apache Fineract|[`demos/fineract`](https://github.com/lidonge/spp-examples/tree/main/demos/fineract)|Apache-2.0|Loan repayment schedule generation|2,880|
|Kill Bill|[`demos/killbill`](https://github.com/lidonge/spp-examples/tree/main/demos/killbill)|Apache-2.0|Recurring and fixed invoice items, proration|7,697|
|Formance Ledger and Numscript|[`demos/formance`](https://github.com/lidonge/spp-examples/tree/main/demos/formance)|MIT|Numscript posting semantics|7,620|
|eShop Ordering.Domain|[`demos/eshop`](https://github.com/lidonge/spp-examples/tree/main/demos/eshop)|MIT|Order, order item and buyer aggregates|69,669|
|Apache OFBiz manufacturing|[`demos/ofbiz-bom`](https://github.com/lidonge/spp-examples/tree/main/demos/ofbiz-bom)|Apache-2.0|Bill of materials explosion|9,400|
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
|Scenario (front-end entry, orchestration only)|`Scenario pay(Account, Req) { findAccount by Req; identify(account); transaction { updateAccount; } }`|
|Read-only scenario|`readonly Scenario showAccount(Account, Req) { findAccount by Req; identify(account); }`|
|Scenario alias|`Scenario applyPromotion = flatPercentItemTotal;` exposes one atomic service of the same domain as a scenario|

Parameters are **types only**. `f(Account, Req)` is legal; the body uses the short name, which defaults to the lower-camel type name (arrays add `s`). `f(Account a)` and `f(Account, Account)` are errors: model a second participant of the same type as a Role (`take Account as Dest;`). A scenario that updates needs a `Contract` participant. A scenario cannot loop, and service and type names that differ only in the case of the first letter clash.

Scenarios are serial by default; write `Scenario parallel name(...)` only for a parallel one. Control forms inside a scenario are `if ... else`, `serial { }`, `parallel { }`, `transaction { }`, `transaction REQUIRES_NEW { } fail { }` and the guarded call `present { updateAccount; };`. A failing plain check directly inside `transaction { }` rolls it back; `present, breakTransaction;` rolls back from any depth.

Keyed reads:

|Form|Meaning|
|---|---|
|`findAccount by Req;`|The key fields flow from the participant through `take`; APP declares the primary key|
|`findX by A, B.field = CONST;`|Keys from several participants and a constant|
|`findAccount by Account.code = "X";`|A literal key|
|`unique findAccount by Req else Rej.BAD;`|Exactly one row, otherwise the named rejection|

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
|`Date`, `DateTime`|Dates use operators (G3). Literals `Date("2026-12-10")` and `Date(2026, 12, 10)`; `isDate(y, m, d)` tests parts without rejecting|
|`quantum long x`, `quantum decimal(16,0) x`|Changed only by `->`|
|`T[]`|Arrays of participants, numbers, Strings and enums|
|Enum member|`Rej.BAD`; `Rej(text)` maps a raw code to a member (an unknown code gives the `other` member)|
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
|String|`s<i>` one character, `s<i:j>` from i inclusive to j exclusive, `s<:j>`, `s<i:>`, `s.length`, `a + b`, `s.isDigital`, `#s` (text as number), `s.isBlank`|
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

`s<i>` and `s<i:j>` are String operators (zero-based code points; out of range rejects `SPP_TEXT_RANGE`); arrays have no slice. Write a space in `s<i> == t`. `#s` rejects `SPP_TEXT_NOT_NUMBER` unless guarded by `s.isDigital`. A date needs a unit: `d + 5`, `5 days + d` and `d += 5 days` are errors, and string and date operators are compile errors in quantum amounts. The brackets of `xs[...]` hold a filter when the expression is boolean and a position when it is a number; a position outside the array rejects `SPP_ARRAY_RANGE`, so test `xs.length` first. `xs[i] = v` is not supported.

Absent values: `d == null` and `x != null` work, also inside a filter (`xs[note != null]`); dates accept only `==` and `!=`; an unset `boolean` is `false`; an unset number is `0`, so a field added later reads 0 in old data; a list left out of a request is an empty list, never null.

## G4 Data Idioms

|Need|Write|
|---|---|
|Project a participant|`take Account as View { mapsame; }` then `View v = account;`|
|Rename or compute while mapping|`take Req as Account { String code = acctCode; }`|
|Capture and restore a scalar|`take Account as Image { mapsame; }` and `take Image as Account { mapsame; }`, then `image = account;`|
|All source facts plus your own|`take Funds as Wallet { takeall; quantum long amount; }`|
|Append a line|`page.lines += {debit: 1.00};`|
|One element by key|`items[acct == "A"].one`, or `.first` and `.last`|
|Keys from other participants|`findAccount by Selection, Pub;`|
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
- One update is one command and every read sees the positions as they were when it started. The amount `dest.cash` in `dest.cash -> origin.hold : dest.cash;` is the value the position held when the update began, whatever the statement order. To act on the result of a transfer, read it after the update.
- Every debited position needs a call-site bound, `bounds { origin.cash: [0, null]; }`, where `[null, null]` means unlimited. Without it the compiler reports `SPP_QUANTUM_BOUND_REQUIRED`.
- Two positions of one entity are two Roles of it. The same endpoint on both sides is an error; different fields of one object are fine (`origin.cash -> origin.hold`).
- Across domains the provider domain owns the position. The consumer declares a field-less role and plays it in APP, so one update moves both domains' quanta and is checked as a whole.
- Rollback is the reverse of the executed transfers: there is no undo log of values and no two-phase protocol. A business reversal (冲正) is its own quantum update with the arrows flipped.

```spp
domain quantumdemo;
Entity Account { String code; quantum long cash; quantum long hold; }
Role Origin short origin;   Role Dest short dest;
take Account as Origin;     take Account as Dest;
Contract Transfer short transfer { long amount; }
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.cash -> origin.hold : dest.cash;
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


---

<a id="section-54"></a>

# Appendix H — Emit Targets, APP Keys and Implementation Bindings (Release 26.12 "Altair")

This appendix collects the technical choices that change how a domain runs without changing what it means. Business SPP never changes for them. They are made in three places: the build target on the command line, APP keys and bindings, and PHY facilities. The owner rule for the compiler is simple: **the compiler has no hidden switches**. It applies no optimisation that APP did not select, and with every key omitted the generated output is byte-identical to the output without the key.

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
- Spring and TypeScript run in one process with LOCAL transactions on one database. A quantum update becomes one local database transaction: rows are locked in a fixed order, the final balance of each position is checked against its bounds, and the writes and the transfer journal are committed together.
- A target translates the `.spptest` files, so the same cases run against each backend and compare HTTP status, reply, rejection and database state.
- Rules change in the S++ source, never in generated files.

Build the compiler on JDK 25. The Spring target emits Java 21 bytecode by default.

## H2 Where a Technical Choice Lives

|Choice|Layer|Form|
|---|---|---|
|How a collection or row store is implemented|APP|`bind Owner.field implementation "class" { key: "value"; };`|
|How a decimal is stored|APP|`decimal Type.field as long(P,S);`|
|Hosted (QService) optimisation|APP|`hosted.<name> = <value>;`|
|Concurrency control of a table|APP|`concurrency: snapshot;` inside the table|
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
- `bind Field : ring;` spells the default ring.
- The compiler generates, for each bound collection, an interface `<Owner><Field>Collection` that carries the binding. A hand-written class may implement it.
- The system library `spp.lib` holds `MonotonicFifoRing` (the order key only grows, every insert is an append, a lower key fails with `SPP_COLLECTION_NOT_MONOTONIC`), `SteppedOrderedMap` (a unique decimal key on a grid is addressed directly, any other key goes to a sorted fallback, so it is correct for any keys) and `LongColumnStore` (fixed-capacity 64-bit fields with reusable row positions).
- A ladder (`SteppedOrderedMap`) holding queues (`MonotonicFifoRing`) lets the hosted lane store the book as per-level rings of record words. The compiler chooses by capability, never by class name or business field name. All bound ladders share `step`, `low` and `slots`; the queue takes `capacity` and the layout hints `layoutCold`, `layoutColdArrays`, `layoutOrderIndex`, `layoutOrderIndexCapacity` and `layoutRingGrowth`.
- `bind Type rows implementation ...` binds the row store of a participant. Each column must be a scalar quantum decimal with explicit 64-bit storage. A full store fails with `PUSH_ROW_COLUMNS_FULL`.
- [Appendix I](#section-55) shows how to write your own collection or row-store class, test it against the default and bind it, with S++ Exchange as the worked example.

## H4 Decimal Storage

`decimal Type.field, Type.other as long(P,S);` stores each named field in one 64-bit word at scale `S` (`P` at most 18, or 19 for the full signed range). Moves between two such fields use one word update per side. Omitted, the field keeps its declared representation. The default for all decimals of a domain can be declared with `decimal default (32,14) as long128;`, with narrower overrides such as `decimal (18,10) as long;`. The 64-bit declaration is the base for columnar rows and static-book slots.

## H5 Hosted Keys

A hosted setting is one line in APP: `hosted.` followed by a dotted name, `=`, a value and `;`. An unknown key under the prefix is a generation error. The supported keys are:

|Key|Values (default first)|Effect|
|---|---|---|
|`hosted.reports`|`rows`, `tuples`|Report rows are written as fixed tuples in per-round buffers|
|`hosted.reports.async`|`false`, `true`|A report thread encodes replies from committed outputs|
|`hosted.lanes.capacity`|`0` (off), or a positive integer|Gives each caller thread a single-producer lane per market|
|`hosted.lanes.round`|`true`, `false`|The round processes typed lane records in place|
|`hosted.lanes.fused`|`false`, `true`|The round reads only the lane participants it needs|
|`hosted.calls.typed`|`true`, `false`|Typed lane entry per service|
|`hosted.entry.cells`|`Type.field, ...` (empty)|Folded per-caller cells for clearing fields|
|`hosted.matcher.idle`|`spinThenPark`, `spin`|Matcher thread idling; scheduling only|
|`hosted.rollback`|`journal`, `reverse`|Rollback by reverse transfer on the typed matching path|
|`hosted.reconcile.fresh`|`array`, `single`|One hidden slot instead of the unordered fresh array|

Each key has preconditions (for example, lanes need the typed static book) and a semantic guarantee: the same results, replies and committed state as without the key. Some keys measured no gain on the measured hardware and are kept off by default. Experimental keys (`hosted.atomic.typedTransfers`, `hosted.atomic.coalesceCredits`) are not part of the supported set. The former `hosted.book.*` and `hosted.rows.*` keys no longer exist; the geometry now comes from the bindings in H3 and an explicit old key is a compile error.

Hosted pushdown is a QService (S++ Enterprise) feature. S++ Community runs the same services through its general translation with the same semantics.

### Placing the matcher and its ingress lanes

Lanes (`hosted.lanes.capacity`) and the matcher are threads, and where the operating system runs them matters on machines whose last-level cache (L3) is split into groups of cores. AMD EPYC and Ryzen server parts are the common case. On the Zen 5 server parts we tested, one L3 group has 8 cores.

- **Keep the matcher thread and its ingress lanes in one L3 group.** An order that a lane wrote is read by the matcher straight from the shared cache. When a lane runs in another group, every order crosses between caches and the matcher's cost per order rises.
- **Do not add lanes beyond what the group holds.** One lane already accepts orders much faster than one matcher can finish them, so a handful of lanes is enough: about 6 on a Zen 5 group of 8 cores, which leaves room for the matcher, the report thread and the log hand-off thread. More lanes raise how fast orders are accepted but not how many are completed, and once a lane no longer fits in the matcher's group, completed throughput falls.
- **Pin the process to one group.** Restrict the QService process to the cores of one L3 group (for example with `taskset -c` or a systemd `CPUAffinity=` setting, or by sizing a container to that group). Check the group layout with `lscpu -e=CPU,CORE,CACHE` or `lstopo`.
- **Machines with one L3 for all cores** (a single shared last-level cache) have no other group to fall into, so this rule does not apply; measure before choosing the lane count.

This is deployment guidance, not an APP key: the S++ and APP source do not change, and results, replies and committed state are identical wherever the threads run.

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

`scenarioPath: straight;` at domain level (default `generic`, which is also the way to switch it off) generates a straight-line path for declared LOCAL transactions whose steps are lock reads of typed tables, plain calculates and versioned upserts. `scenarioPath: direct;` adds a direct body for a whole scenario made of checks, calculates, key reads, `if` and serial blocks, and a LOCAL transaction of inserts with at most one fixed-amount quantum update. Anything that does not qualify runs the generic body of the same transaction, with the same failure codes and the same rollback.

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
|QService (space coordinator, central quantum store, hosted pushdown)|Not included|Yes|
|Hosted `hosted.*` keys and lane entry|The services run through general translation, same semantics|Yes|

The compiler is never crippled in Community: limits apply only to the distributed and high-performance modules.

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

### How your class is loaded

The generated code asks `spp.lib.CollectionBinding.of("pkg.Class;k=v;...").create()` for the collection. It loads the class with the thread context class loader, checks that it implements `SppCollection`, calls the public no-argument constructor and then `configure(params)`. A missing class fails with `COLLECTION_IMPLEMENTATION_NOT_FOUND`; a class of the wrong type, or a constructor that throws, fails with `COLLECTION_IMPLEMENTATION_INVALID`.

### Two execution paths

|Path|Where the collection is stored|What your class does|
|---|---|---|
|Ordinary generated path (the S++ Community runtime)|In **your class**|Every insert, lookup, retirement, rollback and copy calls it|
|QService hosted push path (S++ Enterprise)|In the host's own arrays, or in the static order book (`spp.lib.RecordLadder` with one `spp.lib.RecordRing` per price level)|See the limitation below|

**Current limitation on the hosted path.** On the hosted path, custom collection bindings are not yet honoured; row-store bindings are. A class bound to a collection field is used by the ordinary path, but the hosted push unit does not use it as the storage. For a hosted domain the class only influences the layout through the capability markers `spp.lib.HotBookCapability.Ladder` and `spp.lib.HotBookCapability.Queue` (the system-library classes `SteppedOrderedMap` and `MonotonicFifoRing` carry them), and the storage is the system library's. If you need a different structure on the hosted path today, ask for a system-library class; do not rely on a custom class being called there. This section will be updated when the change that lets the hosted unit use a bound custom collection is released.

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
push group OrderBook services recordBuy, recordSell, reconcile, cancelOrder;
check pushdown strict;
bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind MarketAccount.asks implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" { capacity: "64"; layoutCold: "QueueItem.price"; layoutColdArrays: "true"; };
bind MarketAccount.fresh : ring;
group value OrderBook Market on MarketAccount.symbol;
schedule reconcile(config, market, report) after recordBuy, recordSell;
/* quantumStore localValues { ... } and primary { ... } declare local quantum attributes and primary keys; they are not performance keys */
hosted.reconcile.fresh = single;
hosted.atomic.typedTransfers = true;     // Experimental
hosted.atomic.coalesceCredits = true;    // Experimental
bind Position rows implementation "spp.lib.LongColumnStore" { columns: "balance"; capacity: "1048576"; };
bind MarketAccount rows implementation "spp.lib.LongColumnStore" { columns: "cash"; capacity: "4096"; };
hosted.reports = tuples;
hosted.lanes.fused = true;
hosted.rollback = reverse;
```

Everything from `push group` onward is the S++ Enterprise hosted path (QService). The items and what each one relies on:

|APP item|What it does|Precondition and guarantee|
|---|---|---|
|`decimal ... as long(19,10)`; `decimal (18,10) as long`|Stores the named decimals in one 64-bit word at scale 10; a quantum transfer is one word update per side|The business declaration is unchanged. A value out of precision fails with `DECIMAL_OVERFLOW`; nothing is rounded. The base for most items below|
|`push group OrderBook ...`; `check pushdown strict`|Pushes the four quantum services to the hosted path, one market after another on one matching thread; `strict` turns pushdown warnings into generation errors|`group value OrderBook Market on MarketAccount.symbol` groups by market|
|`bind ...bids/asks implementation "spp.lib.SteppedOrderedMap" {step, low, slots}`|A price ladder: a price on the grid `low + n*step` is addressed directly|Needs `ordered by price unique`. A price off the grid is correct on the ordinary path (sorted fallback) and is rejected on the hosted static book with `PUSH_STATIC_BOOK_OFF_TICK`, never rounded. All ladders share one `step/low/slots`|
|`bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" {capacity, layoutCold, layoutColdArrays}`|One FIFO ring per price level; an insert is an append|`ordered by acceptNo` must only grow; a smaller key fails with `SPP_COLLECTION_NOT_MONOTONIC`. `layoutCold` keeps a field on the stable row; `layoutColdArrays` keeps the column positions of the cold references in arrays parallel to the ring|
|`hosted.reconcile.fresh = single`|The unordered `fresh` array becomes one hidden slot|At most one append between clears; a second one fails with `PUSH_FRESH_NOT_SINGLE`|
|`bind Position rows` and `bind MarketAccount rows` with `spp.lib.LongColumnStore`|Balances live in preallocated `long[]` columns; the row keeps only a position|Each column is a scalar quantum field declared `as long(...)`. A full store fails closed with `PUSH_ROW_COLUMNS_FULL`; it never grows silently|
|`hosted.atomic.typedTransfers = true`|Typed code for 64-bit quantum transfers on the matching thread|**Experimental.** On a measurement of its own it was neutral; `layoutColdArrays` and `hosted.rollback = reverse` depend on it|
|`hosted.atomic.coalesceCredits = true`|Sums the deferred credits of one command per row and field and settles each sum with one compare-and-set|**Experimental.** Needs `typedTransfers`. Credits stay invisible until commit and each one is precision-checked|
|`hosted.reports = tuples`|Report rows are written as fixed-size tuples, with no array of report objects|Report element types are String and 64-bit decimals only (at most four words and two strings); otherwise generation refuses. Same reply bytes and snapshot as `rows`|
|`hosted.lanes.fused = true`|Each lane service converts only the participants it reads|Needs typed lane rounds. Same order of rounds, results, replies and snapshot|
|`hosted.rollback = reverse`|Rollback is a reverse transfer, newest first, in one pass|Records (slot, signed amount) instead of old values; needs `typedTransfers`|

The keys `hosted.atomic.typedTransfers` and `hosted.atomic.coalesceCredits` are Experimental: they are not in the supported key set of Appendix H, may change or be removed, and the configuration above depends on the first of them. Do not use them in production APP without that in mind.

## I9 Measured Result

The APP above was run on the unchanged S++ Exchange business source. The numbers for the final build are published on the S++ Performance page together with their hardware. Read the appendix for the method. Read the Performance page for the figures. This keeps the numbers in one place, so the two never disagree.

## I10 Limits of This Appendix

- Hosted custom collections: see the limitation in I3.
- `hosted.atomic.typedTransfers` and `hosted.atomic.coalesceCredits` are Experimental (I8).
- The conformance test is source only; there is no ready-made test jar (I4).
- Today a custom collection class cannot provide its own hosted storage. Row stores do not have this restriction.
