# exchange-core on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | exchange-core, Java, Apache-2.0. 494 lines in scope (layout-neutral). |
| S++ lines | 318 effective lines: 84 declarations, 234 logic. S++ is 0.64 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 5,006 command sequences, 97,359 commands, 302,089 compared fields, 0 differences against the original engine. |
| Performance | Order matching, one market, one matcher thread, GC set as in the GC deployment advice: 1.56 million orders/s (JVM default G1: 880,000 orders/s). Measured in process on QService (S++ Enterprise). Hardware: AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux. Cloud host, results vary by about plus or minus 20%. Fully generated code (SPP+APP+compiler), no hand-written server code. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Supported operations can use QService hosted push groups. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Conserved value is guaranteed by the language: a quantum transfer cannot create or lose value. Concise: 0.64 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

[exchange-core](https://github.com/exchange-core/exchange-core) (Java, Apache-2.0) is a high-performance matching engine and risk
engine for exchanges. This directory holds the spot-market order book, the risk holds and the settlement of trades rewritten in S++,
checked against the original engine, with a fixed set of command sequences and the original's own answers recorded as the oracle.

| What | Where |
| --- | --- |
| Order book, risk checks, holds, closing the books, settlement | [`spp/xcore.spp`](spp/xcore.spp) |
| APP (tables, indexes, repository reads, quantum resources) and PHY (H2, local quantum store) | [`spp/xcore.app`](spp/xcore.app), [`spp/xcore.phy`](spp/xcore.phy) |
| Oracle driver for the original engine (drives `ExchangeCore` in-process) | [`oracle/driver/Oracle.java`](oracle/driver/Oracle.java) |
| Front end of the test (calls the generated scenarios only) | [`tools/runner/XRunner.java`](tools/runner/XRunner.java) |
| Case generator, difftest, mutants, LOC tools | [`tools/`](tools/) |
| Cases and recorded oracle outputs (gzip) | [`cases/`](cases/), [`expected/`](expected/) |
| Results | [`evidence/`](evidence/) |

No exchange-core source is stored here. `tools/fetch-upstream.sh` clones and builds the pinned commit
`400eacc95e322a39514efa302396a3f941328c0f` (0.7.0-SNAPSHOT, December 9, 2026). See [`NOTICE`](NOTICE) and [`licenses/`](licenses/).

## Results

* **Original engine against S++: 5,006 command sequences, 97,359 commands, 302,089 compared fields, 0 differences.**
  Every sequence runs on a fresh engine and a fresh S++ database with the same users, balances and symbol (base and quote scale,
  taker and maker fee). For every command the test compares the result code, the matcher events (trades with maker order, taker order,
  price, size and completion flags, and rejected remainders), and the base and quote balance of every user; at the end of a
  sequence it compares the open orders (user, id, side, price, size, filled, reserve price) and the fees collected.
  Result codes seen: SUCCESS 63,999, MATCHING_UNKNOWN_ORDER_ID 23,181, RISK_NSF 8,847, MATCHING_REDUCE_FAILED_WRONG_SIZE 707,
  MATCHING_MOVE_FAILED_PRICE_OVER_RISK_LIMIT 611, RISK_ASK_PRICE_LOWER_THAN_FEE 14. The sequence families are random mixes of GTC, IOC,
  FOK and FOK_BUDGET orders with cancel, reduce and move; deep books that are swept; risk edges (poor users, bad reserve price,
  size 0, zero or negative price, ask below the fee); and six hand-written cases (price-time priority, FOK all or nothing, FOK_BUDGET,
  IOC with move, move and reduce rejections, NSF). See [`evidence/grid-difftest.txt`](evidence/grid-difftest.txt) and
  [`evidence/smoke-difftest.txt`](evidence/smoke-difftest.txt) (206 sequences, 3,835 commands).
* **Mutants: 9 of 9 caught** on the 206-sequence smoke set ([`evidence/mutants.txt`](evidence/mutants.txt), `tools/mutants.sh`): maker price,
  time priority, fee sides, FOK partial fill, FOK_BUDGET limit, no release of an IOC remainder, no NSF check, cancel refund short by one,
  moved order keeping its priority.

The comparison covers the generated sequences. It is evidence, not a proof of equivalence. No performance number is published here.

## Lines of code

One layout-neutral rule for both sides ([`tools/loc.py`](tools/loc.py), the same rule as the other demos): code lines only (no blank or
comment lines, no imports), split into declarations and logic; a wrapped statement counts as one line and lines holding only
delimiters do not count. S++: every service (check, calculate, query, update, scenario) is logic; `Enum`, `Entity`, `Role`, `Contract`
and `const` lines are declarations; APP and PHY are not counted. Original: the ranges in [`tools/loc-slice.txt`](tools/loc-slice.txt).
Details: [`evidence/loc.txt`](evidence/loc.txt).

| Part | Original (Java) decl / logic / total | S++ decl / logic / total |
| --- | --- | --- |
| Order book, risk and settlement slice | 48 / 446 / 494 | 84 / 234 / 318 |

S++ / original: logic 0.52, declarations 1.8, **total 0.64**.

The original side counts only the code that carries the translated behaviour: `OrderBookNaiveImpl` (new order, GTC rest, IOC, FOK,
FOK_BUDGET, cancel, reduce, move), `OrdersBucketNaive` (put, remove, match, reduceSize), `IOrderBook` (`canFill`, `canFillBudget`,
`validateMovePrice`), `OrderBookEventsHelper` (trade, reduce and reject events), the spot handlers of `RiskEngine`
(`placeExchangeOrder`, `reservationFee`, `handleMatcherEventsExchangeBuy/Sell`, `handleMatcherRejectReduceEventExchange`) and
`CoreArithmeticUtils`, plus the value types they use.
The user lookup, suspension and margin code around the risk handlers is not counted, which makes the original side smaller than the
whole engine. S++ declarations are higher than the original's because S++ declares its own entities, roles, contracts and the
request and report shapes.

## Design

The S++ follows the exchange shape of the S++ Exchange demo, on the plain runtime.

* **Order entry** (`placeOrder`) checks risk and writes the order straight into the order table. The two books are one table read by
  side (`asks` ascending, `bids` descending by price, then by arrival number), so entry takes no lock on the books.
* **Closing the books** (`closeBooks`): S++ computes first, then runs the transaction. The calculate `matchBooks` decides the round on the
  orders it read, before the transaction. FOK and FOK_BUDGET orders that cannot fill die first (a
  precheck walks the opposite book); then each ask from the lowest price meets the bids from the highest price while they cross; the older
  order of a pair is the maker and sets the price. Inside the transaction the quantum update `settleBooks` holds only the transfers of the
  fills it was given, and `closeOrders` writes the order states. A cancel, reduce or move that lands between the match and the
  transaction makes the round fail (bounds or a revision conflict); it rolls back and is matched again
  ([`tools/runner/XRollback.java`](tools/runner/XRollback.java), [`evidence/rollback.txt`](evidence/rollback.txt)). Whatever is left of an IOC or FOK order is released at the end of the round.
* **Value** is quantum: each order has a `hold` (quote for a bid, base for an ask) funded from the user's balance. A fill moves value as
  transfers: bid hold to the ask's receive balance, fees to the market, ask hold to the bid's receive balance, and for a GTC bid the price
  improvement back to the bidder. Several legs are several transfers. Cancel, reduce and move release or move the hold with transfers;
  nothing is undone by a log.
* **Risk** (`checkRisk`): size and price, reserve price (a bid reserves at least its price; a FOK_BUDGET bid reserves exactly its budget),
  an ask must cover its fee, and the hold must fit the balance. Every failure is `RISK_NSF`, as in the original; moving an ask below the fee is `RISK_ASK_PRICE_LOWER_THAN_FEE`.

## Scope

In scope: one CURRENCY_EXCHANGE_PAIR symbol; GTC, IOC, FOK and FOK_BUDGET orders; cancel, reduce and move; taker and maker fees; holds,
release and settlement.

Out of scope: IOC_BUDGET, margin and futures symbols, order expiry, self-trade protection modes, duplicate order ids, per-order fee
overrides, overflow handling, user and symbol management, snapshots and the disruptor pipeline, and the original's performance
characteristics.

Known simplifications: user and order ids are `long` (the original uses 128-bit ids); the arrival number `seq` is supplied by the
front end, like the acceptance number in the S++ Exchange demo; the oracle runs one command at a time and waits for its result.

## Running

```
tools/fetch-upstream.sh            # clone and build exchange-core at the pinned commit (JDK 25, Maven)
tools/build-oracle.sh
tools/gen-cases.py 5000 grid       # or use the stored cases/*.gz
tools/run-oracle.sh cases/grid.txt expected/grid.jsonl
tools/build-spp.sh                 # S++ Basic CLI jar, see tools/env.sh
tools/run-spp.sh cases/grid.jsonl out.jsonl
python3 tools/difftest.py expected/grid.jsonl out.jsonl
tools/mutants.sh
```
