Microsoft's eShop reference application includes an ordering domain that defines which changes an order can accept and which events it emits. The S++ slice covers that business logic, including line merging, stock confirmation, payment and dispatch.

## Follow the order state in the case replay

1. Open the [ordering demo README](https://github.com/lidonge/spp-examples/tree/main/demos/eshop#readme) and find the **Results** section. The stored grid includes sequences of status commands and cases that add items to an existing line.
2. Run the README's comparison commands to unpack the saved cases and replay them against the generated service. For each step, compare the input status, resulting status, emitted event and any rejection.
3. Find `L9` in the unpacked input and expected output. It tries to ship a submitted order and is rejected. Compare it with `L927`, which goes through stock validation and payment before shipping. For the item merge cases, look for a second add using the same product number and compare the resulting quantity and discount.

## Merge lines after validation

[Add-item scenario](https://github.com/lidonge/spp-examples/blob/main/demos/eshop/spp/ordering.spp#L212-L215) and [line merge](https://github.com/lidonge/spp-examples/blob/main/demos/eshop/spp/ordering.spp#L115-L123)

```spp
atomic calculate addLine(OrderLine[], OrderLine) {
    OrderLine existing = orderLines[productNumber == orderLine.productNumber].first;
    if (existing == null) {
        orderLines += orderLine;
    } else {
        existing.discount = max(existing.discount, orderLine.discount);
        existing.units += orderLine.units;
    }
}
```

The scenario checks the request before making changes. A new product gets its own line. For a product already on the order, the calculation adds the requested units and keeps the higher discount.

## Settle payment after stock confirmation

[Payment transition](https://github.com/lidonge/spp-examples/blob/main/demos/eshop/spp/ordering.spp#L182-L190)

```spp
atomic calculate settlePayment(Order, OrderLine[], DomainEvent) {
    if (order.status == OrderStatus.STOCK_CONFIRMED) {
        order.status = OrderStatus.PAID;
        order.descriptionKind = DescriptionKind.PAID;
        domainEvent.kind = EventKind.PAID;
        domainEvent.orderNumber = order.orderNumber;
        domainEvent.itemCount = orderLines.length;
    }
}
```

The transition changes a stock-confirmed order to paid and emits a `PAID` event carrying the order number and the number of lines. On any other status this calculation leaves the order as it was.

## Require payment before dispatch

[Shipping guard](https://github.com/lidonge/spp-examples/blob/main/demos/eshop/spp/ordering.spp#L93-L95)

```spp
atomic check checkShippable(Order) {
    require(order.status == OrderStatus.PAID, RejectionCode.SHIP_NOT_PAID);
}
```

The [shipping scenario](https://github.com/lidonge/spp-examples/blob/main/demos/eshop/spp/ordering.spp#L225-L228) runs this check before calling `dispatchOrder`. Unpaid orders produce the named `SHIP_NOT_PAID` rejection. Paid orders move to the shipped state and emit a `SHIPPED` event.

## Parity evidence

The [detailed difftest](https://github.com/lidonge/spp-examples/blob/main/demos/eshop/evidence/difftest.txt) records **69,669 steps across 14,523 sequences** and **554,612 compared fields**, with zero unexplained differences against the original C# domain classes. In **210 classified steps**, the C# item merge changes the discount before throwing on invalid units. The S++ check rejects before changing the line, and the comparison expects the unchanged state in those steps.
