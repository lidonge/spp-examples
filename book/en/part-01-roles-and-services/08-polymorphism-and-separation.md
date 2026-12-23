# Chapter 8 — Reusing Services and Scenarios Through Role Polymorphism

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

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

`take Person as Buyer { mapsame; }` says that a person can play Buyer, and that fields with the same name (`name`, `address`) are copied across. `take Company as Buyer { ... }` says that a company can also play Buyer, and maps its differently named fields. The two `take` lines are alternatives: a given buyer is either a person or a company. ([Chapter 14](../part-03-the-spp-language/14-take.md) gives the full rules of `take`.)

`memberDiscount` reads only `buyer.tier`. It works unchanged whether the buyer behind it is a person or a company. The same holds for every check, calculation and scenario written against Buyer.

![Figure 8.1 — Person and Company both play Buyer; services and scenarios written against Buyer serve both](../figures/part-01-roles-and-services/08-role-polymorphism.svg)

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

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](07-business-service-characteristics.md) · [Next Chapter](../part-02-service-cooperation/09-service-coordination.md)
