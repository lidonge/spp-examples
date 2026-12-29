This exchange lets traders place orders in the CREDIT/JOY market. A buy order reserves JOY to pay for CREDIT. It can trade immediately against a sell order at a compatible price or wait in the order book. The S++ matching and settlement rules are adapted from the open-source OPEX exchange. The public demo runs on QService.

[Open the exchange](/demo/exchange/) · [Exchange demo source](https://github.com/lidonge/spp-examples/tree/main/demos/opex-exchange)

## Try it in the browser

1. Choose **Open the trading client** and sign in with your ServPP Platform account. Open the CREDIT/JOY market, find the lowest sell price in the order book and check your available JOY in the wallet.
2. Place a small limit buy below the lowest sell price. In **Live Orders**, look for your resting order and check the amount of JOY locked in the wallet. Cancel the order from **Live Orders** and check that the unused amount is available again.
3. If the order book has a sell offer, place a small limit buy above its price, with a quantity no larger than the offer. Check **Recent Trades** for the fill and look at the CREDIT and JOY balances. With the offer still available when your order arrives, it fills at the resting offer's price. The live book can change between reading the quote and submitting your order.

## Reserve funds when a buy is accepted

From `qsvc/r2-core/opexv11.spp`, inside `recordBuy`.

```spp
pay.balance -> market.cash : request.quantity * request.price;   // money to the market
item.qty -> item.claim : request.quantity;                       // market lends the goods
```

The first arrow moves the buyer's maximum spend into the market's cash position. The second records the buyer's claim to the requested quantity inside the order. S++ calls fields that move through paired debits and credits *quantum fields*. Each arrow names the source, destination and amount.

## Take the resting order's price

From `qsvc/r2-core/opexv11.spp`, inside `matchBooks`, the calculation that runs before the round's transfers.

```spp
boolean bidFirst = bid.acceptTs < ask.acceptTs
    || (bid.acceptTs == ask.acceptTs && bid.acceptNo < ask.acceptNo);
decimal p = bidFirst ? bl.price : al.price;
decimal q = min(bid.left, ask.left);
```

The earlier order sets the trade price. The acceptance sequence breaks a tie when both timestamps are equal. `left` is each order's open quantity, which the matcher decides on; the quantum `qty` moves only in the transfers. A fill is limited by whichever order has less remaining.

## Settle the buyer side of a fill

From `qsvc/r2-core/opexv11.spp`, inside `settleBooks`, the quantum update that moves the fills `matchBooks` recorded.

```spp
ask.qty -> bid.qty : q;
bid.claim -> bid.receive.balance : q - fill.buyerFee;
bid.claim -> market.baseFee.balance : fill.buyerFee;
```

The first line offsets the filled quantity on the two orders. The next two split the buyer's claim between the buyer's wallet and the fee account. The seller's transfers are part of the same update, so both sides of the fill settle together. Budget orders can further reduce the fill quantity.

## Release the unfilled hold on cancel

From `qsvc/r2-core/opexv11.spp`, inside `cancelOrder`.

```spp
item.claim -> item.qty : item.left;
market.cash -> item.pay.balance : item.left * level.price;
```

After the update finds the order and checks its owner, these lines reverse the claim and return the corresponding reserved JOY. A partially filled order releases the hold for the quantity still open. Cancelling a buy also returns any accumulated price improvement.

## Parity evidence

In the repository's `s05-cancel-resting` replay, a sell order partly fills and is then cancelled. The OPEX and S++ traces show the same fill, order statuses and balances, including the release of the remaining hold. [Browse the trading replay evidence](https://github.com/lidonge/spp-examples/tree/main/demos/opex-exchange#measured-equivalence-with-opex).

The S++ Exchange release comparison verifies **373 of 401 business REST endpoints** directly against the pinned OPEX original. The 28 remaining REST endpoints lack an upstream implementation in the pinned tree. The release evidence records **2,783 checkpoints** with **2,728 exact matches, 55 classified departures and 0 unclassified differences**. [Download the release coverage summary](/data/verification/opex-coverage-summary.json) and [checkpoint counts](/data/verification/opex-checkpoints.csv).
