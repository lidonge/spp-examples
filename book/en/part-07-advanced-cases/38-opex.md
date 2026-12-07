# Chapter 38 — Case Study: OPEX Digital-Asset Exchange (Kotlin, Partial Conversion)

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

OPEX is an open-source spot exchange written in Kotlin (MIT, (c) 2021 OPEX). Unlike the two COBOL cases, its conversion is **partial and in progress**. This chapter reports the verified part, the order-book model the conversion produced, and measurements of the generated matching service. The public demo is in the repository's [exchange directory](../../../demos/opex-exchange/README.md).

## Source System and Scope

The upstream [OPEX core](https://github.com/opexdev/core) is pinned at commit `c246a3cf`. Its business modules (API, wallet, accountant, market, profile, chain gateway, price management, matching engine and matching gateway) contain about 59.4k non-test Kotlin lines. Technical modules (authentication gateway, user management, OTP, device management, event log) are replaced by open-source components and are not translated.

Coverage is counted per REST endpoint. The original has 476 REST endpoints; 75 are technical and replaced by open-source components, leaving 401 business endpoints. As of December 7, 2026, 291 of them (72.6%) are verified directly: their business logic was replayed against the pinned original at that endpoint. The mapping from endpoint to checkpoint set is a judgement, not a machine proof.

The verified part is the money path: order placement and cancellation, matching, fees, holds and settlement, deposit, the withdrawal lifecycle and limits, internal transfers, vouchers, currency and gateway configuration, the chain deposit gateway, market data, order and trade history, and profile review; it also covers OTC and swap, wallet reads and statistics, the address book and bank accounts. Not yet translated: support tickets, page content, user and web configuration, user-level configuration, several administrative searches and analytics, part of the API proxy reads, some Kafka consumers and the price-synchronisation jobs. Because the S++ covers only part of the Kotlin scope, no line ratio is given here; it will be computed on the same scope once translation is complete.

## Verification

The work was cut into slices. Each slice was replayed checkpoint by checkpoint against the pinned OPEX, with differences classified.

|Area (slices)|Comparison|Result|
|---|---|---|
|Trading (1–5)|32 scenarios, 129 commands; 17 stored OPEX traces|28 scenarios exact; 3 differ only in a rejected-order record; 1 reproduces a pinned defect (a zero-priced market buy settles one-sided). All 17 traces reproduced|
|Deposit, withdrawal, wallet configuration, transfers, vouchers (6–7)|126 checkpoints|All exact|
|Accountant (8)|31 checkpoints|27 exact, 4 classified|
|Public and user API (9)|121 checkpoints|All exact; four further live reads reproduce three source defects|
|Price management and wallet valuation (10)|8 comparisons|All exact|
|Profile review and risk boundary (11)|9 comparisons|All exact|
|Blockchain deposit gateway (12)|12 checkpoints|All exact|
|Recovery and full-stack acceptance (13)|Process-halt tests; compact Compose replay of 5 engine steps|Passed; the full Compose comparison against the pinned stack is open|

The table reports each slice at its acceptance. Re-run together on the integrated tree, the suites give 1,930 checkpoints in 45 suites: 1,885 exact, 45 classified departures and no unexplained difference (December 7, 2026). Slice acceptance is by feature and checkpoint, not by line coverage; the endpoint count above is the coverage measure.

## Two Books and Reconciliation

Matching was remodelled rather than transcribed. Every order first completes a two-leg conserved transaction with a virtual market account: a buyer hands money to the market and the market lends the goods; a seller hands goods to the market and the market owes the money. The market therefore keeps two books, bids and asks, as arrays (Chapter 16):

```spp
quantum update recordBuy(OrderRequest, TraderContract, Position, Settlement, MarketAccount) {
    // find or create the price level, then append the new QueueItem to it and to market.fresh
    pay.balance -> market.cash : request.quantity * request.price;   // money to the market
    item.qty -> item.claim : request.quantity;                       // market lends the goods
}
```

Matching is reconciliation of the two books. While the best bid is at or above the best ask, one round offsets them; each round is one uninterruptible transaction, and a new order is always a later transaction. The earlier order sets the price. Each fill inside the round is a set of transfers:

```spp
ask.qty -> bid.qty : q;
bid.claim -> bid.receive.balance : q - buyerFee;
bid.claim -> market.baseFee.balance : buyerFee;
ask.claim -> ask.receive.balance : askNotional - feeFromClaim;
ask.claim -> market.quoteFee.balance : feeFromClaim;
if (p < bl.price) { market.cash -> bid.improvement : q * (bl.price - p); }
```

For every offset pair the net change of `market.cash` is zero, and a cancellation moves the two entry legs back. Time-in-force rules are part of the same service: a fill-or-kill order that cannot be filled completely is reversed before any fill, and immediate-or-cancel remainders are reversed at the end of the round. The trading core with these services, its checks and its scenarios is one 429-line S++ file.

The model is implemented in S++ Community (formerly Basic) and hosted in QService (S++ Enterprise). Its parity is checked between the hosted group and Community's local execution of the same S++: 32 cases and 129 checkpoints in four configurations (ring or default collections, binary or Protobuf encoding), and per-command conservation over a 23,266-command workload. The latest revision's replay against the pinned OPEX, with its classified differences, is still being closed.

## Generated Matching Service and Measurements

The order-book services form an APP push group (Chapter 22). The APP also selects representations, with no change to the S++:

```app
decimal default (32,14) as long128;
decimal (18,10) as long;
bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
```

Inputs to every measurement below are the business S++ (read-only, not edited for speed), the APP configuration and the compiler, which generates the pushed-down QService services. There is no hand-written QService server code and no OPEX-specific optimisation; the typed push engine is a general runtime used by every S++ program.

**Hardware:** 2× AMD EPYC 7571 (Zen 1, 2018, 2.2 GHz max), 128 threads, 128 GB RAM, JDK 25 (Temurin), Linux 6.8. This is an older, low-clock server CPU.

**Workload:** one market, 23,266 commands from 150 seeds (19,427 limit orders, 3,839 cancellations), in memory.

|Path|Measured|
|---|---|
|Generated services in one space, single thread, no network or encoding (window: generated services, APP schedule, retirement, result reads, in-memory commit and undo)|2.247 µs per command on average, p50 1.71 µs, p99 7.28 µs; 445,107 commands/s (median of 6 runs, range 439,548–469,921); 1,094 bytes allocated per command|
|Hosted direct path, one caller (window adds binary request decoding, binding and synchronous reply encoding; omits HTTP, sequencing and voting)|198,794 orders entered/s, 144,149 fills/s (median of 6 runs)|
|Hosted direct path, 32 concurrent callers, same market|78,103 orders entered/s, 56,629 fills/s; two of six runs had millisecond p99|

Measured 2026-12-06 on the merged main branches, pinned to 8 hardware threads, median of six independent runs. The server was shared; its load average was 20–42 during the runs, so the numbers carry noise. A hand-written single-thread prototype of the same order book is still about 3.9 times faster than the generated path.

Concurrency on one market does not scale yet: entry, reconciliation and reply encoding run in one serial transaction, so additional callers wait. Separating entry from a continuous reconcile loop is open work. Matching without a queue, in which parallel spaces admit orders against escrowed shares and vote only near a limit, is a design direction that has not been implemented or benchmarked. Per-path tables, the coordinator layer, the hand-written floors, known limits, correctness counts and the raw data files are on the public page <https://servpp.com/performance/>.

## Demo

The public demo uses the official OPEX web client (MIT) as front end and the S++ exchange behind it, on one market between two demo assets. Since 2026-12-06 the public demo runs on the QService-hosted path (memory-mapped request log): it runs the trading core unchanged in an embedded QService host and adds a small S++ demo layer for credit custody: idempotent moves in and out by transfer id, a one-time grant and a net-out limit. After `kill -9` and restart, balances, open orders and order ids are identical. Fills shown in the page history are still kept in adapter memory and are lost on restart.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](37-genapp.md) · [Next Chapter](39-claims-and-evidence.md)
