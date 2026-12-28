# Chapter 31 — Cancellation, Returns, Reservations and Failure Handling

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

This chapter covers what happens after, or instead of, a normal purchase. Two very different things can look alike here:

- **Cancellation and return are new business activities.** The buyer asks for something, the shop decides, and the result is recorded with its own contract and receipt.
- **Automatic recovery is technical.** It undoes an activity that failed while it was running, so that the failed attempt leaves no partial effect (Chapter 21).

Keeping these apart is the main lesson of the chapter.

## Start from the Facts Already Established

The rows below are alternatives. Each one starts from a different state of the same kind of order; they are not steps of one order.

|Starting Point|Activity|Money|Inventory|
|---|---|---|---|
|Ordered, unpaid|Cancel the unpaid order|None|Two reserved units become available|
|Paid, not shipped|Cancel the paid order|Refund 108|Two reserved units become available|
|Delivered, return allowed|Request a return|None|None; the request and reason are recorded|
|Request meets the approval rules|Approve the return|Refund the agreed amount|The returned sold units become available|

![Figure 31.1 — After an order: cancellations and returns are new activities](../figures/part-06-petstore/31-after-the-order.svg)

*Figure 31.1 — After an order: cancellations and returns are new activities.*

A [return request](../../../demos/petstore/src/main/spp/petshop/returns/petshop-scene-requestShopReturn.spp) needs the buyer, the original order and the request. The [approval](../../../demos/petstore/src/main/spp/petshop/returns/petshop-scene-approveShopReturn.spp) also moves funds and stock. Some shops refund only after the goods arrive back at the warehouse. Such a policy needs that fact (“goods received”) and its own eligibility check. The demo's rules are an example, not a universal policy.

Always use the confirmed amounts and quantities of the original order. Never restore an old snapshot of the wallet or the stock. Other business may have happened since, and a snapshot would erase it.

## Business Refund Versus Automatic Undo

Compare two situations with the same 108 USD payment.

**Situation 1: the payment succeeded, and the buyer cancels the next day.** This is a refund. It is new business. It needs its own eligibility rule (for example, “not yet shipped”), its own contract (`PaidCancellationAgreement`) and its own receipt. The refund amount is computed by a calculation, here the order total, and then moved back by a quantum update with the arrow reversed: `merchant.cash -> buyer.wallet`.

**Situation 2: the payment failed while it was running.** Say the wallet was debited, but saving the order then failed. Nothing was agreed, so nothing needs a business decision. The runtime reverses the transfers that had already run and the wallet returns to its previous value plus any later changes. The developer writes no reverse service for this; the system derives it from the recorded transfer.

![Figure 31.2 — The same 108 USD: a business refund versus an automatic reversal](../figures/part-06-petstore/31-refund-versus-reversal.svg)

*Figure 31.2 — The same 108 USD: a business refund versus an automatic reversal.*

For ordinary (non-quantum) saves, Part IV, Chapter 21, describes undo that protects later versions of a record. Be careful about what is implemented today. Simple save logic is not proof that every deployment can already undo ordinary saves automatically and safely. The compensation capability must exist in the configured backend.

Suppose the funds settle in the quantum store, but the order save in another database fails. APP then recovers the phases that had already committed. Only when recovery is fully confirmed may the result be reported as reversed. If recovery is only partial, the state remains “pending recovery”. SPP code never asks a remote system for results or retries database calls itself; that is the job of APP and the runtime.

## Reservation Deliberately Keeps the Request

The [reservation scenario](../../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp) has two transactions on purpose:

1. The first saves the reservation request and its number. From now on the buyer can look it up.
2. The second reserves the stock and confirms the reservation.

The second transaction can fail when other buyers take the stock first. The saved request survives that failure, so the buyer can still see “your reservation number R-17 was rejected: insufficient stock” instead of an error page.

Example: ten units are available and the buyer asks for eleven. The quantum bound on `available` rejects the transfer. The runtime rolls back the second transaction. Once the rollback is confirmed, the scenario records the rejection and keeps the reservation number for later queries.

The second transaction and its failure handler:

```spp
transaction {
    reserveRequestedInventory bounds {
        stockLines.available: [0, null];
        stockLines.reserved: [0, null];
    };
    confirmPetReservation; updatePetReservationAgreement;
} fail {
    if (ResultInfo.failure.recoveryStatus == "ROLLED_BACK" ||
        ResultInfo.failure.recoveryStatus == "REVERSED") {
        findStockLine; identify(stockLines);
        rejectPetReservation;
        transaction { updatePetReservationAgreement; }
    }
}
```

`fail { ... }` runs when the transaction fails. `ResultInfo` is a participant the runtime fills in for every scenario run. It describes this execution, including `failure.recoveryStatus`, which says what the runtime did about the failure. The handler acts only when the status is `ROLLED_BACK` (nothing was committed) or `REVERSED` (committed transfers were reversed). In both cases it is certain that no stock is held.

The handler then reads the stock again and picks a reason. The [model and calculation](../../../demos/petstore/src/main/spp/petshop/reservation/petshop-35-reservation.spp) define the choice:

```spp
atomic calculate rejectPetReservation(StockLine[], PetReservationAgreement) {
    petReservationAgreement.status = ReservationStatus.REJECTED;
    petReservationAgreement.rejectionReason = ReservationRejectionReason.RESERVATION_NOT_COMPLETED;
    for (StockLine item : stockLines) {
        if (item.goods.sku == petReservationAgreement.goods.sku
            && item.available < petReservationAgreement.quantity) {
            petReservationAgreement.rejectionReason = ReservationRejectionReason.INSUFFICIENT_STOCK;
        }
    }
}
```

If current stock is too low, the reason is “insufficient stock”. Otherwise the reservation failed for another reason, for example a competing reservation that is not finished yet, and the reason is the more general “reservation not completed”. The business code never catches a database exception. It handles an accepted request after the runtime has confirmed the recovery.

## Three Different Failure Paths

|Situation|Facts|Handling|
|---|---|---|
|Invalid quantity (for example, zero)|Nothing settled|A check rejects it before the stock transaction|
|Reservation fails; recovery confirmed|Request kept, reservation undone|`fail` saves the business rejection and the reason|
|Reservation or recovery outcome unknown|Resource changes not confirmed|APP confirms and recovers; no rejection is recorded yet|

The runtime writes `recoveryStatus` before calling `fail`. It can call the handler even when the status is `RECOVERY_REQUIRED`. The guard above then skips the stock check and the save. The request stays on file while APP checks the outcome. A timeout alone gives no reason to reject the reservation or try it again. The runtime sets `Handled` to true only after recovery is confirmed and the handler finishes.

If saving the rejection also fails, do not pretend it was saved. Keep the evidence and let confirmation continue. Two different things are being recorded: `ResultInfo` describes this one execution, while the stored status and reason describe the reservation request itself.

## Test Completion by Injecting Faults

Test three faults on purpose:

- **Insufficient stock.** Check the stock figures, the request status and the reason.
- **An ordinary save fails after the quantum transfer.** Check the same three things, and that the transfer was reversed.
- **Unknown outcome.** Check that recovery records exist and that the reservation was not attempted a second time.

See the [failure evidence](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/reservation-failure-handling.md). Tests in a single local database (LOCAL mode) do not prove every recovery path across real domains and processes. The next chapter checks the resources and the evidence together.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](30-order-lifecycle.md) · [Next Chapter](32-validation-and-performance.md)
