# Formance Ledger on S++

[Formance Ledger](https://github.com/formancehq/ledger) (Go, MIT) is a programmable double-entry ledger. A transaction is a
[Numscript](https://github.com/formancehq/numscript) program: it pulls an amount from source accounts (overdraft limits, ordered
sources, caps, split allotments) and sends it to destinations. The ledger turns the result into postings and keeps input and
output volumes per account and asset. This directory holds that module rewritten in S++, checked against the original ledger
server, and shows how ledger balances map onto S++ quantum conservation.

| What | Where |
| --- | --- |
| Numscript posting engine (the semantics of the interpreter) | [`spp/ledger.spp`](spp/ledger.spp) |
| Posting service: postings as quantum transfers, journal, metadata, aggregate queries | [`session/src/ledger-postings.spp`](session/src/ledger-postings.spp) |
| APP and PHY declarations, aggregate SQL (MyBatis mapper) | [`session/src/`](session/src/) |
| Earlier stand-alone settlement layer, used for the bounds tests | [`quantum/src/`](quantum/src/) |
| Oracle driver for the original Numscript interpreter | [`oracle/driver/main.go`](oracle/driver/main.go) |
| Front end of the session test (calls generated scenarios only) | [`session/runner/SessionRunner.java`](session/runner/SessionRunner.java) |
| Case generators, oracle clients, adapters, comparison and LOC tools | [`tools/`](tools/) |
| Cases and recorded oracle outputs (gzip) | [`cases/`](cases/), [`expected/`](expected/) |
| Results | [`evidence/`](evidence/) |

No Formance source is stored here. `tools/fetch-upstream.sh` downloads the pinned versions: ledger commit
`100aca4c69f7250111f37fdd87d9309515ed95ea` (v3, December 6, 2026) and numscript v0.1.3, the version that ledger commit pins.
Both are MIT. See [`NOTICE`](NOTICE) and [`licenses/`](licenses/).

## Results

* **Original ledger server against S++: 600 ledger sessions, 11,952 transactions, 0 differences.** 6,323 transactions
  commit with 12,613 postings; 5,629 fail (4,323 insufficient funds, 449 invalid allotments, 648 empty transactions,
  209 duplicate `remaining`). 35,521 comparison points in all.
  Each session is a fresh ledger. It is funded from `@world` and then runs 8 to 20 random Numscript transactions on the
  balances it has built up: source trees with bounded and unbounded overdraft, ordered sources, `max` caps, allotments with
  fractions, percentages and `remaining`, destination trees with `kept`, several `send` statements in one script. Transactions
  carry transaction metadata and account metadata. The same sessions run on the original Ledger v3 server (single node,
  HTTP API) and through the generated S++ service. Compared: whether each transaction commits, its error class
  (insufficient funds with amount and balance, invalid allotment, duplicate `remaining`, empty transaction), its id and every
  posting; after the session, the input, output and balance of every account and asset, aggregate volumes (all accounts, by
  address prefix, by account metadata), volumes grouped by prefix, and transaction ids by transaction metadata.
  See [`evidence/sessions.txt`](evidence/sessions.txt) and [`evidence/sessions-b.txt`](evidence/sessions-b.txt).
* **Quantum store against the journal:** on the S++ side the balance of every position read back from the quantum store
  equals input minus output from the journal, and every asset sums to zero over all accounts, `world` included.
* **Numscript engine against the original interpreter, 7,620 cases, 90,156 fields, 0 differences**
  ([`evidence/grid-difftest.txt`](evidence/grid-difftest.txt)), with mutants caught.
* **Mutants are caught by the session test:** journal without self postings (330 differing fields in 100 sessions),
  overdraft ignored in the settlement floor (799, 85 transactions rejected by the quantum bounds), metadata filter that
  ignores the value (180), prefix grouping that keeps unmatched accounts (100). See
  [`evidence/mutants.txt`](evidence/mutants.txt).
* **Bounds:** a set of postings that would take an account below its floor is rejected as a whole and the journal stays
  empty, also when only the last of three transfers violates it ([`evidence/quantum-settlement.txt`](evidence/quantum-settlement.txt)).

The comparison covers the generated cases. It is evidence, not a proof of equivalence.

## Lines of code

Counted as code lines (not blank, not comment-only) with [`tools/loc`](tools/loc/main.go) for Go and
[`tools/spploc.py`](tools/spploc.py) for S++.

| Part | Original (Go) | S++ |
| --- | --- | --- |
| Numscript posting semantics | 529 (numscript v0.1.3: 8 functions of `interpreter.go`, 344; 15 functions of `funds/funds.go`, 185) | 514 (`spp/ledger.spp`: 88 declarations, 426 logic) |
| Posting service: transfers, journal, volumes, metadata, aggregates, validation | Ledger v3 spreads this over `processor_posting.go`, `processor_volumes.go`, `processor_transaction.go`, `processor_metadata.go` and `query/aggregate.go`, 997 lines in all, which also cover colours, asset precision and typed metadata | 246 (`session/src/ledger-postings.spp`: 85 declarations, 161 logic) |

The engine is about one to one. Numscript is a small language and its interpreter walks the program tree recursively.
S++ has no recursion, so the walk is written as an explicit state machine over flat node rows. The posting service is where
S++ is short. Conservation, bounds and atomicity of several postings are the quantum update and its `bounds` clause, and
the aggregate read side is four query declarations whose SQL lives in the APP mapper.

## How the ledger maps onto S++ quantum conservation

| Formance Ledger | S++ |
| --- | --- |
| Balance of an account in an asset = input − output | `quantum BigDecimal balance` of the position (ledger, address, asset) |
| A posting `source → destination : amount` | One transfer `payer.balance -> payee.balance : amount` |
| Several postings of one transaction, all or nothing | Several transfers in one `quantum update`, one transaction |
| `@world` may go negative without limit | `world` takes the `Reserve` role, bounds `[null, null]` |
| Numscript overdraft (`allowing overdraft up to`, `unbounded`) | The amount is decided in the calculation. `bounds { ordinaries.balance: [settlement.floor, null]; }` is a safety net that rejects the whole update |
| Volumes and aggregates | The journal (`Entry`) plus S++ `query` services mapped to SQL in the APP layer |
| Self posting `a → a` | Journaled (it counts in both volumes) but no transfer: it moves nothing |

The calculations never move value. Only `settleLegs`, a quantum update, contains `->`. The same quantum update is what a
deployment routes to a central quantum store (QService, S++ Enterprise). This demo runs it on the local H2 quantum store only.

The scenario `postTransaction` does in S++ what the ledger does when it creates a transaction:

1. `validateProgram` rejects an allotment with two `remaining` items (the ledger's compile check).
2. `accountVolumes` and `loadBalances` read the current balances of the accounts the program mentions.
3. `settlementFloor` and `executeProgram` run the program. Insufficient funds and invalid allotments end here and nothing is written.
4. `journalPostings` turns postings into journal rows and transfers. `requirePostings` rejects an empty transaction.
5. One transaction opens new positions, writes the journal, transaction metadata and account metadata, and runs the
   transfers under their bounds.

## Scope

In scope: literal monetary `send` statements; sources (account, bounded and unbounded overdraft, ordered, `max`, allotments
with fractions, percentages and `remaining`, nested); destinations (account, `kept`, allotments, ordered with `max` and
`remaining`, nested); several statements per script; `@world`; transaction and account metadata given with the request;
volumes, aggregates by prefix and by metadata, grouping by prefixes, transactions by metadata.

Out of scope: the Numscript parser (the S++ side reads the original parser's output), variables and functions, send-all
`[A *]`, `oneof`, colours, asset scaling, `save`, metadata statements inside Numscript, reverts, references and idempotency
keys, account types, typed metadata, precision merging, point-in-time queries, and the ledger's storage, Raft and HTTP layers.

Known simplifications:

* The settlement floor is one value per transaction: the lowest balance the program allows any ordinary account to reach. A
  per-account floor needs a floor field on the account. Per-member bounds are expressible in Basic since 51b9e37.
* `postTransaction` declares 14 participants, above the compiler's advisory limit of 8 (a warning, not an error).
* Balances are read before the transaction that writes. The bounds protect the stores if another writer runs in between;
  this demo runs one writer.

No performance figures are published for this demo. The test runs on H2 in memory with one writer and measures behaviour only.

## Running it

Needs Go 1.27, Python 3.9 or newer, JDK 25, a Basic CLI jar and its dependency cache.

```bash
export JAVA_HOME=/path/to/jdk-25 BASIC_CLI_JAR=/path/to/spp-basic-cli.jar SDK_M2=/path/to/m2
gunzip -k cases/*.gz expected/*.gz

# original ledger server -> expected/sessions.jsonl (already recorded; to re-record)
tools/ledger-server.sh build && tools/ledger-server.sh start
python3 tools/gen-sessions.py 300 && NAME=sessions python3 tools/oracle-sessions.py

# S++ side and comparison
tools/run-sessions.sh sessions
tools/mutants-session.sh

# engine against the original interpreter
tools/build-oracle.sh && tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl
tools/build-spp.sh && python3 tools/ledger_cases.py grid && tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl

# settlement layer and bounds tests
tools/build-spp.sh && tools/run-quantum.sh grid
```

The results in `evidence/` were produced on December 10, 2026 with the Basic CLI at commit f654187 (main 8001bd6 plus
performance fixes), on Linux x86-64.
