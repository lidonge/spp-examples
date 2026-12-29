# Formance Ledger on S++

<!-- facts:begin (generated from demos/facts.json by tools/demo_facts.py; do not edit) -->

**S++ at a glance**

| | |
| --- | --- |
| Original | Formance Ledger and Numscript, Go, MIT. 571 lines in scope (layout-neutral). |
| S++ lines | 285 effective lines: 103 declarations, 182 logic. S++ is 0.50 of the original. Counted by one layout-neutral rule on both sides (tools/loc.py): code lines only, no blanks, comments or imports, a wrapped statement counts once. |
| Equivalence | 600 ledger sessions (11,952 transactions) and 7,620 Numscript cases, 0 differences against the original Go. |
| Performance | PostgreSQL throughput has not been published for this example. |
| Deployment | S++ Community supports single-process execution. Enterprise adds distributed routing and transaction coordination (built on open-source Seata and DTM), with sagas and TCC settlement. Supported operations can use QService hosted push groups. Deployment options depend on the example and target. See the recorded runs for tested configurations. |
| Advantages | Conserved value is guaranteed by the language: a quantum transfer cannot create or lose value. Concise: 0.50 of the original size, with the equivalence evidence above. |

<!-- facts:end -->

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
  ([`evidence/grid-difftest.txt`](evidence/grid-difftest.txt)).
* **Mutants: 15 of 15 caught.** Engine (`tools/mutants-engine.sh`, all 7,620 grid cases, 11 mutants): overdraft ignored,
  world limited by its balance, `max` cap ignored, destination clause `max` ignored, zero clause not skipped, short
  allotment item not failed, allotment summing below 1 accepted, duplicate `remaining` accepted, rounding remainder not
  handed out, postings of one drain not merged, `kept` making a posting; each changes 210 to 40,955 fields.
  Session (`tools/mutants-session.sh`, first 100 sessions, 4 mutants): journal without self postings (330 differing
  fields), overdraft ignored in the settlement floor (656, 64 transactions rejected by the quantum bounds), metadata
  filter that ignores the value (180), prefix grouping that keeps unmatched accounts (100). See [`evidence/mutants.txt`](evidence/mutants.txt).
* **Bounds:** a set of postings that would take an account below its floor is rejected as a whole and the journal stays
  empty, also when only the last of three transfers violates it ([`evidence/quantum-settlement.txt`](evidence/quantum-settlement.txt)).

The comparison covers the generated cases. It is evidence, not a proof of equivalence.

## Lines of code

One layout-neutral rule for both sides ([`tools/loc.py`](tools/loc.py)): code lines only (no blank or comment lines, no imports), split into
declarations and logic. Blank and comment lines, imports and lines that hold only delimiters (`{`, `}`, `)`, `];`, `});`, Ruby `end`) are not counted, and a statement or declaration wrapped over several lines counts as one line, so line breaks and brace placement do not change the numbers. The rule is written at the top of [`tools/loc.py`](tools/loc.py). S++: every service (check, calculate, query, update, scenario) is logic, `Enum`, `Entity`, `Role`,
`Contract`, `const` and `domain` lines are declarations; APP and PHY files are not counted. Original: the ranges listed in
[`tools/loc-slice.txt`](tools/loc-slice.txt), with the AST, funds and error types the S++ declares as declarations and the
functions carrying the translated behaviour as logic. Behaviour not translated (colours, scaling, `oneof`, send-all,
references, typed metadata, overflow checks, Raft, storage, HTTP) is not listed. Details: [`evidence/loc.txt`](evidence/loc.txt).

| Part | Original (Go) decl / logic / total | S++ decl / logic / total |
| --- | --- | --- |
| Numscript posting engine | 118 / 309 / 427 (numscript v0.1.3 `interpreter.go`, `funds/funds.go`, AST and error types) | 47 / 95 / 142 (`spp/ledger.spp`) |
| Posting service: compile check, transaction, journal, volumes, metadata | 11 / 133 / 144 (numscript `analysis/check.go`, ledger v3 `processor_transaction*.go`, `processor_posting.go`) | 56 / 87 / 143 (`session/src/ledger-postings.spp`) |
| **Total** | **129 / 442 / 571** | **103 / 182 / 285** |

S++ / original: logic 0.41, declarations 0.80, total 0.50. (The earlier physical-line count gave 0.41 / 0.70 / 0.47.) Before the 2026-12-10 rewrite the same S++ was longer than the original; the engine then kept a copy of the current node in 25 scratch fields and
walked it with index bookkeeping. Now it reads and updates nodes in place through filters (`nodes[parent == node.nodeNo && rank == 0].first`).

Where S++ is still longer than it should be:

* The posting service has more declarations than the Go slice (56 against 11): it declares its own entities, roles and the
  read-side filters and rows, while the Go side uses generated protobuf types that are not counted. Its read side
  (`query/aggregate.go` in the ledger) is left out of both columns: in S++ it is four query declarations (counted) plus
  SQL in the APP mapper (not counted).
* S++ has no recursion, so the tree walk of `tryTakingUpTo` and `sendTo` is one explicit loop (`walk`); calculations
  cannot pass a node to another calculation, so `pull`, `drain` and `allot` look it up again; and an empty quantum update
  is an error, so `postTransaction` repeats its transaction block for transactions with self postings only. These are
  language gaps, reported to the language owner.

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
deployment routes settlement to QService (S++ Enterprise). This demo runs it on the local H2 quantum store only.

The scenario `postTransaction` does in S++ what the ledger does when it creates a transaction:

1. `validateProgram` rejects an allotment with two `remaining` items (the ledger's compile check).
2. `accountVolumes` and `loadBalances` read the current balances of the accounts the program mentions.
3. `settlementFloor` and `executeProgram` run the program. Insufficient funds and invalid allotments end here and nothing is written.
4. `requirePostings` rejects an empty transaction. `journalPostings` turns postings into journal rows and transfers and
   lists the positions they touch.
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

Use the same Community CLI jar for the engine, session and settlement layers. The comparison uses JDK 25, Python 3.9 or later, Bash, gzip and a Maven cache with the dependencies in [build-spp.sh](tools/build-spp.sh), including MyBatis 3.5.15.

### Replay recorded results

Run these commands from this directory on a clean checkout. The engine and settlement checks read the recorded grid. The sessions also use the original Numscript parser. Building it requires Go 1.27+, curl, tar, unzip and network access for the pinned sources and Go dependencies. No running ledger server is needed for replay.

```bash
export JAVA_HOME="/path/to/jdk-25"
export PATH="$JAVA_HOME/bin:$PATH"
export BASIC_CLI_JAR="/path/to/spp-basic-cli.jar"
export SDK_M2="/path/to/m2"
gunzip -k cases/*.gz expected/*.gz

tools/build-spp.sh && python3 tools/ledger_cases.py grid &&
  tools/difftest.py --cases .scratch/cases.jsonl --expected .scratch/expected.jsonl &&
  tools/run-quantum.sh grid

# Each file covers 300 sessions.
tools/build-oracle.sh &&
  tools/run-sessions.sh sessions &&
  tools/run-sessions.sh sessions-b
```

### Optional checks and new recordings

After replay, run `tools/mutants-engine.sh` and `tools/mutants-session.sh` for the mutation checks. Load the upstream paths into the current shell before counting lines.

```bash
source tools/env.sh
python3 tools/loc.py "$UPSTREAM_DIR" < tools/loc-slice.txt
python3 tools/loc.py --spp spp/ledger.spp session/src/ledger-postings.spp
```

Re-recording replaces unpacked expected results. To record the grid again, run `tools/run-oracle.sh cases/grid.jsonl expected/grid.jsonl`. To record sessions, use a dedicated `FM_WORK` directory. **Starting the ledger deletes its previous WAL and data in that directory.** The server uses ports 17777, 18888 and 19000. If you change `FM_HTTP`, pass the matching base URL to the recorder as shown.

```bash
export FM_WORK="$PWD/.scratch/ledger-oracle"
export FM_HTTP=19000
tools/ledger-server.sh build && tools/ledger-server.sh start && (
  trap 'tools/ledger-server.sh stop' EXIT
  NAME=sessions python3 tools/oracle-sessions.py "http://127.0.0.1:$FM_HTTP" &&
  NAME=sessions-b python3 tools/oracle-sessions.py "http://127.0.0.1:$FM_HTTP"
)
```

The results in `evidence/` were produced on December 10, 2026 with the Basic CLI at commit f654187 (main 8001bd6 plus
performance fixes), on Linux x86-64.
