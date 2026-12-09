# A super exchange on your personal desktop

A small spot exchange whose complete trading logic (admission checks, price-time matching, fills, fee settlement, balance holds and releases) is written in S++ and runs on a single laptop JVM with an embedded H2 database. This directory holds the S++ source, a browser demo that lets you place orders against it, and the evidence that the logic reproduces the behaviour of the open-source [OPEX](https://github.com/opexdev/core) exchange engine.

| What | Where |
| --- | --- |
| S++ model, application and physical bindings | [`spp/opex.spp`](spp/opex.spp), [`spp/opex.app`](spp/opex.app), [`spp/opex.phy`](spp/opex.phy) |
| Demo server and static page | [`web/`](web/) |
| Walkthrough landing page (served at the exchange root; its button opens the trading client) | [`web/guide/`](web/guide/), checks in [`web/e2e/e2e-guide.js`](web/e2e/e2e-guide.js) |
| Scenario files that drove the OPEX engine (17) | [`cases/`](cases/) |
| Recorded traces of OPEX and of the S++ port for the same scenarios | [`evidence/`](evidence/) |
| OPEX attribution (MIT, (c) 2021 OPEX) | [`NOTICE`](NOTICE) |

## Release 26.12

The full OPEX-to-S++ translation (release 26.12, tag `opex2spp-26.12`, 2026-12-09) is verified against the pinned OPEX at commit `c246a3cf`. Of the 401 business REST endpoints, 373 (93.0%) are verified directly; counting REST endpoints, Kafka handlers and jobs together, 396 of 424 (93.4%). The full regression ran 82 comparer runs: 2,783 checkpoints, 2,728 exact, 55 classified departures, 0 differ. The 28 REST endpoints that are not translated proxy to opex-config, opex-support and opex-storage, which are absent from the pinned open-source tree, plus `/v1/rate/{base}/EXTERNAL`. The full-stack Docker Compose comparison was not part of this run. Measured on 2× AMD EPYC 7571 (Zen 1, 2.2 GHz).

## The OPEX web client as front end

The public demo at `/demo/exchange/` is the official [OPEX web client](https://github.com/opexdev/web-app) (MIT, React), built from a pinned commit by `web/build-webapp.sh`. The trading logic behind it is the S++ exchange in `spp/`. The earlier per-visitor BTC/USDT sandbox page is gone: `/demo/exchange/classic/` now redirects to the exchange page (only the bounded `classic/api/load` endpoint remains).

**What the demo trades.** One market, `CREDIT_JOY` (base CREDIT, quote JOY), shared by all users. Price tick 0.01 JOY, quantity tick 0.01 CREDIT, order value between 1 and 1,000,000,000,000 JOY, **fee rates 0** for every account (the S++ market model names fee accounts, so they exist but receive nothing). Each user has three accounts, opened at first sign-in:

* `CREDIT`: credit points that the user moved in from the website (see below).
* `JOY`: a play coin. 1,000,000 JOY are granted once, inside the S++ scenario `enrollTrader` (it also opens the three accounts, the fee contract and the credit ledger), under the reference `grant|<user>`; repeating it is rejected by S++ (`CR010`). No refill.
* `CONV`: conversion-only credits, opened with balance 0 and shown as "coming soon". It has no in/out endpoints and no market.

**Moving credits.** `POST platform/v1/credit-in` and `credit-out` (JSON `{"transferId","user","amount"}`, header `X-Platform-Key`, enabled only when `PLATFORM_API_KEY` is set; do not expose this path publicly) call the S++ scenarios `moveCreditIn` / `moveCreditOut`. Both are idempotent by `transferId` (a stored receipt; a replay answers `duplicate:true`). The same `transferId` with a different user, asset or amount is a conflict decided in S++: HTTP 409, `diagnostic` `CR009`. The rule "a user can move out at most what they have moved in, net; credits gained by trading stay in the demo" is the S++ check `checkNetOut` over the `CreditLedger` entity, not Java (violation: `CR007`, HTTP 409). Amounts have at most 2 decimals.

**Market maker.** `market-maker` is an ordinary user (`web/java/MarketMaker.java`) that places and cancels limit orders through the same S++ scenarios as everybody. It is funded by the S++ custody deposit flow (`MM_START_CREDIT` = 1,000,000 CREDIT, `MM_START_JOY` = 1,000,000,000 JOY) and never moved credits in, so under the net-out rule its CREDIT can never leave the demo, and users who buy CREDIT from it do not raise their own net credit-in. It always quotes both sides (`MM_LEVELS` 10 per side, `MM_STEP_PCT` 0.1, inner spread `MM_SPREAD_PCT` 0.2, `MM_SIZE_CREDIT` 20 per level). Inventory skew only shrinks the size on the scarce side (floor 10%). When an inventory drops below `MM_LOW_FRACTION` (0.10) of its start it is topped up through the S++ deposit and the refill is logged. The mid price starts at `MM_REF_PRICE` (1,000 JOY per CREDIT), then follows the smoothed price of user trades (`MM_SMOOTH` 0.3), with the mid price moving at most `MM_MAX_DRIFT_PCT_PER_MIN` (2) percent per minute. It refreshes after every fill and every `MM_INTERVAL_MS` (2000) ms, and leaves identical quotes in place. It has no profit strategy.

**Durability.** Set `DATA_DIR` and `start.sh` runs the embedded H2 in file mode (`WRITE_DELAY=0`, every committed write is flushed) under that directory; the JDBC URL reaches the S++ physical bindings as the `${JDBC}` placeholder of `spp/opex.phy`, resolved from `-DJDBC`. Users, balances (the quantum values live in the same database), orders, the credit ledger and the transfer receipts survive a restart. The adapter's read views (recent fills, order times and sizes) are journalled into two S++ entities, `FillRecord` and `OrderNote`, and reloaded at start. Without `DATA_DIR` everything is in memory. `MAX_USERS` (default 10000) caps the number of users. Per-visitor sandbox rows of the classic page are dropped at start.

**Identity.** The exchange only needs a subject. `Identity.java` is the interface; `IDENTITY=demo` (default, local testing only) issues HS256 JWTs with Nimbus JOSE for two preset users (`alice@demo.local`, `bob@demo.local`, password `demo`) and answers the web client's OIDC token calls. `IDENTITY=platform` signs users in through the website platform. The platform (`GET /auth/sso/exchange`, signed-in browsers only) redirects to `<DEMO_BASE>/sso#token=<JWT>` with a 120 s RS256 token (`iss`, `aud` = `spp-demo-exchange`, pseudonymous `sub`, `exp`, one-time `jti`; header `kid`). The `/sso` page swaps it at the token endpoint (grant `platform_token`) for the exchange's own HS256 session (30 min access, 2 h refresh, the web client's normal refresh grant keeps it alive) and stores the refresh token where the client looks for it; a replayed, expired, mis-signed or wrong-audience token is refused, and a raw platform token is never accepted as a bearer. Configuration: `SSO_JWKS` (the platform's public key set, from `<platform>/auth/sso/jwks.json`), `SSO_ISSUER` (the platform origin), optional `SSO_AUDIENCE`, and `SSO_LOGIN_URL` (`<platform>/auth/sso/exchange`): with it the client's own `/login` and `/register` routes redirect to the platform sign-in (injected through `env.js`, no client rebuild). Sessions live in process memory: a restart signs users out. Verified end to end against the platform's local simulation (email sign-in); Google sign-in uses the same platform session and is covered by the platform's sign-in continuation (`?sso=exchange` survives the Google redirect).

**Adapter only.** `web/java/WebApp.java` parses the Binance-compatible and OPEX calls the client makes, calls the generated scenarios (`placeLimitOrder`, `cancelOrder`, `deposit`, `moveCreditIn`, `moveCreditOut`, `grantPlayCoin`) and formats stored rows. Read-side projections (depth levels, candles, 24h ticker, order and trade lists) are still computed in Java from S++ tables and the journalled fills. The OPEX slice S5 market-data projection (depth, trade history, ticker, UTC candles) is not wired in yet: it is written for the committed-flow hosting of the quantum-store variant, not for this H2 profile. Account opening and the grant are the S++ scenario `enrollTrader`.

**Not available (empty or "not available in the demo"):** registration, KYC, profile editing, API keys, sessions list, OTP, deposit and withdraw addresses, payment gateways, market orders (the S++ profile is limit-only), the TradingView "advanced" chart page (proprietary library left out; the page shows a notice, the lightweight candle chart stays). Closed orders and fills are trimmed to the newest 5,000.

**Run it.**

```bash
export JAVA_HOME=/path/to/jdk-25 BASIC_CLI_JAR=/path/to/spp-basic-cli.jar SDK_M2=/path/to/dependency-cache   # cache also needs nimbus-jose-jwt 9.37.3
DEMO_BASE=/demo/exchange web/build-webapp.sh out/webapp          # needs node 20+, npm, internet
WEBAPP_DIST=$PWD/out/webapp web/build-demo.sh out/exchange
DATA_DIR=/var/lib/opex-demo PORT=18102 DEMO_BASE=/demo/exchange PLATFORM_API_KEY=local-test-key out/exchange/start.sh
```

The base path is baked into the web client at build time, so `DEMO_BASE` must match at both steps. The Basic CLI jar must be a recent one (the model uses `pushdown`). `build-webapp.sh` installs with `npm ci` against `web/webapp-lock/package-lock.json` and applies `web/webapp-patches/` (a missing hook export, no mobile redirect, no advanced chart).

**QService.** This profile keeps its quantum values in the embedded H2 (`jdbcQuantum`), and the order-matching step is pushed down to that same database (`pushdown matchOrder to orderPool`). Running the demo on QService's durable file backend instead needs the model hosted with `quantum { system: UNIFIED_SERVICE }`, a QService deployment, and a Basic runtime pack that matches it, plus matching inside QService; that is the quantum-store hosted variant, not this directory.

## How it works

* Each order is one S++ scenario call. Admission rules (known market, tick sizes, minimum and maximum order size, funding, live-order limits) produce named diagnostics such as `OX005` or `FX003` instead of exceptions.
* Matching is a `matchOrder` operation on the resting-order pool. The generated service pushes it down to the H2 order table over local JDBC.
* Balances are quantum transfers (`->`): a buy freezes quote asset, each fill moves assets between traders, and fees move to the platform account. Conservation is enforced by the runtime, and a transfer that would overdraw an account is rejected as `QUANTUM_BOUND_REJECTED`.
* Order sequence numbers come from a database sequence, which gives price-time priority.
* The Java in `web/java/` is adapter code only (the market maker is a trader client, not exchange logic): HTTP, sessions, rate limits, and calls into the generated services. It contains no matching or balance logic.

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

## QService-hosted variant (branch feat/opex-webapp-qsvc)

`qsvc/` holds stage A of moving this demo off embedded H2: the accepted OPEX r2 core (`qsvc/r2-core`, an unchanged copy of the Basic test fixture at b0cbfde) is compiled to a push group, published as a signed hosted jar and run in an embedded QService host (`QServiceHostMain`, QService branch `feat/hosted-host`: sequenced provisioning, read-only query, in-memory store, store selectable by configuration). `qsvc/stagea/StageA.java` drives the generated `submitBuy`/`submitSell` scenarios through it. Measured on a 128-core server, one serial client, 20,000 random GTC/IOC limit orders: about 560 orders/s, p50 1.4 ms (H2 file mode: 51 orders/s, p50 13.6 ms).

Stage B (done): `qsvc/demo-layer/demo.spp` adds the credit custody rules to the same push group without touching the r2 core: `creditIn`/`creditOut`/`grantJoy` quantum services, a `CreditLedger` root per trader (quantum `allowance` = moved in minus moved out, with the gateway `mirror` as its counter leg) and nested `TransferReceipt[]` unique by transfer id. Rules, one by one: CR001 reference required, CR003 only CREDIT can move, CR004 amount positive with at most 2 decimals, CR002 replay of the same transfer (same trader, asset, amount) answers duplicate, CR009 same transfer id with another trader, asset or amount is a conflict, CR007 a trader cannot move out more than the net moved in (checked from the ledger and enforced again atomically by the bound `ledger.allowance >= 0`), CR008 the grant must be exactly 1,000,000 JOY, CR010 a second grant under `grant|<trader>` is rejected. The opexv11.app change is only the extra services in the group, the new quantum attributes and keys. `stagea/StageB1.java` exercises these rules through the generated scenarios and the hosted endpoint (all behave as listed; the bound rejection shows as `QUANTUM_BOUND_REJECTED`).

Web demo on QService: `web/build-demo.sh` builds the signed release and the adapter; `web/start.sh` runs it (`QSVC_STORE=MEMORY` or `MAPPED_FILE`, the latter keeps a memory-mapped log of accepted requests under `$DATA_DIR/qsvc-store`, replayed at start; no per-request fsync, a periodic force). The adapter (`OpexEngine`, `Exchange`) is a thin facade over the generated scenarios: one shared CREDIT_JOY market, balances and matching only in QService, the market maker is a client bot. Checks: `web/e2e/e2e-final.js` (headless Chrome: login, resting order, fill, balances, cancel) all pass; `kill -9` and restart leave balances, open orders and order ids identical. `POST classic/api/load` (1,000 orders on a throw-away host, 128-core server): 128 to 430 orders/s cold to warm, p50 2.3 to 7 ms, versus H2 41 to 51 orders/s, p50 13.6 to 15 ms. Known limits: fills and closed-order history shown in the UI are adapter memory (lost on restart), the per-visitor sandbox of the H2 demo is gone (its classic endpoints answer 410), single market only.
