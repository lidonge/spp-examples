# A super exchange on your personal desktop

A small spot exchange whose complete trading logic (admission checks, price-time matching, fills, fee settlement, balance holds and releases) is written in S++ and runs on a single laptop JVM with an embedded H2 database. This directory holds the S++ source, a browser demo that lets you place orders against it, and the evidence that the logic reproduces the behaviour of the open-source [OPEX](https://github.com/opexdev/core) exchange engine.

| What | Where |
| --- | --- |
| S++ model, application and physical bindings | [`spp/opex.spp`](spp/opex.spp), [`spp/opex.app`](spp/opex.app), [`spp/opex.phy`](spp/opex.phy) |
| Demo server and static page | [`web/`](web/) |
| Scenario files that drove the OPEX engine (17) | [`cases/`](cases/) |
| Recorded traces of OPEX and of the S++ port for the same scenarios | [`evidence/`](evidence/) |
| OPEX attribution (MIT, (c) 2021 OPEX) | [`NOTICE`](NOTICE) |

## How it works

* Each order is one S++ scenario call. Admission rules (known market, tick sizes, minimum and maximum order size, funding, live-order limits) produce named diagnostics such as `OX005` or `FX003` instead of exceptions.
* Matching is a `matchOrder` operation on the resting-order pool. The generated service pushes it down to the H2 order table over local JDBC.
* Balances are quantum transfers (`->`): a buy freezes quote asset, each fill moves assets between traders, and fees move to the platform account. Conservation is enforced by the runtime, and a transfer that would overdraw an account is rejected as `QUANTUM_BOUND_REJECTED`.
* Order sequence numbers come from a database sequence, which gives price-time priority.
* The Java in `web/java/` is adapter code only: HTTP, sessions, rate limits, and calls into the generated services. It contains no matching or balance logic.

## Try it

Needs JDK 25, the S++ Basic CLI jar and its small dependency cache.

```bash
export JAVA_HOME=/path/to/jdk-25
export BASIC_CLI_JAR=/path/to/spp-basic-cli.jar
export SDK_M2=/path/to/dependency-cache
web/build-demo.sh out/exchange
PORT=18102 DEMO_BASE=/demo/exchange out/exchange/start.sh
```

Open `http://127.0.0.1:18102/demo/exchange/`. The server binds to loopback only and is meant to sit behind a reverse proxy.

What you can do in the page: place buy or sell orders as `alice` or `bob` (`maker` supplies the resting liquidity), with GTC (rests in the book) or IOC (fills what it can, cancels the rest), see the depth, the trade list and the balances (available / frozen) after each order, cancel resting orders, see the exact request and response of every call, and run a bounded load test.

**Market orders.** This profile of the S++ exchange accepts limit orders only. The page's "market" button sends an IOC limit order at a protection price you choose, and says so.

**Isolation and limits.** Every visitor gets a private market: all rows are namespaced by a random session id and purged on expiry. Request bodies are limited to 2 KB, at most 200 sessions are held, sessions expire after 30 minutes idle, each market holds at most 150 live orders and 200 trades, API requests are rate limited per client address, and requests never touch the file system. The load test is limited to one run per 30 seconds per session and 12 seconds of work; set `LOAD_TEST=off` to disable it.

**Load test.** The test sends pseudo-random GTC and IOC limit orders (fixed seed) around a mid price of 50,000 into a fresh private market, after a 100-order warm-up, and reports orders accepted and rejected, trades, wall time, orders per second and p50/p99 latency, together with the number of cores of the machine it ran on. The result is an honest measurement of this local H2 configuration, not a claim about exchange-grade throughput: expect hundreds of orders per second on a desktop, not tens of thousands. The page shows the measured value for the machine that is serving it.

## Measured equivalence with OPEX

The same S++ trading logic was also hosted on a transactional quantum store with an order-matching engine (a separate work, outside this directory) and replayed against the OPEX engine pinned at `c246a3cf6d1662a2e6048fc7a247add3a91c767e`:

* 32 trading scenarios, 129 commands: 28 scenarios match OPEX exactly, three differ only in a rejected-row record, and one reproduces a defect of the pinned OPEX (a zero-priced market buy settles one-sided).
* All 17 stored OPEX traces under [`evidence/`](evidence/) were reproduced by the port, including every checkpoint of the seven historical GTC scenarios.

**Scope of these figures.** They were measured on the quantum-store hosted variant. The demo in this directory runs a different, simpler variant: the same admission and settlement rules, limit orders only, matching pushed down to H2. The 17 scenario files in `cases/` and their traces are the historical subset; for that variant a replay of 14 scenarios passed in the Basic repository's `verify-opex-r2.sh`. Nothing here claims that the H2 variant has been replayed against all 32 scenarios.

## Not implemented

* The escrow design that removes the order queue is not implemented. Orders in this demo are applied one at a time per market.
* Market orders, FOK and self-trade-prevention modes are not offered in this profile.
* No persistence across restarts and no real custody: deposits and withdrawals are simulated balance changes.

## Licence

The demo code in this directory is MIT-licensed like the rest of this repository. OPEX itself is MIT-licensed, (c) 2021 OPEX, see [`NOTICE`](NOTICE); no OPEX source code is included here.
