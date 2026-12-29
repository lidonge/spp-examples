# Chapter 32 — Technical Configuration, Deployment and Integrated Verification

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Chapters 29–31 described the business. This chapter checks it against the technical side: the APP and PHY configuration, the two deployments of the demo, and the stored results. It also marks clearly which technical capabilities exist in the demo today and which are only proposed.

## Put the Layers Together

|Layer|Payment Content|Files|
|---|---|---|
|SPP|Eligibility, amount, transfer, order and receipt|Scenario, models, calculations and checks|
|APP|Storage mapping, duplicate guards, bindings, transactions and environments|petshop.app|
|PHY|Database, quantum storage, routing, timeouts and adapters|petshop.phy|

Each group of people reviews its own layer. Business experts review the parties, the amount, the eligibility rules and the failure handling. Developers review storage and calls. Operators review resources. AI tools can help each group. Nobody needs to read all the generated Java and drivers to understand payment. Runtime tests are still needed to prove that the configured guarantees hold.

The snippets below come from the [APP](../../../demos/petstore/src/main/spp/petshop/petshop.app) and [PHY](../../../demos/petstore/src/main/spp/petshop/petshop.phy) files.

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

Calls inside one process (LOCAL calls) do not pass through remote request registration, so they cannot replace tests of the remote path. The [protocol reference](../../references/app-call-idempotency-and-duplicate-guard.md) gives the details. Also check that the records are in a durable data source and survive a restart. When the three-day retention ends, an old request whose outcome is still unknown must not suddenly be treated as a new payment. Unresolved recovery needs its own explicit handling.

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

![Figure 32.1 — The same Petstore SPP in two environments](../figures/part-06-petstore/32-develop-versus-testing.svg)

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

Logging is already implemented in the example, without a single logging call in SPP. The [technical APP file](../../../demos/petstore/src/main/spp/petshop/technical-services.app) attaches the trace hook to every shop scenario and three named atomic services:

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

The [technical PHY file](../../../demos/petstore/src/main/spp/petshop/technical-services.phy) supplies a generic Java logger for `invocationTrace`. For each matched call it records entry, normal return or a propagated technical failure.

Business reviewers look at payment, status and rejection reasons. Technical reviewers look at these events. Note one detail: a reservation whose `fail` handler recorded a rejection returns normally, so the log shows an `after` event even though the reservation failed as business. The logs record which service ran and how it ended, not the customer's or the order's contents.

To write a custom Java hook and bind it through APP and PHY, see [the slow-call observer in Chapter 27](../part-05-business-and-technology/27-operations-and-evolution.md#add-a-slow-call-observer-in-java).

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

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](31-returns-and-reservations.md) · [Next Chapter](../part-07-advanced-cases/33-banking.md)
