# Chapter 38 — Case Study: S++ Exchange, Rebuilt from the Open-Source OPEX Exchange (Kotlin, Partial Conversion)

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

S++ Exchange is rebuilt in S++ from the open-source OPEX exchange, a spot exchange written in Kotlin (MIT, (c) 2021 OPEX). Unlike the two COBOL cases, its conversion is **partial**: release 26.12 "Altair" (December 9, 2026) translates 373 of the 401 business REST endpoints. This chapter reports the verified part, the order-book model the conversion produced, and measurements of the generated matching service. The public demo is in the repository's [exchange directory](../../../demos/opex-exchange/README.md).

## Source System and Scope

The upstream [OPEX core](https://github.com/opexdev/core) is pinned at commit `c246a3cf`. Its business modules (API, wallet, accountant, market, profile, chain gateway, price management, matching engine and matching gateway) contain about 59.4k non-test Kotlin lines. Technical modules (authentication gateway, user management, OTP, device management, event log) are replaced by open-source components and are not translated.

Coverage is counted per REST endpoint. The original has 476 REST endpoints; 75 are technical and replaced by open-source components, leaving 401 business endpoints. In release 26.12 (December 9, 2026), 373 of them (93.0%) are verified directly: their business logic was replayed against the pinned original at that endpoint. Counting the REST endpoints, the Kafka handlers and the jobs together, 396 of 424 (93.4%) are verified directly. (The previous status, on December 7, 2026, was 291 of 401, 72.6%.) The mapping from endpoint to checkpoint set is a judgement, not a machine proof.

The verified part is the money path: order placement and cancellation, matching, fees, holds and settlement, deposit, the withdrawal lifecycle and limits, internal transfers, vouchers, currency and gateway configuration, the chain deposit gateway, market data, order and trade history, and profile review; it also covers OTC and swap, wallet reads and statistics, the address book and bank accounts. Not translated: 28 REST endpoints (15 configuration, content and user-level endpoints, 11 support endpoints, 1 support attachment endpoint, and the landing external-rate endpoint). Their handlers proxy to opex-config, opex-support and opex-storage, which are absent from the pinned open-source tree, and the route `/v1/rate/{base}/EXTERNAL` has no backend there either, so there is no behaviour to translate or replay. Because the S++ covers only part of the Kotlin scope, no line ratio is given here.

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

The table reports each slice at its acceptance. Release 26.12 re-ran every suite on one tree: 82 runs give 2,783 checkpoints, of which 2,728 are exact, 55 are classified departures and none differs unexplained (December 9, 2026; the December 7 run had 1,930 checkpoints in 45 suites). The classified departures are intentional and named, for example where the original crashes or loses information, or where a declared precision limit applies. The full-stack Docker Compose comparison was not part of this run and remains open. Slice acceptance is by feature and checkpoint, not by line coverage; the endpoint count above is the coverage measure.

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

Inputs to every measurement below are the business S++ (read-only, not edited for speed), the APP configuration and the compiler, which generates the pushed-down QService services. There is no hand-written QService server code and no S++ Exchange-specific optimisation; the typed push engine is a general runtime used by every S++ program.

**Hardware:** AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux; cloud host, results vary by about ±20%. Fully generated code (S++ + APP + compiler), no hand-written server code.

**Workload:** one market, 1 million orders, in memory.

**Order matching (QService, S++ Enterprise).** An exchange order book generated from S++: each order is matched, and every fill and fee is settled as conserved transfers inside the same transaction.

|Order matching|Throughput|Basis|
|---|---|---|
|One market, one matcher thread, GC set as in the [GC deployment advice](https://servpp.com/data/gc-deployment-advice.md)|1.56 million orders/s|measured (median of 5 runs, spread 18%)|
|Same, JVM default G1|880,000 orders/s|measured|
|End to end: remote clients, intake, matching, receipt|about 1.2 million orders/s|measured; six remote clients on a second host, six intake threads in the matcher's L3 cache group|
|2 independent markets in parallel, one matcher thread each|3.2 million orders/s|measured (median of 3 runs); 32-vCPU host|
|4 independent markets in parallel|5.7 million orders/s|measured (median of 3 runs); 32-vCPU host|
|8 independent markets in parallel|11.8 million orders/s|measured (median of 3 runs); 32-vCPU host|

The multi-market rows were measured on AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated in four 8-core cache groups, JDK 25, each market in its own JVM with a 6 GB heap on two dedicated cores, GC as advised (one market on this host: 1.6 million orders/s). Throughput rises as more markets run in parallel.

**Balance transfers (S++ quantum transfers).** The basic conserved operation every S++ ledger is built on: one debit and one credit, applied together or not at all.

|Threads, each on its own accounts|Transfers per second|Basis|
|---|---|---|
|1 thread|about 68 million|measured (median of 3 runs, spread 5%)|
|2 threads|about 117 million|measured (median of 3 runs)|
|4 threads|about 235 million|measured (median of 3 runs)|
|8 threads|about 474 million|measured (median of 3 runs)|
|16 threads|about 908 million|measured (median of 3 runs)|
|32 threads|about 1.69 billion|measured (median of 3 runs, spread 14%)|

Hardware for the transfer table: AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated, one thread per core in four 8-core cache groups, JDK 25 (Temurin), one JVM. Throughput rises as more threads run in parallel; above 8 threads the run reaches into a second cache group and each added thread gains a little less. S++ Enterprise will add GPU-accelerated matching in the next release.

Known limits, a CPU ladder (estimated, not measured), correctness counts and data files are on the public page <https://servpp.com/performance/>.

## Demo

The public demo uses the official OPEX web client (MIT) as front end and S++ Exchange behind it, on one market between two demo assets. Since 2026-12-06 the public demo runs on the QService-hosted path (memory-mapped request log): it runs the trading core unchanged in an embedded QService host and adds a small S++ demo layer for credit custody: idempotent moves in and out by transfer id, a one-time grant and a net-out limit. After `kill -9` and restart, balances, open orders and order ids are identical. Fills shown in the page history are still kept in adapter memory and are lost on restart.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](37-genapp.md) · [Next Chapter](39-claims-and-evidence.md)
