# Chapter 16 — Calculation Rules and Collection Participants

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Calculations derive candidate facts using formulas, conditions and loops. SPP expresses business arithmetic; PHY supplies physical representation.

## Make Rounding a Business Rule

Line amount uses unit price times quantity, rounded to two decimals as agreed. `roundHalfUp` states the rule. Without a business rounding requirement, storage capacity or default precision must not silently change values.

BigDecimal is one physical option. Some operations still require explicit rounding or another representation; exact decimal does not finitely represent all mathematical results.

A result can also declare its precision, scale and rounding mode, such as `BigDecimal(15,0,DOWN) qualifiedUnits;`, and the calculation then uses ordinary division: the repeating quotient of 0.29 by 0.03 is computed at high precision and the assignment rounds it toward zero to 9. A calculation local can declare the mode the same way, for example `BigDecimal(18,6,HALF_UP) rate`. If a calculation may lose fractional digits at a target that has a scale but no rounding mode, the compiler warns and uses `DOWN`. Choosing the mode in SPP keeps the business rule the same across PHY representations.

## Rules Execute in Defined Order

Petstore calculates lines and subtotal, then membership discount, shipping and total. These depend on facts at the current execution point.

if, switch, while and for provide deterministic flow, not a repeatedly firing rule agenda or arbitrary Java calls. Formulas remain within supported expressions and call contracts.

## Collections and Internal Lines

Participants can be one-dimensional collections such as Goods[]. Queries complete them, calculations traverse goods and cart lines and form new internal order lines. Scalar input instances cannot be replaced; collection inputs retain their container while contents change.

Syntax accepts `Goods[][]`, but current query, update and calculation implementations do not support multidimensional participant collections. Examples use one dimension; implementation will expand if practical demand emerges.

A schematic subtotal service, omitting domain and other definitions:

```spp
atomic calculate sumOrderLines(ShopOrder) {
    shopOrder.subtotal = 0;
    for (OrderLine line : ShopOrder.lines) {
        shopOrder.subtotal += line.amount;
    }
}
```

The loop is sequential. Parallel line processing requires explicit branch results, aggregation and execution support.

## Arrays as Built-in Collections

A participant field can itself be an array with declared order and identity, so structures such as an order book need no hidden containers. From the OPEX case (Chapter 38):

```spp
Entity MarketAccount short market {
    String(16) symbol;
    quantum BigDecimal(32,14) cash;
    BookQueue[] bids ordered by price unique;
    BookQueue[] asks ordered by price unique;
    QueueItem[] fresh;
}

Role BookQueue {
    BigDecimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
    retire when items.length == 0;
}
```

|Form|Meaning|
|---|---|
|`xs += x`, `xs -= x`|Append (an ordered array inserts by key; `unique` rejects a duplicate key); remove by element identity|
|`xs.first`, `xs.last`, `xs.length`|End elements (null when empty) and length|
|`xs[price <= limit]`|Filtered sub-array in the original order; elements are references|
|`for (X x : xs)`, `for (X x : -xs)`|Forward and reverse traversal|
|`retire when ...`|Elements that satisfy the condition at the end of the service are removed; their quantum fields must be zero|

The language offers no sum or average functions; aggregation is an explicit loop. A new element's quantum fields start at zero and change only through transfers in the same service, and an array being traversed cannot be appended to or removed from. Iteration order is deterministic, so replicas that execute the same command reach the same result. APP may bind an array to a physical structure (Chapter 24) without changing these semantics.

## Candidate and Settled Facts

A calculation may mark an in-memory candidate paid, but only protected updates make it an actual result. Technical failure cannot publish a candidate as settled.

Separation allows independent formula verification and shorter transactions. Version or settlement guarantees must still prevent competition after preparation from causing stale overwrite.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](15-atomic-services.md) · [Next Chapter](17-scenarios.md)
