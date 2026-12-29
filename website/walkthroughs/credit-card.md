The open credit card platform models an issuer's side of a card account. It decides whether to authorize a purchase, books the transaction when it posts, closes a statement cycle and allocates a received payment. It tracks monetary balances and the use of the credit line as separate sets of positions.

These excerpts use credit-card commit 321e4ce. Current main has changed the authorization sequence and the posting and payment signatures.

## Follow a card lifecycle

1. Open [the lifecycle test](https://github.com/lidonge/spp-credit-card/blob/321e4cebfbd6f5d787a21397de0f10647423f161/spp/tests/cardjourney.spptest#L89). At `cardauth.authorize`, inspect the accepted outcome and the assertions for held and available credit.
2. Follow the two `cardledger.postTransaction` requests. The first settles a matched authorization and clears its hold. The next books a purchase without a matched hold. Compare `held`, `used` and `cyclePurchase`.
3. Continue to `cardbilling.closeCycle`. The assertions show the statement balance, the minimum due and the move from cycle purchases to billed purchases. Then inspect `cardpayment.applyPayment` to see the payment clearing position and the restored available credit.
4. To run these assertions locally, use the [repository's test instructions](https://github.com/lidonge/spp-credit-card#status) for the S++ Community target you have installed.

## Approve and place a hold

[Authorization transaction](https://github.com/lidonge/spp-credit-card/blob/321e4cebfbd6f5d787a21397de0f10647423f161/spp/src/cardauth/model.spp#L253-L270)

```spp
    assessCredit;
    resolveHoldPolicy;
    decideAuthorization;
    if (pendingAuthorization.outcome == AuthOutcome.APPROVED && pendingAuthorization.amount > cardLine.available) {
        transaction {
            insertPendingAuthorization;
            placeHold bounds { cardLine.available: [null, null]; };
        }
    } else if (pendingAuthorization.outcome == AuthOutcome.APPROVED) {
        transaction {
            insertPendingAuthorization;
            placeHold bounds { cardLine.available: [0, null]; };
        }
    } else {
        transaction {
            insertPendingAuthorization;
        }
    }
```

An approval stores the authorization and reserves credit together. A regular approval is bounded by zero available credit. The separate over-limit path follows the eligibility checks above this block. A decline still records the decision and makes no hold.

## Settle the hold when the purchase posts

[Posting rule](https://github.com/lidonge/spp-credit-card/blob/321e4cebfbd6f5d787a21397de0f10647423f161/spp/src/cardledger/model.spp#L471-L479)

```spp
quantum update bookPosting(NetworkSettlement, CardBalance, CardLine, CardTransaction, PostingPlan) {
    networkSettlement.position -> cardBalance.cyclePurchase : cardTransaction.segment == BalanceSegment.PURCHASE ? cardTransaction.amount : 0;
    networkSettlement.position -> cardBalance.cycleCash : cardTransaction.segment == BalanceSegment.CASH ? cardTransaction.amount : 0;
    networkSettlement.position -> cardBalance.cycleTransfer : cardTransaction.segment == BalanceSegment.BALANCE_TRANSFER ? cardTransaction.amount : 0;
    networkSettlement.position -> cardBalance.cyclePromo : cardTransaction.segment == BalanceSegment.PROMOTIONAL ? cardTransaction.amount : 0;
    cardLine.held -> cardLine.used : postingPlan.fromHold;
    cardLine.held -> cardLine.available : postingPlan.releasedHold;
    cardLine.available -> cardLine.used : postingPlan.fromAvailable;
}
```

Posting moves the amount from the network position into the relevant balance segment. On the credit line it converts the matched part of the hold to used credit, releases any unused hold and draws any remainder from available credit.

## Apply the payment and restore available credit

[Payment transfer](https://github.com/lidonge/spp-credit-card/blob/321e4cebfbd6f5d787a21397de0f10647423f161/spp/src/cardpayment/model.spp#L458-L471)

```spp
quantum update receivePayment(Payment, PaymentClearing, CardBalance, CardLine) {
    cardBalance.fees -> paymentClearing.position : payment.toFees;
    cardBalance.interest -> paymentClearing.position : payment.toInterest;
    cardBalance.billedPurchase -> paymentClearing.position : payment.toBilledPurchase;
    cardBalance.cyclePurchase -> paymentClearing.position : payment.toCyclePurchase;
    cardBalance.billedCash -> paymentClearing.position : payment.toBilledCash;
    cardBalance.cycleCash -> paymentClearing.position : payment.toCycleCash;
    cardBalance.billedTransfer -> paymentClearing.position : payment.toBilledTransfer;
    cardBalance.cycleTransfer -> paymentClearing.position : payment.toCycleTransfer;
    cardBalance.billedPromo -> paymentClearing.position : payment.toBilledPromo;
    cardBalance.cyclePromo -> paymentClearing.position : payment.toCyclePromo;
    cardBalance.creditBalance -> paymentClearing.position : payment.toCredit;
    cardLine.used -> cardLine.available : payment.amount - payment.toCredit;
}
```

The allocation determines how much each bucket pays into clearing. The last transfer restores the portion applied against used credit. The amount that becomes a credit balance is excluded from that transfer.

## What the repository verifies

The [historical repository record](https://github.com/lidonge/spp-credit-card/blob/914615d02aac5c076472d505986f38399e97aa97/README.md#status) describes the earlier Community suite at 914615d. At 79f6e73, the Community credit card project contains 24 domain packages and 230 scenarios. Its repository reports 635 passing cases from 62 test files on each of native Java, Spring Boot with MyBatis and TypeScript with PostgreSQL. The Enterprise adapter package is separate. See the [platform overview](/credit-card/) for the supported issuer capabilities.
