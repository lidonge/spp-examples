Petstore follows a buyer from registration and catalogue browsing through a cart, checkout, payment and fulfillment. The shop coordinates customer, inventory and settlement facts, so you can see how a sale changes both stock and money.

## Run the checkout and return example

Install the [S++ Community toolchain](https://github.com/lidonge/spp-basic) and run this acceptance test from the examples repository root. It exercises checkout through to a refund on the generated services.

```bash
mvn -pl :petstore-demo -am test -Dtest='PetstoreScenarioTest#returnRefundExample' -Dsurefire.failIfNoSpecifiedTests=false
```

## Follow the browser controls

The [local web launcher](https://github.com/lidonge/spp-examples/blob/main/demos/petstore/docs/running-demo.md) still references a server entry point removed from the current Community SDK. Use the acceptance test above with the current SDK. In a running workbench, follow these steps.

1. In **My demo account**, enter a fresh membership number and choose **Register customer**. The wallet opens at zero. Enter a funding amount and choose **Fund from settlement account**. If you need stock, use **Receive from supply source**.
2. Choose **Add to cart** on an in-stock product. In **Shopping cart**, choose **Get a quote** to review the discount, shipping and total. Choose **Place order** and find the unpaid order in **My orders**.
3. Use the order's **Pay**, **Ship** and **Confirm delivery** actions in that order. Compare the wallet amount and the order status and receipts. Then use **Request return** and **Approve return** to see the refund and the restored stock.

## Reserve stock with the order

[Placement transaction](/sources/petstore-demo/petshop/order/petshop-scene-placeShopOrder.spp/#L23)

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

        preparePurchaseReceipt;
        insertReceipt;
    }
```

The transaction saves the order and its lines, removes the old cart lines and reserves inventory. The lower bound on available stock prevents checkout from committing a reservation that would take it below zero. The purchase receipt commits with the order.

## Pay from the buyer's wallet

[Payment rule](/sources/petstore-demo/petshop/payment/petshop-10-services.spp/#L3)

```spp
quantum update payOrderFunds(Buyer, Merchant, PaymentAgreement) {
    buyer.wallet -> merchant.cash : paymentAgreement.paymentAmount;
}
```

The arrow moves the payment amount from the buyer's wallet to the merchant's cash position. The [payment scenario](/sources/petstore-demo/petshop/payment/petshop-scene-payShopOrder.spp/#L19) applies a zero lower bound to the wallet and commits the transfer with the order update and receipt.

## Refund an approved return

[Return refund rule](/sources/petstore-demo/petshop/returns/petshop-10-services.spp/#L4)

```spp
quantum update refundReturnFunds(Buyer, Merchant, ReturnRefundAgreement) {
    merchant.cash -> buyer.wallet : returnRefundAgreement.refundAmount;
}
```

The approved return moves the agreed refund from merchant cash back to the buyer's wallet. The [approval scenario](/sources/petstore-demo/petshop/returns/petshop-scene-approveShopReturn.spp/) coordinates that transfer with putting the returned items back into stock and updating the order.

## What the repository verifies

The [demo README](https://github.com/lidonge/spp-examples/tree/main/demos/petstore) records **41 Java acceptance tests** against the generated services. Petstore recorded zero wallet mismatches across 2,135 journeys in 56 runs. The comparison covered LOCAL and five multi-process configurations. It excluded QService and Petstore TCC. Recovery depends on the transaction engine and the failure point.
