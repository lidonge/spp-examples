# Chapter 34 — Migrating an Existing System: Object-Oriented and Legacy Code

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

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

![Figure 34.1 — One Java method, split into visible services](../figures/part-07-advanced-cases/34-java-to-services.svg)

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

![Figure 34.2 — The legacy-language route: the original program is the answer key](../figures/part-07-advanced-cases/34-legacy-route.svg)

*Figure 34.2 — The legacy-language route: the original program is the answer key.*

Migration adapters, such as record codecs and file and screen boundaries, are counted as scaffolding. They are counted separately from both the legacy source and the S++ business code. Chapters 36 and 37 apply this route to two public COBOL samples. At the time of writing, no RPG or C case is published.

## Advance with Evidence

Keep versions, examples, durable outcomes and fault tests for every step. Report progress at the right level. “It generates” is less than “it calculates correctly locally”, which is less than “it settles real balances”, which is less than “it recovers across processes”.

The migration of an activity is complete when its acceptance conditions hold: the model is clear, the behavior is correct, the resources are configured and recovery works in operation. Only then do the new boundaries become maintainable system structure.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](33-banking.md) · [Next Chapter](35-design-review.md)
