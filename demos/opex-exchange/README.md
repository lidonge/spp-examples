# A super exchange on your personal desktop

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | OPEX exchange (opexdev/core), Kotlin, MIT. |
| S++ lines | 412 effective lines: 112 declarations, 300 logic. S++ lines are the model and demo layer in this directory (opexv11.spp and demo.spp), counted by the layout-neutral rule. No line-count ratio is published until the full translation scope is counted. |
| Equivalence | Release 26.12 verified 373 of 401 business REST endpoints (93.0%) and 396 of 424 endpoints, Kafka handlers and jobs combined (93.4%). Across 82 runs, 2,783 checkpoints yielded 2,728 exact matches, 55 classified departures and zero unexplained differences. The 28 remaining REST endpoints lack an upstream implementation in the pinned tree. Full-stack Compose parity remains open. |
| Performance | Order matching, one market, one matcher thread, GC set as in the GC deployment advice: 1.56 million orders/s (JVM default G1: 880,000 orders/s). Measured in process on QService (S++ Enterprise). Hardware: AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux. Cloud host, results vary by about plus or minus 20%. Fully generated code (SPP+APP+compiler), no hand-written server code. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Supported operations can use QService hosted push groups. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Conserved value is guaranteed by the language: a quantum transfer cannot create or lose value. |

<!-- facts:end -->

S++ Exchange is a spot exchange rebuilt from [OPEX](https://github.com/opexdev/core). The local web demo runs the generated S++ trading logic on an embedded QService host in one JVM. **Building it requires QService artifacts in addition to the Community SDK.** See [Run the trading client locally](#run-the-trading-client-locally) for the complete build. The business layer is open source in [spp-exchange](https://github.com/lidonge/spp-exchange) (Apache-2.0).

| What | Where |
| --- | --- |
| S++ model, application and physical bindings | [Core SPP and PHY](qsvc/r2-core/) plus the [demo SPP and combined APP](qsvc/demo-layer/) |
| Demo server and static page | [`web/`](web/) |
| Walkthrough landing page (served at the exchange root; its button opens the trading client) | [`web/guide/`](web/guide/), checks in [`web/e2e/e2e-guide.js`](web/e2e/e2e-guide.js) |
| Scenario files that drove the OPEX engine (17) | [`cases/`](cases/) |
| Recorded traces of OPEX and of the S++ port for the same scenarios | [`evidence/`](evidence/) |
| OPEX attribution (MIT, (c) 2021 OPEX) | [`NOTICE`](NOTICE) |

## Release 26.12

The full S++ Exchange translation (release 26.12, tag `opex2spp-26.12`, 2026-12-09) is verified against the pinned OPEX at commit `c246a3cf`. Of the 401 business REST endpoints, 373 (93.0%) are verified directly; counting REST endpoints, Kafka handlers and jobs together, 396 of 424 (93.4%). The full regression ran 82 comparer runs: 2,783 checkpoints, 2,728 exact, 55 classified departures, 0 differ. The 28 REST endpoints that are not translated proxy to opex-config, opex-support and opex-storage, which are absent from the pinned open-source tree, plus `/v1/rate/{base}/EXTERNAL`. The full-stack Docker Compose comparison was not part of this run.

## The OPEX web client as front end

The [OPEX web client](https://github.com/opexdev/web-app) (MIT, React) connects to the demo server. The server packages the walkthrough at `/demo/exchange/` even when the client is absent. Its button opens `app/`, which redirects to `panel`. Without `WEBAPP_DIST` at packaging time, that page returns 404.

**What the demo trades.** One market, `CREDIT_JOY` (base CREDIT, quote JOY), shared by all users. Price tick 0.01 JOY, quantity tick 0.01 CREDIT, order value between 1 and 1,000,000,000,000 JOY, **fee rates 0** for every account (the S++ market model names fee accounts, so they exist but receive nothing). Each user has three accounts, opened at first sign-in:

* `CREDIT`: play credits. Buy them with JOY from the market maker. The public demo disables transfers in.
* `JOY`: a play coin. `Exchange.enroll` opens all three positions and the credit ledger, then calls `enrollGrant` for 1,000,000 JOY. A second grant with the same trader reference is rejected (`CR010`).
* `CONV`: conversion-only credits, opened with balance 0 and shown as "coming soon". It has no in/out endpoints and no market.

**Moving credits.** `POST platform/v1/credit-in` and `credit-out` (JSON `{"transferId","user","amount"}`, header `X-Platform-Key`, enabled only when `PLATFORM_API_KEY` is set; do not expose this path publicly) call the S++ scenarios `moveCreditIn` / `moveCreditOut`. Both are idempotent by direction and `transferId` (a stored receipt; a replay answers `duplicate:true`). Within each direction, the same `transferId` with a different user or amount is a conflict decided in S++: HTTP 409, `diagnostic` `CR009`. The rule "a user can move out at most what they have moved in, net; credits gained by trading stay in the demo" is the S++ check `checkNetOut` over the `CreditLedger` entity, not Java (violation: `CR007`, HTTP 409). Amounts have at most 2 decimals.

**Market maker.** `market-maker` is an ordinary user (`web/java/MarketMaker.java`) that places and cancels limit orders through the same S++ scenarios as everybody. It is funded by the S++ `depositHouse` scenario (`MM_START_CREDIT` = 1,000,000 CREDIT, `MM_START_JOY` = 1,000,000,000 JOY) and never moved credits in, so under the net-out rule its CREDIT can never leave the demo, and users who buy CREDIT from it do not raise their own net credit-in. It always quotes both sides (`MM_LEVELS` 10 per side, `MM_STEP_PCT` 0.1, inner spread `MM_SPREAD_PCT` 0.2, `MM_SIZE_CREDIT` 20 per level). Inventory skew only shrinks the size on the scarce side (floor 10%). When an inventory drops below `MM_LOW_FRACTION` (0.10) of its start it is topped up through the S++ deposit and the refill is logged. The mid price starts at `MM_REF_PRICE` (1,000 JOY per CREDIT), then follows the smoothed price of user trades (`MM_SMOOTH` 0.3), with the mid price moving at most `MM_MAX_DRIFT_PCT_PER_MIN` (2) percent per minute. It refreshes after every fill and every `MM_INTERVAL_MS` (2000) ms, and leaves identical quotes in place. It has no profit strategy.

**Restart behaviour.** The embedded QService host uses `MEMORY` by default. Restarting signs users out and resets balances, open orders, credit allowances and transfer receipts. The adapter also loses its fills and closed-order history. Setting `DATA_DIR` gives the host a directory for its signed-release archive. With this setting, trading state still resets on restart.

**Identity.** The exchange only needs a subject. `Identity.java` is the interface; `IDENTITY=demo` (default, local testing only) issues HS256 JWTs with Nimbus JOSE for two preset users (`alice@demo.local`, `bob@demo.local`, password `demo`) and answers the web client's OIDC token calls. `IDENTITY=platform` signs users in through the website platform. The platform (`GET /auth/sso/exchange`, signed-in browsers only) redirects to `<DEMO_BASE>/sso#token=<JWT>` with a 120 s RS256 token (`iss`, `aud` = `spp-demo-exchange`, pseudonymous `sub`, `exp`, one-time `jti`; header `kid`). The `/sso` page swaps it at the token endpoint (grant `platform_token`) for the exchange's own HS256 session (30 min access, 2 h refresh, the web client's normal refresh grant keeps it alive) and stores the refresh token where the client looks for it; a replayed, expired, mis-signed or wrong-audience token is refused, and a raw platform token is never accepted as a bearer. Configuration: `SSO_JWKS` (the platform's public key set, from `<platform>/auth/sso/jwks.json`), `SSO_ISSUER` (the platform origin), optional `SSO_AUDIENCE`, and `SSO_LOGIN_URL` (`<platform>/auth/sso/exchange`): with it the client's own `/login` and `/register` routes redirect to the platform sign-in (injected through `env.js`, no client rebuild). Sessions live in process memory: a restart signs users out. Verified end to end against the platform's local simulation (email sign-in); Google sign-in uses the same platform session and is covered by the platform's sign-in continuation (`?sso=exchange` survives the Google redirect).

**Web adapter.** [WebApp.java](web/java/WebApp.java) handles HTTP and formats the order, balance and trade views. [Exchange.java](web/java/Exchange.java) calls the generated scenarios and keeps display history in memory.

**Not available (empty or "not available in the demo"):** registration, KYC, profile editing, API keys, sessions list, OTP, deposit and withdraw addresses, payment gateways, market orders (the S++ profile is limit-only), the TradingView "advanced" chart page (proprietary library left out; the page shows a notice, the lightweight candle chart stays). Closed orders and fills are trimmed to the newest 5,000.

## Run the trading client locally

From this directory, use Bash, JDK 25, a matching Basic CLI jar and a Maven repository containing the jars below. The Community CLI alone cannot build this demo. The client build also needs Node.js (use 22), npm, curl, tar, GNU sed, patch, Python 3 and internet access. The scripts replace their output directories.

* `com.servpp` version `1.0-SNAPSHOT` — `core`, `qsvc-hosted-spi`, `qsvc-order-book`, `calc-engine`, `amount-expr` and `pushdown-check`.
* `com.servpp.distributed` version `1.0-SNAPSHOT` — `qservice-client` and `qservice-tools`.
* [Backend dependencies](web/build-demo.sh) — Jackson core, databind and annotations (latest release jars in the cache), slf4j-api 2.0.9, jctools-core 4.0.7, agrona 2.7.2, H2 2.2.224, jakarta.annotation-api 2.1.1, jakarta.validation-api 3.0.2, swagger-annotations 2.2.17, jackson-databind-nullable 0.2.6, MyBatis 3.5.15 and nimbus-jose-jwt 9.37.3.

Replace the three paths with absolute paths. Keep `DEMO_BASE` the same at build time and startup because the client embeds it.

```bash
export JAVA_HOME="/path/to/jdk-25"
export PATH="$JAVA_HOME/bin:$PATH"
export BASIC_CLI_JAR="/path/to/spp-basic-cli.jar"
export SDK_M2="/path/to/dependency-cache"
export DEMO_BASE=/demo/exchange
web/build-webapp.sh out/webapp &&
  WEBAPP_DIST="$PWD/out/webapp" web/build-demo.sh out/exchange &&
  PORT=18102 IDENTITY=demo out/exchange/start.sh
```

Open [the walkthrough](http://127.0.0.1:18102/demo/exchange/) on the same machine. The server binds to loopback. Select **Open the trading client** and sign in with a preset account listed under **Identity** above.

### Optional browser checks

With the local demo running, open another terminal in this directory. Both checks need Node.js, Chrome and a locally installed `puppeteer-core`. Set `CHROME` to your browser executable if it differs from `/usr/bin/google-chrome`. Set `PUPPETEER_CORE` to the module directory if Node cannot resolve it. The second check places and cancels orders as a preset user and expects a fill. Run it on a fresh local market.

```bash
node web/e2e/e2e-guide.js http://127.0.0.1:18102/demo/exchange
node web/e2e/e2e-final.js http://127.0.0.1:18102/demo/exchange
```

## How it works

1. The adapter assigns an `acceptNo` from an atomic counter and calls [`submitBuy` or `submitSell`](qsvc/r2-core/opexv11.spp). The counter starts at the largest acceptance number still in the book, or zero for an empty book. Orders at the same price have priority in acceptance order.
2. The S++ admission checks report diagnostics such as `TICK_QUANTITY` and `TICK_PRICE`. A buy reserves JOY and a sell reserves CREDIT.
3. The [OrderBook schedule](qsvc/demo-layer/opexv11.app) runs `matchBooks` after `recordBuy` or `recordSell`, then `settleBooks` and `closeOrders`. Settlement moves balances by quantum transfers. The cancellation scenario is `submitCancel`.
4. The [custody layer](qsvc/demo-layer/demo.spp) tracks net credit inflow in `CreditLedger.allowance`. The group schedules `recordMove` after `creditIn`, `creditOut` or `grantJoy` to record the receipt or identify a duplicate or conflict.

The old `classic/` page redirects to the walkthrough. Its session endpoint returns `shared` and its trading calls return HTTP 410. The separate `POST classic/api/load` check runs on a temporary host and can be disabled with `LOAD_TEST=off`.

## Measured equivalence with OPEX

The same S++ trading logic was also hosted on a transactional quantum store with an order-matching engine (a separate work, outside this directory) and replayed against the OPEX engine pinned at `c246a3cf6d1662a2e6048fc7a247add3a91c767e`:

* 32 trading scenarios, 129 commands: 28 scenarios match OPEX exactly, three differ only in a rejected-row record, and one reproduces a defect of the pinned OPEX (a zero-priced market buy settles one-sided).
* All 17 stored OPEX traces under [`evidence/`](evidence/) were reproduced by the port, including every checkpoint of the seven historical GTC scenarios.

The 17 scenario files and traces here are a historical subset. The 373 verified REST endpoints above refer to the full translation. The local [demo check](../../tools/check-demos.sh) builds the backend and exercises custody rules and non-filling orders. Set `OPEX_EXPECT_FILLS=1` to include a fill on a compatible QService host.

## What you can trade

The shared `CREDIT_JOY` market accepts limit orders only. The client submits good-till-cancelled (GTC) orders. Any unfilled quantity rests in the book until filled or cancelled. The engine also handles immediate-or-cancel (IOC) and fill-or-kill (FOK), illustrated in [walkthrough step 5](web/guide/index.html#tif) and the replay cases. The form has no IOC or FOK selector. Deposits and withdrawals are simulated.

## Licence

The demo code in this directory is MIT-licensed like the rest of this repository. OPEX itself is MIT-licensed, (c) 2021 OPEX, see [`NOTICE`](NOTICE); no OPEX source code is included here.
