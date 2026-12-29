# Chapter 38 — Case Study: S++ Exchange, Rebuilt from the Open-Source OPEX Exchange (Kotlin, Partial Conversion)

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

S++ Exchange is rebuilt in S++ from the open-source OPEX exchange, a spot exchange written in Kotlin (MIT, (c) 2021 OPEX). Unlike the two COBOL cases, its conversion is **partial**: release 26.12 "Altair" (December 9, 2026) translates 373 of the 401 business REST endpoints. This chapter reports the verified part, the order-book model the conversion produced, and measurements of the generated matching service. The public demo is in the repository's [exchange directory](../../../demos/opex-exchange/README.md). The business layer is open source: [spp-exchange](https://github.com/lidonge/spp-exchange) (Apache-2.0).

## Source System and Scope

The upstream [OPEX core](https://github.com/opexdev/core) is pinned at commit `c246a3cf`. Its business modules (API, wallet, accountant, market, profile, chain gateway, price management, matching engine and matching gateway) contain about 59.4k non-test Kotlin lines. Technical modules (authentication gateway, user management, OTP, device management, event log) are replaced by open-source components and are not translated.

Coverage is counted per REST endpoint. The original has 476 REST endpoints; 75 are technical and replaced by open-source components, leaving 401 business endpoints. In release 26.12 (December 9, 2026), 373 of them (93.0%) are verified directly: their business logic was replayed against the pinned original at that endpoint. Counting the REST endpoints, the Kafka handlers and the jobs together, 396 of 424 (93.4%) are verified directly. (The previous status, on December 7, 2026, was 291 of 401, 72.6%.) The mapping from endpoint to checkpoint set is a judgement, not a machine proof.

The verified part is the money path: order placement and cancellation, matching, fees, holds and settlement, deposit, the withdrawal lifecycle and limits, internal transfers, vouchers, currency and gateway configuration, the chain deposit gateway, market data, order and trade history, and profile review; it also covers OTC and swap, wallet reads and statistics, the address book and bank accounts. Not translated: 28 REST endpoints (15 configuration, content and user-level endpoints, 11 support endpoints, 1 support attachment endpoint, and the landing external-rate endpoint). Their handlers proxy to opex-config, opex-support and opex-storage, which are absent from the pinned open-source tree, and the route `/v1/rate/{base}/EXTERNAL` has no backend there either, so there is no behaviour to translate or replay. Because the S++ covers only part of the Kotlin scope, no line ratio is given here.

## Verification

The work was cut into **slices**, each one a functional area such as trading or deposits. Each slice was **replayed** against the pinned OPEX: the same sequence of requests was sent to both systems, and the results were compared at **checkpoints** (a reply, a balance, a stored row). Every difference was either fixed or **classified**, that is, named and explained, for example as a reproduced defect of the original.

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

Matching was remodelled rather than transcribed line by line. The idea is to treat the market itself as an account. Every new order first completes a conserved transaction of two transfers (two **legs**) with this virtual market account:

- A buyer hands the money to the market, and the market lends the buyer a claim on the goods.
- A seller hands the goods to the market, and the market owes the seller the money.

The market therefore keeps two **books**, as arrays (Chapter 16): **bids** (waiting buy orders) and **asks** (waiting sell orders), each sorted by price. The service that records a buy order looks like this (excerpt):

```spp
quantum update recordBuy(OrderRequest, TraderContract, Position, Settlement, MarketAccount) {
    // find or create the price level, then append the new QueueItem to it and to market.fresh
    pay.balance -> market.cash : request.quantity * request.price;   // money to the market
    item.qty -> item.claim : request.quantity;                       // market lends the goods
}
```

In `recordBuy`, `pay` is the buyer's money position, `market` the market account, and `item` the new entry in the bid book; `item.qty` records the goods the market lent to the order (it falls below zero when the order is recorded), and `item.claim` is what the market owes the order.

![Figure 38.1 — The market as an account: entry legs of a buy and a sell order](../figures/part-07-advanced-cases/38-entry-legs.svg)

*Figure 38.1 — The market as an account: entry legs of a buy and a sell order.*

Matching is then **reconciliation** of the two books. While the best bid price is at or above the best ask price, a buyer and a seller can trade, and one **round** offsets them. Each round is one uninterruptible transaction, and a new order is always a later transaction. The order that was in the book first sets the trade price. Each **fill** (one trade between one bid and one ask) inside the round is a set of transfers:

```spp
ask.qty -> bid.qty : q;
bid.claim -> bid.receive.balance : q - fill.buyerFee;
bid.claim -> market.baseFee.balance : fill.buyerFee;
ask.claim -> ask.receive.balance : askNotional - feeFromClaim;
ask.claim -> market.quoteFee.balance : feeFromClaim;
if (fill.price < bl.price) { market.cash -> bid.improvement : q * (bl.price - fill.price); }
```

Read the lines in order. The seller's `q` units repay the goods the market lent to the buyer's order. The buyer's claim pays out the goods, minus the buyer's fee, to the buyer's receiving account, and the fee to the market's fee account. The same happens on the seller's side with the money. If the buyer offered more than the trade price `fill.price`, the difference (the **price improvement**) is returned from the market's cash. For every offset pair the net change of `market.cash` is zero.

![Figure 38.2 — One fill inside a reconciliation round](../figures/part-07-advanced-cases/38-one-fill.svg)

*Figure 38.2 — One fill inside a reconciliation round.*

A cancellation moves the two entry legs back. **Time-in-force** rules, which say how long an order may wait, are part of the same service. A **fill-or-kill** order must be filled completely at once or not at all; if it cannot be, it is reversed before any fill. An **immediate-or-cancel** order takes whatever can be filled now; its unfilled remainder is reversed at the end of the round. The trading core with these services, its checks and its scenarios is one 429-line S++ file.

The model is implemented in S++ Community (formerly Basic) and hosted in QService, the closed S++ Enterprise service that keeps quantum balances and runs quantum services next to them. Its **parity**, meaning that both runtimes give the same results, is checked between the hosted group and Community's local execution of the same S++: 32 cases and 129 checkpoints in four configurations (ring or default collections, binary or Protobuf encoding), and per-command conservation over a 23,266-command workload. The latest revision's replay against the pinned OPEX, with its classified differences, is still being closed.

## Generated Matching Service and Measurements

The order-book services form an APP **push group** (Chapter 22): APP declares that these services run inside QService, next to the balances, instead of in the application process. The APP also chooses how values and collections are stored, with no change to the S++. Decimals become 64-bit or 128-bit integers, and the books become ring buffers:

```app
decimal default (32,14) as long128;
decimal (18,10) as long;
bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
```

Inputs to the order matching measurements are the business S++ (read-only, not edited for speed), the APP configuration and the compiler, which generates the pushed-down QService services. There is no hand-written QService server code and no S++ Exchange-specific optimisation; the typed push engine is a general runtime used by every S++ program.

**Single-market hardware:** AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux; cloud host, results vary by about ±20%. Fully generated code (S++ + APP + compiler), no hand-written server code.

**Matching workload:** one market, 1 million orders, in memory.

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

**In-memory balance-transfer microbenchmark.** Each thread used its own table of 1,024 accounts and a separate journal context. The standalone benchmark measures in-memory transfers and excludes application processing, network traffic and database commits.

|Threads, each on its own accounts|Transfers per second|Basis|
|---|---|---|
|1 thread|about 68 million|measured (median of 3 runs, spread 5%)|
|2 threads|about 117 million|measured (median of 3 runs)|
|4 threads|about 235 million|measured (median of 3 runs)|
|8 threads|about 474 million|measured (median of 3 runs)|
|16 threads|about 908 million|measured (median of 3 runs)|
|32 threads|about 1.69 billion|measured (median of 3 runs, spread 14%)|

Hardware for the transfer table: AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated, one thread per core in four 8-core cache groups, JDK 25 (Temurin), Linux, one JVM. Throughput rose as more threads ran in parallel in this workload.

Known limits, a CPU ladder (estimated, not measured), correctness counts and data files are on the public page <https://servpp.com/performance/>.

## Demo

The public demo uses the official OPEX web client (MIT) as front end and S++ Exchange behind it, on one market between two demo assets. Since 2026-12-06 the public demo runs on the QService-hosted path: it runs the trading core unchanged in an embedded QService host and adds a small S++ demo layer for credit custody: idempotent moves in and out by transfer id, a one-time grant and a net-out limit. The demo runs one space in memory mode. Balances and open orders are kept in that host and are reset when the process restarts, and the fills shown in the page history are kept in adapter memory and are lost with them. The demo does not use the memory-mapped primary/follower mode of Chapter 20.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](37-genapp.md) · [Next Chapter](39-claims-and-evidence.md)
