# Chapter 13 — Entity, Reference, Role and Contract

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Types answer different questions. Entity is a natural entity owned by the current domain; Reference points to an external-domain concept; Role is participating identity; Contract records an agreement formed by a scenario. Together they explain meaning and lifecycle ownership.

## Natural Entities and External References

The customer domain owns Person and the product domain Product. The shop uses their facts, but the original domains own their lifecycles. Reference makes origin explicit; APP and PHY determine integration.

References can target provider entities, roles or contracts. They identify fact sources without taking lifecycle maintenance away from providers.

## Roles and Scenario Contracts

Buyer expresses shopping identity and Goods sales identity. ShopOrder records ordering terms; PaymentAgreement payment terms. Later payment, shipping and return scenarios can reference an order without repeating ordering.

A short Petstore contract is:

```spp
Contract WalletFundingAgreement {
    Buyer buyer;
    SettlementAccount source;
    BigDecimal(19, 2) amount;
}
```

Participants and amount describe one funding activity. The contract records terms; services implement changes.

## Constituent Facts and Independent Participants

Order lines retain goods, quantity and agreed unit price. Total is a constituent fact of the agreement, not necessarily a separate amount role. Independent roles require real participation and lifecycle meaning.

Aggregating lines in a contract does not mean the contract plays each line. Composition and role playing are separate relationships.

## Internal Keys and Business IDs

S++ provides a business-invisible internal entity key for technical identity. Database uniqueness alone does not justify declaring a business `id`.

Habitual fields such as `id` or `customerId` can imply nonexistent business credentials. The compiler checks suspicious habitual IDs (`id`, `version`, `rowKey`, `rowId`, `requestId`, `recordId` and any name ending in `Id`) and warns with `SPP_TECHNICAL_FIELD_NAME`. It is a warning, not an error: the build continues, and a blank `business("")` is still an error.

Where an ID truly serves business, `business` explains its purpose and removes the warning. A receipt identifier used by customers to query results is one example:

```spp
Entity Receipt {
    business("Business receipt number used by customers to look up and verify the outcome") String receiptId;
}
```

Review asks who uses the number, in which activity and how it supports processing or verification. The `business` annotation explains that purpose rather than merely asserting uniqueness.

## Names and Keywords

Keywords are contextual. A word that starts a declaration or a statement (`transaction`, `check`, `query`, `update`, `default`, `domain`, `quantum`, `other` and the type names) is also a legal name for a field, a local variable, a member (`order.update`), an enum value or an argument, so a business term never has to be bent to avoid the language:

```spp
Contract Ticket { String check; String default; Mode mode; }
Enum Mode { transaction, update, other }
atomic calculate relabel(Ticket) { String delete = ticket.check; ticket.default = delete; }
```

Only the literals `null`, `true` and `false` stay reserved, plus a field named `class` (its Java accessor would override `getClass()`). A type, entity or service still cannot be named after a keyword. Generated code escapes the name for the target language and quotes it for SQL, so a column called `limit`, `order`, `group` or `user` is created and queried as a quoted identifier on H2 and PostgreSQL.

Models are organized by membership, goods, cart, orders and other functions. See the [Petstore source guide](../../../demos/petstore/docs/language-tour.md).

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](12-layers.md) · [Next Chapter](14-take.md)
