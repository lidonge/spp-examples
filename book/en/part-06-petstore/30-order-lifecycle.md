# Chapter 30 — Quotation, Ordering, Payment and Shipping

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

The buyer now has 500 USD in the wallet, and ten units are available. As a VIP, the buyer orders two units at 60 USD each. This chapter follows four stages: quotation, ordering, payment and shipping. Each stage has its own condition for being complete.

## Quotation Produces Candidate Terms

The quotation for this order is:

- subtotal: 2 × 60 = 120;
- VIP discount of 10%: 12;
- after discount: 108, which reaches the free-shipping threshold of 100, so shipping is 0;
- total: 108.

The rule is in the [calculations file](../../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp). The discount and shipping part reads:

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

The [order scenario](../../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp) runs in four phases. Each phase needs the results of the one before:

1. Prepare the product selection. Load the buyer and the catalog at the same time.
2. Find the buyer's cart, check it and calculate the quotation.
3. Work out which stock lines the order needs, load them, and check that enough is available. Prepare the changes to the order and the cart.
4. Inside one transaction, save the order lines, the order, the cart and the receipt, and reserve the stock.

The two lookups in phase 1 do not depend on each other, so they run in parallel. The stock lookup in phase 3 cannot join them. It needs to know which goods are in the order, and that is only known after the quotation in phase 2.

![Figure 30.1 — Placing an order: four phases, each waiting for the one before](../figures/part-06-petstore/30-order-phases.svg)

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

The settlement part of the [payment scenario](../../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp):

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

The [shipping scenario](../../../demos/petstore/src/main/spp/petshop/fulfillment/petshop-scene-shipShopOrder.spp) loads the buyer and the order, works out the stock lines, checks that the order is paid and that two units are reserved, then prepares the shipment agreement and receipt.

The transfer moves two units from reserved to sold. The stock figures become 8 / 0 / 2. Ordinary saves store the shipping status, the tracking number and the receipt.

Payment and shipping both use conservation, but for different things. Payment conserves money between wallet and merchant. Shipping conserves units between reserved and sold. Each has its own completion condition.

## Check Each Stage

|Stage|Wallet|Merchant Change|Available / Reserved / Sold|Ordinary Facts|
|---|---:|---:|---|---|
|Ordered|500|0|8 / 2 / 0|Lines, total 108, unpaid|
|Paid|392|+108|8 / 2 / 0|Paid status, receipt|
|Shipped|392|+108|8 / 0 / 2|Shipping status, tracking, receipt|

![Figure 30.2 — Where money and units sit at each stage of the journey](../figures/part-06-petstore/30-value-flow.svg)

*Figure 30.2 — Where money and units sit at each stage of the journey.*

These are the expected results for the illustrative numbers. Running the demo and comparing is what proves them. One case needs care: if the payment request times out, the result is **unknown**. The page must not show it as failed or as successful. APP first confirms what really happened to the transfer and the saves. The next chapter separates this kind of technical recovery from new business activities such as refunds.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](29-opening-and-transfers.md) · [Next Chapter](31-returns-and-reservations.md)
