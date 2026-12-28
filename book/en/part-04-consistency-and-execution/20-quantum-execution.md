# Chapter 20 — Quantum Transfers, Bounds and Settlement Execution

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Balances and stock change under heavy competition. "There was enough when I looked" is not enough: the check must hold at the moment the value actually moves. Quantum properties and quantum services make this explicit. This chapter covers how a transfer is written, how its limits (bounds) are checked, what one command means, and how the execution mode determines where transfers settle.

## Quantum Properties and Transfers

A *quantum property* is a stored amount that can change only by moving value from one position to another, such as a wallet balance or a stock count. Petstore declares the buyer's `wallet` as quantum (Chapter 18) and defines wallet funding:

```spp
quantum update transferWalletFunds(
    Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

The arrow moves one amount from the first position to the second. Whatever leaves one position arrives at the other, so the total is *conserved*. The compiler checks that both ends of a transfer belong to the service's conserved group. It does not compare currency or physical units, so keeping different dimensions apart is a modelling responsibility.

- The amount is evaluated once. A negative or null amount is rejected, and zero has no effect.
- The compiler rejects `=`, `+=` or any other direct change of a quantum field. A transfer is the only way to change one.
- Two roles of one entity can move the same attribute between different rows. Writing the same endpoint on both sides is an error. Two different endpoints that resolve to the same stored position at run time are rejected as well, with `QUANTUM_SELF_TRANSFER`, even for a zero amount.
- Several transfers in one service are several movements, each with its own amount. There is no multi-leg syntax: a payment with a fee is two lines.

The service states the relationship: *from where, to where, how much*. It says nothing about limits. Limits are given per call, as bounds (below), so one transfer service can serve wallets with different limits.

## One Update Is One Command

A `quantum update` is executed as one command. Every read inside it sees the positions as they were when the command started, whatever the order of the statements, so an earlier transfer of the same update does not change what a later statement reads. The legs net as one group:

```spp
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.cash -> origin.hold : transfer.held;
}
```

With `transfer.amount` equal to 10 and `transfer.held` equal to 30, `dest.cash` gains 10 and loses 30 in the same command, and its bound is checked once, on the net change of -20. An amount never reads a balance that the same update transfers (see Amounts That Depend on a Balance below). To use the result of a transfer, read it after the update, in the scenario or in a later update.

A transfer that sits in a branch the command does not take (`if (transfer.more > 0) { origin.cash -> extra.cash : transfer.more; }` with `more` equal to 0) is skipped as a whole, so only the players of the transfers that execute need an identity. In the example the third participant may be left unidentified when `more` is 0, and the same holds on the native runtime, the Spring target and the TypeScript target. Likewise, on the native runtime and the Spring target, when a position's key has several parts and the parts are not all known yet, the key names no row until the transfer that uses it executes; a skipped transfer therefore never looks the row up. The TypeScript target does not yet accept a role player whose key has several parts.

## Exchanging One Asset for Another

An exchange of two assets, such as a foreign-exchange deal or an exchange order, is two transfers, each within one asset. Conservation is checked per asset. The customer buys 100 EUR at 1.10: 110 USD go to the bank's USD position and 100 EUR come from the bank's EUR position. The amounts are computed before the transaction, because a calculate may not run before a quantum update inside it.

```spp
quantum update exchange(CustomerUsd, BankUsd, BankEur, CustomerEur, Deal) {
    customerUsd.balance -> bankUsd.balance : deal.usd;
    bankEur.balance -> customerEur.balance : deal.eur;
}
```

Both transfers are one command, so both happen or neither does. No transfer leaves one asset and arrives in another, and the rate does not appear in the quantum update. The debited positions take their limits in the scenario's `bounds` block, as for any transfer.

## Three Exchange Patterns

Before writing quantum fields, decide which exchange pattern a scenario follows. The pattern fixes the shape of the transfers.

**Free transfer.** One position gives to another, and nothing comes back in the same transaction: a top-up, a payment, a repayment. The points to settle are the bound (a lower bound of 0 forbids overdraft), the counterparty position, and the reversal, which is the opposite transfer.

```spp
quantum update payOrderFunds(Buyer, Merchant, Payment) {
    buyer.wallet -> merchant.cash : payment.amount;
}
```

**Matching (exchange).** Every purchase, sale or swap is two transfers in two different quantities, settled in one transaction: each side gives one asset and receives the other. The legs succeed or fail together. The price and both quantities are computed before the transaction, and a fee belongs in the same transaction, as a further transfer.

```spp
quantum update settleFill(Buyer, Seller, Fill) {
    buyer.cash -> seller.cash : fill.cashAmount;
    seller.units -> buyer.units : fill.unitAmount;
}
```

**In between: pre-hold.** One side first moves a quantity into a reserved (held) position and receives a right, then the hold is settled or returned according to what actually happened. It looks like matching, but the counterparty is a right or a service, not the same kind of exchange with another account. A card authorization hold is the typical case: authorization moves `available` to `held`; the final posting moves `held` to the merchant's settlement position for the actual amount and returns the remainder; expiry returns the whole hold.

```spp
quantum update authorize(Card, Authorization) {
    card.available -> card.held : authorization.amount;
}
quantum update capture(Card, Merchant, Posting) {
    card.held -> merchant.settled : posting.actualAmount;
    card.held -> card.available : posting.releasedAmount;
}
```

Keep the hold in its own quantum field. Settlement and release are ordinary transfers, so a timeout is also a transfer. The remainder `releasedAmount` is computed before the transaction, never inside it. A scenario that fits none of the three should state which one it is closest to and how it differs. Whatever the pattern, every position has an explicit counterparty, so each conserved quantity sums to zero.

## Transfers Stay in Quantum Services

The arrow appears only in a `quantum update`. A calculate computes amounts and a check decides admission; neither moves value. The compiler rejects a transfer inside a calculate with `QUANTUM_TRANSFER_IN_CALCULATE`, and a scenario cannot contain one at all. Scenarios only orchestrate: they call the quantum update inside `transaction { }`.

A quantum update may use locals, `if`, bounded `for`-each loops, `break` and `continue`. `while` is not allowed, so every service ends. Control flow may depend on values the update does not itself transfer. An amount or a condition that reads a balance the same update transfers is a compile error (see the next section). A service may create array elements with `new`, add them to a participant array and transfer into them in the same command. Non-quantum outputs, such as a match report, are ordinary participants. The S++ Exchange (rebuilt from the open-source OPEX exchange) order book in Chapter 38 uses these forms: one reconcile round is one quantum update with many transfers.

## Amounts That Depend on a Balance

Sometimes the amount depends on a balance: sweep half of a wallet into savings, or move whatever lies above a reserve. Inside a quantum update, an amount is a parameter or a result computed before the transaction. It does not read a balance that the same update transfers. The transfers of one update are unordered and every read sees the positions as they were when the update started, so such a read has two plausible meanings:

```spp
a -> b : a / 2;
a -> c : a / 2;
```

Read as a snapshot, `c` receives half of the original `a`. Read one transfer after the other, `c` receives a quarter. S++ does not choose. The compiler rejects the code with `QUANTUM_AMOUNT_READS_POSITION`. The check follows block-local variables too: a local assigned from a transferred balance cannot be used as an amount or in an `if` or loop condition. Reading a position the update does not transfer, or a parameter, is fine.

State the amounts instead. A calculate computes them before `transaction { }` and the scenario passes them in:

```spp
quantum update sweepHalf(Wallet, Savings, Sweep) {
    wallet.cash -> savings.cash : sweep.amount;
}
```

Here `sweep.amount` is a calculate result such as `(wallet.cash / 2).roundDown(2)`. The bound on `wallet.cash` is still checked at commit against the value the position then holds, so a stale amount that would overdraw the wallet is rejected and nothing moves. The compiler property `spp.rule.QUANTUM_AMOUNT_READS_POSITION=warning` turns the error into a warning while existing code is migrated.

An amount may use exact decimal arithmetic, the rounding methods, `min`, `max`, the numeric properties, comparisons and a conditional `c ? x : y`. Its operands are request values, prepared results and facts of positions the update does not transfer. Anything else, such as text, an enum or a call of a calculate service, is the compile error `SPP_QUANTUM_AMOUNT_UNSUPPORTED`. At run time a negative amount is rejected with `QUANTUM_TRANSFER_INVALID_AMOUNT`. An amount with more decimals than the position stores is rejected with `QUANTUM_AMOUNT_SCALE`, so write the rounding explicitly, as above. A rejection fails the whole command.

### Prefab functions for longer rules

A rule that is too long for one amount, such as a fee with a minimum, is declared once as a *prefab function*, a pure function in SPP:

```spp
prefab decimal(18,2) feeWithMinimum(decimal amount, decimal rate, decimal minimum) {
    return max((amount * rate).roundHalfUp(2), minimum);
}

quantum update payWithFee(Origin, Dest, Bank, Payment) {
    origin.cash -> dest.cash : payment.amount;
    origin.cash -> bank.cash : feeWithMinimum(payment.amount, payment.rate, payment.minimum);
}
```

A payment of 1,000.00 at a rate of 0.002 with a minimum of 5.00 computes a fee of 2.00 and is charged the minimum, 5.00. A payment of 10,000.00 is charged 20.00.

The compiler holds a prefab to strict rules. The body is one `return`. It reads only its parameters: no field, constant or other function. Parameters and result are numeric. A prefab can be called only in a transfer amount or to initialize a numeric local. Reference data, such as the limits of a tier table, is passed in as arguments.

Each version of a prefab is identified by a hash of its text. QService must have it deployed before use (`spp-basic prefab deploy`). Both stores refuse a call of a name they do not know (`QUANTUM_FUNCTION_UNKNOWN`) and a call of another version (`QUANTUM_FUNCTION_HASH_MISMATCH`). A prefab is business logic, so it is declared in SPP; APP and PHY only deliver it to the store.

## Bounds: Limits Stated at the Call

A *bound* is the allowed range of a position after the command, written `[lower, upper]`. `null` means "no limit on this side". The scenario writes the bounds where it calls the quantum update. Petstore's wallet funding:

```spp
transaction {
    transferWalletFunds bounds {
        settlementAccount.balance: [null, null];
        buyer.wallet: [0, null];
    };
}
```

The settlement account is the outside world here and may go negative without limit. The wallet must not end below zero.

Every position that a call can *debit* needs an entry in its `bounds` block, including the elements of a loop. An unlimited debit is written `[null, null]` on purpose; a missing entry is the compile error `SPP_QUANTUM_BOUND_REQUIRED`. Credit-only positions need no entry, but may have one, for example an upper limit.

The same holds for a debit source that is not a plain parameter attribute: an element chosen with `.one` (`slots[code == k].one`) and a longer graph path such as `desk.slot.pieces` or `asks.receive.balance` are debited positions too. The bound names the path from the parameter (`bounds { asks.receive.balance: [0, null]; }`) and applies to the position that path reaches. A bound on a path is enforced at run time like any other: an overdraft through it is rejected with `QUANTUM_BOUND_REJECTED` and nothing moves.

One physical position can be reached by more than one path in a call, for example as two roles of the same entity or as an element of two arrays. Each path may carry its own bounds. The runtime then intersects all the declared limits for that position: the highest lower bound and the lowest upper bound apply. If the net result falls outside the intersection, the command is rejected with `QUANTUM_BOUND_REJECTED`, whichever path declared the limit that failed and whatever the order of the declarations.

Bounds are not declared on the quantum field, because the right limit depends on the business case. A normal wallet may range from 0 to 10,000 US dollars; an account with an overdraft may go down to −500. The scenario reads the limit from wherever the business keeps it, a wallet's own limit fact or the contract of this transaction, and passes it. The claims demo takes its limits from the claim itself:

```spp
transaction {
    reserveFunds bounds {
        claimFunds.available: [0, claimCase.limitMinor];
        claimFunds.reserved: [0, claimCase.reserveMinor];
    };
}
```

A payment needs the source's lower limit; funding needs the destination's upper limit; a transfer between two customers may need both. Adding 300 to a wallet at 9,800 with a maximum of 10,000 violates the range and is rejected.

A limit is a settlement rule. A balance shown on a page is only for display or a first judgement. A bound that is `null` disables the check in that direction; it does not mean "unknown amount" and does not replace an eligibility check, which stays an explicit check.

## Bounds Are Checked at Settlement

Two requests both see a balance of 100, and each pays 80. Both early checks can pass, but at most one payment can settle without going below zero. So the bound is checked when the value actually moves, against the authoritative current value, inside the locked step. The second payment is rejected at that point, however fresh its earlier reading was.

![Figure 20.1 — Both early checks pass; the bound decides at settlement](../figures/part-04-consistency-and-execution/20-bound-at-settlement.svg)

*Figure 20.1 — Both early checks pass; the bound decides at settlement.*

The check uses the *net* change of the whole command. For each bounded position q, let x(q) be its authoritative value and Δ(q) the sum of incoming amounts minus outgoing amounts in the command. The command is admitted only if L(q) ≤ x(q) + Δ(q) ≤ U(q), leaving out a side that has no limit.

Example: a position at 100 with lower bound 0 sends 150 and receives 80 in one command. Its net change is −70 and its final value is 30, so the command is admitted. The intermediate value −50, which you would see if the legs ran one by one, is not a reason to reject. If any bound fails, the whole command is rejected and no leg is applied.

Separate commands do not share this netting. Two requests are two commands, each admitted on its own against the value it finds. Conservation and all other constraints always apply.

The transaction locks the positions it moves in one consistent order, by attribute and then by position key, so two commands can never wait for each other in a cycle.

## Transfers over a Collection

A delivery slip with several lines moves each line's units between two holders. The quantum update loops over participant collections. Each iteration is one conserved transfer, and the whole slip is all or nothing:

```spp
quantum update moveSlip(Slip, Giving[], Receiving[]) {
    for (SlipLine line : slip.lines) {
        for (Giving source : givings) {
            for (Receiving target : receivings) {
                if (source.kind == line.kind && target.kind == line.kind) {
                    source.pieces -> target.pieces : line.units;
                }
            }
        }
    }
}
```

The two collections can be two roles of one player, or one collection of the player. Each element is a separate position of the player's conserved attribute. A transfer endpoint must be a participant parameter or an element of a loop over a participant collection parameter; anything else fails with `SPP_QUANTUM_LOOP_ENDPOINT`. A position is one object: list it once in its collection, however many lines move it. A key that occurs twice is rejected with `QUANTUM_COLLECTION_IDENTITY_REQUIRED_OR_DUPLICATED`.

The nested loops have a weakness: a line with no matching holder silently moves nothing, and a line that matches two holders moves twice. Naming the two positions with a filter and `.one` is safer:

```spp
quantum update moveSlip(Slip, Giving[], Receiving[]) {
    for (SlipLine line : slip.lines) {
        Giving source = givings[owner == slip.giver && kind == line.kind].one;
        Receiving target = receivings[owner == slip.taker && kind == line.kind].one;
        source.pieces -> target.pieces : line.units;
    }
}
```

`.one` yields exactly one element of the collection parameter, and the local is that element, so it can be a transfer endpoint. A line with no match is `QUANTUM_MATCH_MISSING`; a line with two matches is `QUANTUM_MATCH_AMBIGUOUS`. Either rolls back the whole slip. The filter must cover the whole identity of a position, otherwise the compiler reports `PICK_KEY_INCOMPLETE`; fields that the find which loaded the collection already fixed may be left out. `.first` and `.last` say which of several matches to take. The same expression reads one element in a calculate or check. An empty slip applies no transfer and is rejected.

## Conserve the Real Relationships

A payment decreases the source and increases the destination by the same amount. A reservation moves stock from `available` to `reserved`; shipping moves it from `reserved` to `sold`. Each product is conserved separately: an increase of another product cannot hide a loss of this one.

Money and goods are different dimensions, not one equation. A purchase can still move both in one scenario, as separate conservation groups under one transaction or one recovery plan.

## Settlement Results

After settlement the framework fills the participants with the values of this transaction. They describe this transaction's facts, not a snapshot of the whole system at one instant; later transactions keep changing the values.

Ordinary prepared inputs stay as agreed. Quantum facts belong to quantum execution. Business code must never bypass it to save a changed balance as an ordinary value.

## Automatic Reversal

If a committed transfer has to be undone, for example because a later phase failed (Chapter 19), the runtime applies the opposite deltas to the same positions. It does not restore old balances, so changes made by later transactions are kept. The system owns the identity, the duplicate protection and the technical recovery of the reversal. Chapter 21 explains this with numbers and separates it from a business reversal.

## Where Transfers Are Executed

The PHY profile selects where the same quantum services settle. For distributed deployments, use QService in memory mode or Disk edition. Use TCC when each domain must keep its own database.

|Mode|Who applies the transfers|Idempotency and reversal|
|---|---|---|
|Single process (S++ Community)|Business data and quantum positions share the application database through the standard quantum store|Framework idempotency store|
|QService (memory mode or Disk edition)|A separate conservation executor receives each transaction's transfers as one command|Inside the service: request identity, audit evidence and reversal by negated deltas|
|TCC (S++ Enterprise)|Each domain keeps its own database and runs try, confirm and cancel on its own tables. APP names the reserved columns, the compiler generates the three phases and the open-source DTM server coordinates|DTM sub-transaction barrier in each domain database; reversal as the saga's compensating branch|

![Figure 20.2 — Single-process settlement and two distributed execution modes](../figures/part-04-consistency-and-execution/20-execution-modes.svg)

*Figure 20.2 — Single-process settlement and two distributed execution modes.*

*Idempotency* means that a request sent twice has its effect once; the second attempt gets the first result. *TCC* (try, confirm, cancel) is a distributed-transaction pattern: each participant first reserves the change (try), then makes it final (confirm) or releases it (cancel).

In S++ Community the standard JDBC quantum store keeps a journal of settlements. A retry with the same request key and the same request returns the saved receipt, even when the amount was evaluated inside the lock and the balances have since changed. The store recognizes "the same request" by a versioned SHA-256 fingerprint of the request, taken before any balance is read. If the key is reused with a changed amount expression, operand or bound, the retry is rejected with `IDEMPOTENCY_PAYLOAD_MISMATCH` and nothing is applied. Journal rows written before the fingerprint existed are compared by their deltas. The journal also records the limits each settlement was applied with, and an automatic reversal is checked against them. A journal row written before the limits were recorded cannot be reversed automatically: the reversal returns `BUSINESS_FAILED` with `ORIGINAL_BOUNDS_MISSING` and is left to recovery. A PostgreSQL journal created by an older release needs one `ALTER TABLE` migration (two nullable columns, no backfill) before the new store starts; the steps are in `docs/quantum-journal-postgresql-upgrade.md` of the Basic repository.

Switching mode replaces only the PHY profile (TCC also names its reserved columns in the APP tables). The SPP models and the APP conservation declarations stay the same, and the same tests must agree on every mode. A distributed transaction coordinator, open source where possible, is likewise a PHY choice. S++ Community, the open-source edition, runs an application in one process with the standard central quantum store in the application database. Multi-process deployment and the distributed transaction engines are S++ Enterprise modules. Several application processes can use QService, each with a dedicated space coordinator or through a shared gateway.

With S++ Enterprise, several domains can share one QService. The application binds every domain's quantum store to the same endpoint and namespace. A consumer domain whose quantum roles are all played by other domains declares no store of its own. One transaction then reaches the service as one command, covering every store it touches. Stores bound to a different service are still reported as a distributed transfer, which is not yet supported. Each domain contributes its own quantum definitions to the shared store; an attribute declared by several domains must be declared identically, or deployment fails with `QUANTUM_DEFINITION_CONFLICT`, naming both domains. A play that moves no quantum needs no transaction coordinator in any transaction mode, because the consumer only reads the provider's record. The service enforces call bounds itself, inside the command, so no leg is applied when a bound is violated. The committed value of a position can also be read from the service without a transaction. The client reads the quantum facts of repository objects through that committed read, so a scenario sees its own settled commands. A position is opened, idempotently, once its owner object has committed.

## QService Spaces and Replication

QService keeps the positions in memory, in several copies called *spaces*. Each space runs on its own process, ideally on a separate machine. A *space coordinator* sends every command to all spaces of a set and collects their results.

Why copies? In the memory mode, quantum durability comes from this in-memory replication, not from writing every transaction to disk. A value survives as long as the spaces do not all fail together, so spaces belong in independent failure domains. A read answers only when a majority of spaces hold the same value. A memory-mode space keeps no journal and no file of its own. A deployment with only two machines uses the memory-mapped primary/follower mode instead, which writes every confirmed transaction to disk on both machines (see the three deployment tiers below). A single-node deployment without replicas needs a local durable store. The public exchange demo runs one space in memory mode and resets on restart (Chapter 38).

### Fault tolerance needs two failure domains

A *failure domain* is everything that fails together: a process, a machine, a power supply. What QService guarantees after a crash depends on how the spaces are spread over failure domains, not on how many spaces there are.

|Deployment|After a crash|
|---|---|
|At least two spaces in separate failure domains, which never fail at the same time|An acknowledged command is never lost. The surviving spaces keep serving. The failed space comes back empty and joins block by block (below).|
|One space, or several spaces in one process or on one machine|Conservation still holds: every command is applied completely or not at all, and a restart opens at the latest consistent state. But the most recent acknowledged commands may be lost. This deployment is not fault tolerant.|

Example: three spaces inside the application's process look redundant, but one `kill -9` of that process stops all three. They are one failure domain. Two spaces are enough if they are apart: space A inside the application's process and space B in another process. Space A then runs in the same process as the space coordinator and is called directly. With two spaces, the first result returned decides and the reply still waits for the other; a later result that differs is corrected for that transaction only. When the application process dies, B still holds every acknowledged command, and A rejoins from B when the application restarts. QService's own crash test works the same way: every space runs in its own process, and the test kills them one at a time, never all together.

### Replica Count and Write Capacity

The *ledger core* is the part of the system that applies conserved changes to balances and other positions. QService never partitions that ledger across space groups. All accounts that can transfer value to one another belong to the same group. Each space holds a complete copy of that group’s positions and executes its commands. Adding spaces adds copies and improves fault tolerance. Write throughput grows with the capacity of the machines running those copies.

Scale up with a rolling replacement in a managed space group. Start the new space on a bigger machine and add it with a signed membership change. Wait until its block-by-block join is complete and it is serving. Then remove the old space with a second signed change. Repeat one space at a time while preserving the redundancy required by the deployment tier below. Chapter 27 shows the admin commands. Reads and ordinary writes outside QService can scale out independently.

### Three deployment tiers

Many applications do not need QService at all. The tier depends on how much traffic must settle and what must survive a failure. The business model is the same in all three:

|Tier|What runs|What survives|
|---|---|---|
|S++ Community with PostgreSQL|One application process; quantum transfers settle in the application database through the standard central quantum store|What the database survives: its own commit, replication and backup|
|QService memory mode (S++ Enterprise)|At least three machines, one space each, spread over availability zones where possible|No confirmed transaction is lost unless all spaces fail together. Nothing is written to disk|
|QService memory-mapped primary/follower ×2 (S++ Enterprise)|Two machines, a primary and a follower, each writing a memory-mapped log|No confirmed transaction is lost, even if both machines lose power at the same moment|

Two spaces in separate failure domains already survive the loss of either one (above). The memory tier still asks for three machines, because two machines can fail together, and in-memory spaces that fail together lose everything. A third space still holds a copy while a failed one is being replaced. A deployment with only two machines uses the memory-mapped mode, where the disk is the backstop.

**The memory-mapped primary/follower mode.** It is the primary-space scheme described below, with a disk under each space. The primary decides and ships the decided transfer groups to the follower, which applies them and never decides on its own. Both machines append every round to a memory-mapped log file. Rounds are flushed in small batches (group commit): a batch closes after a short window, 1 millisecond by default, or when it is full, and is then flushed to disk on both machines. A transaction is answered as success only after the flush that covers it has completed on the primary and the follower has confirmed its own. Every confirmed transaction is therefore on two disks, and even a simultaneous power loss on both machines loses none, provided each disk completes the flushes it reports. There is no option to reply before the flush.

- If the follower is unavailable, the primary cannot confirm. New transactions are answered "in doubt", and an alert reports that only one copy exists. The caller retries with the same request key once the follower has caught up; the retry returns the first result and never applies twice.
- On restart each machine checks the chain of digests over its own log, then the two compare and copy only the missing records. A damaged flushed region or two different histories stop the recovery instead of guessing.
- Every success reply waits for a flush on both machines. Throughput grows with concurrency as more transactions share each flush.
- This tier suits small and mid-size companies: two ordinary machines and durable replies.

**Running on Kubernetes (guidance).** This is deployment guidance, not a packaged chart in this release. Run the spaces as a StatefulSet with pod anti-affinity, so no two spaces share a node and, where possible, a zone. Allow only one disruption at a time. Mark a space ready only after it has caught up: a space that is still joining takes no traffic and does not count as a confirmation. Kubernetes only restarts processes; it does not choose the primary. QService decides that from its own membership table and generation, so a process that Kubernetes believes dead but that is still running is fenced by QService, not trusted.

### What a space does, and what it does not do

A space does three things with each command: it checks the bounds, applies the transfers and returns its result. Everything else is left out on purpose:

- **No sequencer.** Commands are not put into one global order before they reach the spaces. Each space applies them as they arrive and changes each position with an atomic compare-and-set. Two spaces can therefore apply two commands on the same account in different orders. Additions commute, so both spaces end with the same balance. Only a bound decision can come out differently, and that is corrected afterwards (below).
- **No disk in the memory mode.** A space keeps its positions in memory and writes no journal and no file. Durability comes from the other spaces, so no transaction waits for a disk. The memory-mapped primary/follower mode (above) is the one mode that writes to disk, and it pays for that in latency.
- **No vote.** Spaces do not talk to each other. The space coordinator compares their results.
- **No reservation.** A space has no reserve, freeze or escrow state. Reserving a change and confirming it later is the TCC pattern, which belongs to a transaction coordinator such as Seata or DTM.

Three kinds of record are kept, each in one place:

|Who|What it records|What for|
|---|---|---|
|Space|Nothing durable; in memory, a short window of recent results|Answering a resent command without applying it twice|
|Space coordinator|The technical log: each command's identity and result|Answering retries and recovering after a restart (below)|
|Application|The business log: receipts, movements and audit records, written by APP as business data|People, audits and business queries|

Take a wallet payment. The application stores the payment receipt in its own table. The space coordinator logs that the command with this identity was applied. The spaces hold only the new balances. The space coordinator log is a technical record of commands; the business history is what the application writes.

### Arbitration modes

Only the arbitration step, the choice of which result counts, differs between the two modes.

![Figure 20.3 — Vote mode: spaces check and apply, the space coordinator votes](../figures/part-04-consistency-and-execution/20-vote-mode.svg)

*Figure 20.3 — Vote mode: spaces check and apply, the space coordinator votes.*

![Figure 20.4 — Primary-space mode for order books: space A decides, the others apply its transfer groups](../figures/part-04-consistency-and-execution/20-primary-space.svg)

*Figure 20.4 — Primary-space mode for order books: space A decides, the others apply its transfer groups.*

|Mode|Which result wins|A space that differs|Used for|
|---|---|---|---|
|Vote mode|A majority vote. With two spaces, the first result wins|Corrected as a whole transfer group: reversed or redone in that space to match the authoritative result (below)|Quantum services in general, including push groups other than order books|
|Primary-space mode|The primary space, called space A; there is no vote|Does not arise: the others apply what space A decided|Order books (order entry and matching), where spaces would often conflict|

**When the caller gets a reply.** In vote mode, the space coordinator waits for each live space to return for the command, up to the dispatch timeout. With two spaces, the first returned result decides the outcome and the space coordinator still waits for the other return or its timeout. A space that times out sits out that command. A disagreement can add a correction round before the space coordinator replies.

**What the vote compares.** For every leg of a command, the vote compares its outcome in each space: applied, or refused by a bound. It does not compare the balances after the transfer, because those can differ legitimately. With several callers at once, each space applies the commands in its own order. Example: a wallet holds 100, and payment P takes 30 while payment Q takes 10. Space S1 applies P first and reports 70 after P. Space S2 applies Q first and reports 60 after P. Both applied P, so they agree, and both end at 60. The caller gets the balance reported by the winning space.

**Vote mode example.** Three spaces S1, S2 and S3 execute "pay 30 from a wallet". S1 and S2 apply it; S3 refuses it on its bound. The majority outcome is "applied", so S3 is the minority. The space coordinator corrects this one transaction in S3, as described next. Nothing else is copied.

**Correcting a minority: redo or reverse the whole group.** A minority space is never repaired by copying a whole space. With no sequencer, a difference comes from order, not from damage, and the fix is by whole transfer groups. Example: wallet W holds 100 with a lower bound of 0, and T1 pays 80 while T2 pays 50.

|Space|Order|T1|T2|W after both|
|---|---|---|---|---|
|S1, S2|T1, then T2|applied|refused (20 − 50 < 0)|20|
|S3|T2, then T1|refused (50 − 80 < 0)|applied|50|

The balance depends only on which groups were applied, not on their order. So S3 reverses the group of T2 and redoes the group of T1, in any order and with no bound checks in between. It ends with the same set as the majority, hence the same value, and that value is within the bounds because the majority reached it through legal steps. Every quantum value travels with its authoritative result; a position that does not match stays locked until a later result matches. A space that still differs shows a program defect and raises an alert.

**Why the reply waits.** A majority per transaction alone is unsafe. Wallet X holds 2 with a lower bound of 0, and three transactions each take 1. Each of three spaces happens to refuse a different one, so every transaction is applied by a majority and all three would succeed, yet X would reach -1. No space produced that set. So when spaces disagree, the reply waits for the correction, and if the corrected final state would break a bound, the transaction is rejected and decided again by dependency voting. When every space agrees, the initial dispatch completes the reply path.

**Why a primary for order books.** When many orders arrive at the same moment, two spaces that match them on their own could take them in a different order and produce different fills. Both results would be valid, and a vote would only show that they disagree. So for an order book one space decides and the others follow. Space A matches the orders and returns, with each round, the transfer groups it decided. The others apply them as they are and do not match, so corrections work as in vote mode. The order within one price level is not reconciled between spaces. In a replicated order-book group, success requires a receipt from a live follower that has applied the round and finished joining. Otherwise the answer is "in doubt". A round answered as success is therefore held by at least one space other than the primary. Losing the primary together with its space coordinator does not lose it: on takeover, the successor catches up from that space before it serves. The takeover seals the old generation at the end of the most advanced copy whose history it can verify, and a confirmed round is never left outside the seal. If no surviving space can prove where the old generation ended, the successor refuses to serve rather than guess. The PHY keys `hosted.replication` and `hosted.spaces` select the replication mode and the number of spaces of a push group.

### Joining a space and the space coordinator log

A new or recovered space joins by a block-by-block rolling snapshot. The positions are divided into blocks. The space coordinator assigns a source space, which handles one block at a time:

1. It freezes the block.
2. It forwards the operations it holds for that block and sends the block's contents.
3. It unfreezes the block. All other blocks keep working the whole time.

The source numbers nothing itself: it sends, with each block, the highest sequence number it had received from every space coordinator at the freeze. Every operation of a space coordinator at or below that number is inside the copy; every one above it is not. Number comparison is enough because each space coordinator numbers its own commands and reaches the source over one ordered channel. The joining space caches the decisions that the space coordinators broadcast while a block is not yet online. When the block arrives it drops cached decisions at or below the number, which the copy already contains, and applies the ones above it exactly once. The space coordinators need no gate and no pause for this. The source stops forwarding when the joining space says it has the block.

The joining space overwrites the block, applies the forwarded operations and answers for that block from then on. So it comes online partly before it is complete. Until all its blocks are synced it returns results only for synced blocks, and the space coordinator corrects any early result. If the source space dies, the join continues from another normal space.

![Figure 20.5 — A space joins block by block while the other blocks keep working](../figures/part-04-consistency-and-execution/20-block-join.svg)

*Figure 20.5 — A space joins block by block while the other blocks keep working.*

A space coordinator does five things: it dispatches commands to the spaces, counts their results, tells the spaces what was decided so that they stay in step, keeps the log, and runs the join of a new space. It does not decode business content. It sees a command as an opaque set of transfers, so it can serve any domain. A deployment may run any number of space coordinators, one per business domain or area (see Several Space Coordinators). Software does not elect one of them: its availability comes from a hot standby that the deployment supplies.

The space coordinator keeps a log for recovery. A deployment can supply a hot standby with the same identity. There is no space coordinator election and no lease between space coordinators. In memory mode the spaces hold no file of their own.

## Space Coordinator Log and Restart Recovery (S++ Enterprise)

The log is append-only. The space coordinator keeps recent results in a ring in memory. A background thread copies sender-sequence results to the log in batches. With a log directory set, another thread writes the segments to disk.

Suppose the client gets no answer. It keeps the original request key. What can the space coordinator tell it after a restart?

With `qservice.log.dir` set, only sender-sequence records from this log go to disk. The serial must fit `qservice.seq.serial`. This applies to both the typed lane and the generic path. The setting is off by default. An ordinary string key can identify a recent result in memory, but this log does not save that result to disk. Check the business outcome before resending such a request after a restart.

|Key|Default|Effect|
|---|---|---|
|`qservice.log.dir`|empty (memory only)|Directory for the sender-sequence log. Use one directory per space coordinator. Files older than the idempotency validity period are deleted.|
|`qservice.log.flushMillis`|20|Delay between background writes in milliseconds. The actual delay can be longer. No request waits for a disk flush.|
|`qservice.log.payloadCapBytes`|67108864|Size bound of the stored response payloads of order requests, so a retry returns the same fills. The oldest payloads age out; a retry of one of them is answered as in doubt and never executed again.|
|`qservice.seq.ring`|4096|Recent sender-sequence records in memory. The space coordinator looks in the log for older records. Give the log copier its own CPU core.|
|`qservice.seq.serial`|off|Layout of the requester serial (`sep:<c>` or `fixed:<n>`). With `sep:-`, `shop-47` has prefix `shop` and number 47. Keep the same layout for retained records.|
|`qservice.seq.standbyAck`|false (true in a space coordinator pair)|With `true`, the space coordinator appends the entry marker to the log stream the standby reads before sending the command to the spaces. In a pair with a standby in another process the default is `true`; `false` there means no automatic takeover.|
|`qservice.space.seqRing`|16384|Recent sequence numbers each space keeps per space coordinator on the generic path. Recovery scans at most this many numbers. The typed lane writes no such records.|
|`qservice.lane.groups`|true|Lets the typed transfer lane run groups of three or more plain legs; `false` sends every group through the generic path.|

With a log directory set, the space coordinator can answer a retry from a retained result in its files. It asks the spaces for their highest sequence numbers. A majority must answer. The next number is higher than any in the files or in the replies. The spaces can show which commands are missing from the files, but they cannot identify the sender of each one.

A hot standby can use an entry marker only after it reaches the log stream. If the standby is lost too, or there is only a local file, the last commands may be missing from disk. Recovery of this tail is best effort. The tail can be longer than the window a space keeps.

On the generic path, suppose recovery finds three records in the spaces that are missing from the files. For a sender the files know, the space coordinator checks the next three numbers after the last one it saved. It can answer `IDEMPOTENCY_IN_DOUBT` without executing the request. This can also catch a new request. The guard can cover at most three such numbers across all senders. If a sender's first requests were all in the missing tail, the guard cannot recognise that sender. A retry can then run again.

On QService main after 26.12.1, the hosted push endpoint carries an uncertain result in the response body even when the HTTP status is 200. For example, the response can be `{"error":{"code":"IDEMPOTENCY_IN_DOUBT"},"key":"c9-77"}`. `HOSTED_STALE_GENERATION` uses the same envelope and tells the caller to contact the new primary. Resend with the original request key in either case so QService can identify the original command.

## Several Space Coordinators

A QService deployment can have more than one space coordinator. This section explains why, how the work is divided, and why the space coordinators never disagree. A space coordinator is not a transaction coordinator. Transaction coordinators such as Seata or DTM run distributed transactions across domain databases (TCC mode). A space coordinator only sends quantum commands to the spaces and decides which result counts.

### Why there are several

A dedicated space coordinator can run inside the application process (topology T1) or as a sidecar next to it (topology T2). Several low-volume applications can also connect to one standalone space coordinator that serves as a shared gateway to a space group. The S++ PHY only says how to reach QService; the number and place of the spaces are QService's own deployment configuration.

With a dedicated deployment, two application processes can each use their own space coordinator to write concurrently to the same space group. With a shared gateway, both processes can use the same space coordinator. The work is divided by deployment, for example one application process per market or per business area. There is no assignment protocol, no leader and no election between space coordinators.

### What they share

All space coordinators of a space group share one fact: the *membership table*. It lists the spaces, the space coordinators allowed to connect, and an *epoch*, a number that goes up by one with every change.

- The spaces hold the table. A space coordinator reads it from the spaces at start, not from a local file. The startup configuration only creates the first table of a new group.
- Every command carries the epoch. A space refuses a command with an old epoch. The space coordinator then reads the table again and resends.
- A change, such as adding a space or admitting a space coordinator, must be signed with the administrator's key. Any space coordinator can relay it; none can sign it. A change based on an old epoch is refused, so two changes at once cannot both win.
- The shared gateway checks each application's bearer token and namespace allowlist. Remote spaces identify the space coordinator by mutual TLS and check the namespace of each business command against its admission in the membership table. For a space coordinator with a restricted entry, the space rejects commands with a missing or unauthorized namespace.

Everything else is local to each space coordinator: its numbering, its log, its requests in flight and its vote counts.

### How they stay apart

Each space coordinator decides only the commands it sent. It numbers them itself and keeps its own log. Each space keeps a separate short-term window of recent results for each space coordinator. The numbers of two space coordinators are never compared, so traffic from one can never push out the records of another.

The vote rule is the same everywhere: with an odd number of spaces the majority wins; with an even number the space that returns last does not vote. Two space coordinators that send commands touching the same positions do not need to agree on an order: each command takes the position's lock in every space, and each space coordinator judges its own results. If two spaces apply them in a different order and one result differs, that space is corrected like any other minority.

One rule decides when a space is dead. A space that misses the time limit sits out that command, and a late result is checked afterwards. After a number of consecutive timeouts, set by `qservice.spaces.deadAfterTimeouts` (default 3), the space is dead; any command that completes in time resets the count. The same key serves ordinary remote spaces and push groups. A broken link, a failed correction or a death reported by the shared liveness service also marks a space dead. Each remote space can be reached over several links: `qservice.spaces.connections` takes 1 to 64 (default 1). Link 0 carries control, ordered and non-dispatch calls and the other commands rotate over all links. A lost link closes all links to that space, and after it reconnects the space is first dead and rejoins by the block join.

When a space joins, every space coordinator that wrote to it confirms that all its earlier commands are decided, by sending a *drained* marker. The space comes online only after it has a marker from each of them. This also works across processes, which then run with `qservice.coordinator.alwaysOrdered=true`. Once all blocks are ready, the space coordinators in the other processes poll for the join (every `qservice.join.drainPollMillis`, default 100 ms), seed their recent entries and send their markers. The process that drives the join waits at most `qservice.join.drainWaitMillis` (default 30 seconds) and the join fails if a marker is missing. Space coordinators whose identity was removed from the membership table are not waited for. A deployment can supply a liveness function with `QServiceRuntimeProfile.setCoordinatorLiveness`, so the join marks a space coordinator that is confirmed dead as drained on its behalf. By default no death is inferred, and space coordinators do not yet register themselves with the liveness service, so a join with a dead space coordinator that nobody confirms waits until the timeout.

### When a space coordinator fails

For a sender-sequence request the space coordinator first registers an entry marker in memory. It links the sender's number to the space coordinator's number. With `qservice.seq.standbyAck=false` (the default for a single space coordinator), a background copier then appends the marker to the log stream, and a command can reach a space before the standby sees the marker. In a space coordinator pair, where the standby runs in another process, the default is `true`. With `qservice.seq.standbyAck=true`, the append finishes before dispatch. The disk write is still asynchronous.

If the whole process dies, it takes an in-process standby with it. For a takeover, check which records the standby actually has. Suppose it has the mark for a command with a given conservation ID:

1. A retained result can answer a retry.
2. If the mark is still open, the deployment can resend the command with the same conservation ID.
3. A space that still has the command in its window answers without applying it again. A space that missed the command can now apply it.

A space coordinator that the liveness service has declared dead, or whose identity was removed from the membership table, is fenced. Every space refuses each operation from it that would change anything, so it cannot finish a transaction it started; for that space coordinator such a transaction can only end UNKNOWN. The next space coordinator that meets the transaction's claim on a position settles it from the spaces' own evidence: applied in every space, it stands; applied only in some, it is reversed. A restarted space coordinator always uses a new generation, never the fenced one.

Bringing the standby up is a deployment step; QService does not elect it. Without a standby, the space coordinator restarts from its log directory, as described in the previous section. The other space coordinators are not involved, because they never shared numbers with it. Limitation: the log is replicated to a standby in the same process, or kept in a local directory. Sending the log stream to a standby in another process is not part of this release.

### Order books: one primary, a successor order and generations

An order-book push group is different. It runs in primary-space mode: one space, the primary, decides, and the others follow. So the group has one active space coordinator at a time, the one in the primary space's process.

The primary is chosen without an election:

- The deployment fixes a successor order, for example S1, S2, S3. Every process reads the same order.
- A pluggable liveness service decides whether a space is dead. That is a shared fact, not a guess by each space coordinator. The service is chosen with `qservice.liveness`: `none` (the default), `inprocess` for a single host, or `etcd:<endpoints>` for production (an optional module). Vote mode needs no liveness service.
- The primary is the first live space in the order. When it dies, the next one takes over and the *generation* goes up by one. When a follower dies, nothing moves.
- A space that comes back joins at the end of the order. It never takes primacy back.
- A space coordinator serves only its own generation. Once the generation moves, it is fenced for good: its callers get `HOSTED_STALE_GENERATION` and retry the same key at the new primary, and it stops sending to other spaces.

The primary’s space coordinator waits for every live space to return that item or reach its timeout. A space that times out sits out that item and is corrected when it answers. A replicated order-book request still needs a follower receipt to succeed. Without one, the answer is "in doubt". Only a follower that the membership table shows as live, that has applied the round and that is not still joining counts. So an answered order is held by at least one space besides the primary, and the successor catches up from that space before it serves. After three timeouts in a row (`qservice.spaces.deadAfterTimeouts`) it is dead and later rejoins by the block join. Because it sat out the item, it may not hold that result when the caller is answered. Starting the successor's space coordinator is deployment wiring; QService does not start it.

The fence also lives in the spaces. Every command from the space coordinator to a space of a push group carries the generation. A space, local or remote, refuses a command with a generation older than the newest it has accepted, or older than the one in its membership table. The refusal is `HOSTED_STALE_GENERATION`; it changes nothing and is not a death. The old primary, even one cut off from the table, stops serving at the first refusal.

With a successor order configured, each follower keeps the answer it received for each request key, with the command or the decided round. After a failover, a retry with the same key finds the answer at the new primary and returns it without dispatching again. The recovery image that a rejoining space receives carries the kept answers too, rejections included, so a retry still finds its first answer after a second failover. An answer that the new primary inherited is returned only once another space holds the same state; until then the retry is answered "in doubt". One limit applies: with three or more spaces in vote mode, the winner is not known when a follower is dispatched, so followers do not keep the answer.

### Worked example

Two markets, East and West, each have an application process with its own space coordinator, CE and CW. Both use the space group S1, S2, S3 for ordinary quantum commands.

1. **Start.** CE and CW read the membership table from the spaces: S1, S2, S3, epoch 7. They read the same table, so they cannot see different groups.
2. **Normal work.** CE sends command 500 and CW sends its own command 500. The spaces keep the two in separate windows. Each space coordinator counts its own votes: two equal results out of three decide.
3. **CE fails.** CE sent command 501. The standby has the mark for 501 and is still running. S1 applied the command. S2 and S3 had not received it. CE's standby takes over with CE's identity and resends 501 with the same conservation ID. S1 answers from its window for CE without applying it again. S2 and S3 apply it. The East client retries and gets one answer. CW notices nothing.
4. **A space is added.** The administrator signs "add S4", and CW relays it: epoch 8. CE's standby sends its next command with epoch 7, which is refused. It reads the table again and resends with epoch 8. S4 joins block by block and comes online after the drained markers.

The East order book is a push group with its own three spaces, B1, B2 and B3, in that successor order. Its space coordinator runs in B1's process:

5. **A slow space.** B3 does not return one item in time. The caller is answered once B1 and B2 have returned, and B3 is corrected when it answers. When this happens three times in a row, B3 is dead and later block-joins.
6. **The primary dies.** The liveness service declares B1 dead. B2 becomes the primary at generation 2, and the deployment starts a space coordinator in B2's process. The old space coordinator is fenced, by the generation in every command and by the spaces themselves, and callers retry the same key at the new one; B2 first seals generation 1 at the end of the most advanced copy it can verify, which holds every answered order, then serves, and answers a retry from the answer it kept. When B1 returns, it joins at the end: B2, B3, B1.

### Who decides what

|Question|Who decides|
|---|---|
|Which spaces are in the group, and the epoch|The table held by the spaces; changed only by an administrator-signed operation that any space coordinator relays|
|Which space coordinators may connect|The same table: a key per space coordinator, checked with mutual TLS|
|Which space coordinator an application uses|The deployment gives an application its own space coordinator or connects several applications to a shared gateway|
|Which result of a command wins|The space coordinator that sent it, by the shared vote rule|
|Whether a command was already applied|The sending space coordinator's log and each space's window for that space coordinator. The shared gateway uses application ID, namespace and request key to distinguish retries, receipt queries and linked reversals. Accounts in the same namespace can still be shared.|
|Which space is the primary of an order book, and its generation|The liveness service, by the fixed successor order|
|Whether a space is dead in primary-space mode|The liveness service, as one shared fact|
|Whether a space is late for one item|The space coordinator that sent it; three timeouts in a row (`qservice.spaces.deadAfterTimeouts`) make the space dead|

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](19-transactions.md) · [Next Chapter](21-recovery.md)
