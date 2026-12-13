# Chapter 3 — Roles and Business Identity

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

An **entity** is a concrete business subject that exists on its own: a person, a product, a company. A **role** is a capacity in which an entity takes part in an activity: buyer, seller, goods for sale. The two are related, but their facts need not have the same owner, and they need not live and die together.

A product, for example, has a catalog name and technical specifications. These belong to the product whatever happens to it. When the store sells it, the product takes on the role Goods, which adds a selling price and an "on sale" flag. Those facts exist only because the product is being sold. If the store stops selling it, the product still exists, but it is no longer Goods.

## Facts, Qualification and Identity

One person can play Buyer and Merchant. As a buyer the person has a membership tier and a wallet; as a merchant the person has a shop and a cash account. Membership tier is a fact of the *buying* participation, not of the person. Store identity is a fact of the *selling* participation.

The pet store declares Buyer like this (from the [membership model](../../../demos/petstore/src/main/spp/petshop/membership/petshop-00-model.spp)):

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

`name`, `email` and `address` come from the person. `membershipNumber`, `tier` and `wallet` exist only because the person is a buyer. (The keyword `quantum` marks a quantity that can only be moved, never overwritten; [Chapter 5](05-quantum-services.md) explains it. The `business(...)` text explains why a field that looks like an identifier has business meaning; [Chapter 13](../part-03-the-spp-language/13-business-models.md) covers it.)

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

![Figure 3.1 — One entity plays two roles; each role maps the person's facts and adds the facts of its own participation](../figures/part-01-roles-and-services/03-entity-plays-roles.svg)

*Figure 3.1 — One entity plays two roles; each role maps the person's facts and adds the facts of its own participation.*

The opposite also happens: different kinds of entity can play the same role. A private person and a company can both be buyers if each meets what the Buyer role requires. This is called role polymorphism; [Chapter 8](08-polymorphism-and-separation.md) treats it. This chapter is about how one participating identity is modeled.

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

Roles can also be joined from several sources, or have alternative players, with the keyword `take`. [Chapter 14](../part-03-the-spp-language/14-take.md) specifies those rules, and how roles are stored.

![Figure 3.2 — A composed role keeps its members as members; an order line keeps its own copy of the agreed price](../figures/part-01-roles-and-services/03-composed-roles.svg)

*Figure 3.2 — A composed role keeps its members as members; an order line keeps its own copy of the agreed price.*

## Two Participants of the Same Kind

A service names each participant once, by its role. In a transfer between two cash drawers, both drawers may be the same entity type, but they play different roles: one is the source and one is the destination. The model declares two roles, for example Origin and Dest, so every rule can say which drawer it means. [Chapter 15](../part-03-the-spp-language/15-atomic-services.md) shows how services refer to them.

In short, roles separate three questions: *what an entity is*, *how it takes part* in an activity, and *which facts belong to that participation*.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](02-service-model.md) · [Next Chapter](04-decomposition.md)
