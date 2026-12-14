# Chapter 18 — Business Facts, Participant Identity and Storage Ownership

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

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

![Figure 18.1 — One Buyer, three owners of its facts](../figures/part-04-consistency-and-execution/18-three-owners.svg)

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

![Figure 18.2 — Opening an account: one database versus split storage](../figures/part-04-consistency-and-execution/18-opening-at-zero.svg)

*Figure 18.2 — Opening an account: one database versus split storage.*

In both cases the scenario only calls the role insert. It does not split the opening into steps and does not write compensation. Opening counts as complete only when the zero positions exist. The current mechanism covers the built-in JDBC ordinary and quantum repositories; see [split zero-record recovery](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/quantum-opening-recovery.md).

The rule of this chapter in one line: every fact needs an owner, a way to locate it and one maintenance entry. See the [transaction and storage specification](../../references/transaction-storage-v1.md).

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](../part-03-the-spp-language/17-scenarios.md) · [Next Chapter](19-transactions.md)
