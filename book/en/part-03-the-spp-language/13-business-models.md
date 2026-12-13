# Chapter 13 — Declaring Business Types: Entity, Reference, Role and Contract

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

SPP has four kinds of business type. Each answers a different question:

| Type | Question it answers | Pet store example |
|---|---|---|
| `Entity` | What exists on its own and is owned by this domain? | Person in the customer domain |
| `Reference` | What does this domain use that another domain owns? | Person, as seen from the shop |
| `Role` | In which capacity does something take part? | Buyer, Goods, OrderLine |
| `Contract` | What did an activity agree or record? | WalletFundingAgreement, ShopOrder |

Together they say what each fact means and which domain is responsible for its lifecycle (creating, changing and retiring it). This chapter also covers how to name fields in these types: when an identifier field is allowed, and which words may be used as names.

![Figure 13.1 — The four kinds of business type across a provider domain and a consumer domain](../figures/part-03-the-spp-language/13-business-types.svg)

*Figure 13.1 — The four kinds of business type across a provider domain and a consumer domain.*

## Natural Entities and External References

An **Entity** is something that exists on its own and that the current domain owns. The customer domain owns Person (from [customer.spp](../../../demos/petstore/src/main/spp/customer/customer.spp)):

```spp
Entity Person {
    business("Customer-domain subject registration number") String customerNumber;
    String name;
    String email;
    String address;
}
```

The shop domain also needs a person's name and address, but it does not own persons. It must not create or delete them. It declares a **Reference** instead (from the [shop's external entities](../../../demos/petstore/src/main/spp/petshop/shared/petshop-01-external-entities.spp)):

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

A **Role** is a participating identity. Buyer is a shopping identity; Goods is a selling identity. [Chapter 3](../part-01-roles-and-services/03-roles.md) introduced roles and [Chapter 14](14-take.md) shows how they are composed.

A **Contract** records what one activity agreed or produced. ShopOrder records the ordering terms; PaymentAgreement records the payment terms. Later activities refer to an existing contract instead of repeating the activity: payment, shipping and return scenarios all refer to the order, without running the ordering scenario again.

A short pet store contract (from the [payment model](../../../demos/petstore/src/main/spp/petshop/payment/petshop-00-model.spp)):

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

The pet store organizes its models by function: membership, goods, cart, orders and so on. See the [Petstore source guide](../../../demos/petstore/docs/language-tour.md).

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](12-layers.md) · [Next Chapter](14-take.md)
