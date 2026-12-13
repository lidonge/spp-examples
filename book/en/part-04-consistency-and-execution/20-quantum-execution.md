# Chapter 20 — Quantum Transfers, Bounds and Settlement Execution

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Balances and stock change under heavy competition. "There was enough when I looked" is not enough: the check must hold at the moment the value actually moves. Quantum properties and quantum services make this explicit. This chapter covers how a transfer is written, how its limits (bounds) are checked, what one command means, and where the transfers are executed: in a central store or in QService.

## Quantum Properties and Transfers

A *quantum property* is a stored amount that can change only by moving value from one position to another, such as a wallet balance or a stock count. Petstore declares the buyer's `wallet` as quantum (Chapter 18) and defines wallet funding:

```spp
quantum update transferWalletFunds(
    Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

The arrow moves one amount from the first position to the second. Whatever leaves one position arrives at the other, so the total is *conserved*.

- The amount is evaluated once. A negative or null amount is rejected, and zero has no effect.
- The compiler rejects `=`, `+=` or any other direct change of a quantum field. A transfer is the only way to change one.
- Two roles of one entity can move the same attribute between different rows. Writing the same endpoint on both sides is an error.
- Several transfers in one service are several movements, each with its own amount. There is no multi-leg syntax: a payment with a fee is two lines.

The service states the relationship: *from where, to where, how much*. It says nothing about limits. Limits are given per call, as bounds (below), so one transfer service can serve wallets with different limits.

## One Update Is One Command

A `quantum update` is executed as one command. Every amount that reads a quantum field reads the value the position held when the command started, whatever the order of the statements. An earlier transfer of the same update does not change what a later statement reads:

```spp
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.cash -> origin.hold : dest.cash;
}
```

With `dest.cash` equal to 30 and `transfer.amount` equal to 10, the second transfer moves 30, the old value, not 40. The legs of the command net as one group, and the bounds are checked once on the net result. To use the result of a transfer, read it after the update, in the scenario or in a later update.

## Transfers Stay in Quantum Services

The arrow appears only in a `quantum update`. A calculate computes amounts and a check decides admission; neither moves value. The compiler rejects a transfer inside a calculate with `QUANTUM_TRANSFER_IN_CALCULATE`, and a scenario cannot contain one at all. Scenarios only orchestrate: they call the quantum update inside `transaction { }`.

A quantum update may use locals, `if`, bounded `for`-each loops, `break` and `continue`. `while` is not allowed, so every service ends. Control flow may depend on quantum values read at execution time. So an amount that depends on the current balance is evaluated where the balance is held, instead of being read first and transferred later. A service may create array elements with `new`, add them to a participant array and transfer into them in the same command. Non-quantum outputs, such as a match report, are ordinary participants. The S++ Exchange (rebuilt from the open-source OPEX exchange) order book in Chapter 38 uses these forms: one reconcile round is one quantum update with many transfers.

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

The same quantum services can run in three ways. They exclude each other, and the PHY profile selects one:

|Mode|Who applies the transfers|Idempotency and reversal|
|---|---|---|
|Central quantum store|One store shared by all domains of the application; cross-domain transfers are local by design|Framework idempotency store|
|QService|A separate conservation executor receives each transaction's transfers as one command|Inside the service: request identity, audit evidence and reversal by negated deltas|
|TCC (S++ Enterprise)|Try/confirm/cancel branches on each domain's own tables: APP names the reserved columns, the compiler generates the three phases and the open-source DTM server coordinates|DTM sub-transaction barrier in each domain database; reversal as the saga's compensating branch|

![Figure 20.2 — Three ways to execute the same quantum services, selected in PHY](../figures/part-04-consistency-and-execution/20-execution-modes.svg)

*Figure 20.2 — Three ways to execute the same quantum services, selected in PHY.*

*Idempotency* means that a request sent twice has its effect once; the second attempt gets the first result. *TCC* (try, confirm, cancel) is a distributed-transaction pattern: each participant first reserves the change (try), then makes it final (confirm) or releases it (cancel).

Switching mode replaces only the PHY profile (TCC also names its reserved columns in the APP tables). The SPP models and the APP conservation declarations stay the same, and the same tests must agree on every mode. A distributed transaction coordinator, open source where possible, is likewise a PHY choice. S++ Community, the open-source edition, runs an application in one process with the standard central quantum store in the application database. QService, the high-performance central quantum store, multi-process deployment and the distributed transaction engines are S++ Enterprise modules.

With S++ Enterprise, several domains can share one QService. The application binds every domain's quantum store to the same endpoint and namespace. A consumer domain whose quantum roles are all played by other domains declares no store of its own. One transaction then reaches the service as one command, covering every store it touches. Stores bound to a different service are still reported as a distributed transfer, which is not yet supported. Each domain contributes its own quantum definitions to the shared store; an attribute declared by several domains must be declared identically, or deployment fails with `QUANTUM_DEFINITION_CONFLICT`, naming both domains. A play that moves no quantum needs no coordinator in any transaction mode, because the consumer only reads the provider's record. The service enforces call bounds itself, inside the command, so no leg is applied when a bound is violated. The committed value of a position can also be read from the service without a transaction. The client reads the quantum facts of repository objects through that committed read, so a scenario sees its own settled commands. A position is opened, idempotently, once its owner object has committed.

## QService Spaces and Replication

QService keeps the positions in memory, in several copies called *spaces*. Each space runs on its own process, ideally on a separate machine. A *space coordinator* sends every command to all spaces of a set and collects their results.

Why copies? Quantum durability comes from this in-memory replication, not from writing every transaction to disk. A value survives as long as the spaces do not all fail together, so spaces belong in independent failure domains. A read answers only when a majority of spaces hold the same value. A single-node deployment without replicas needs a local durable store instead. Spaces keep no journal and no file of their own. The public exchange demo currently uses an interim memory-mapped request log, replayed at start (Chapter 38).

### Arbitration modes

Only the arbitration step, the choice of which result counts, differs between the two modes.

|Mode|Which result wins|A space that differs|Used for|
|---|---|---|---|
|Vote mode|The majority of spaces|Treated as a fault and corrected: it rolls back its own execution and applies the accepted result|Quantum services in general, including push groups other than order books|
|Primary-space mode|The primary space, called space A; there is no vote|Expected now and then; it is corrected to the result of space A|Order books (order entry and matching), where spaces would often conflict|

![Figure 20.3 — Vote mode: spaces check and apply, the space coordinator votes](../figures/part-04-consistency-and-execution/20-vote-mode.svg)

*Figure 20.3 — Vote mode: spaces check and apply, the space coordinator votes.*

![Figure 20.4 — Primary-space mode for order books: space A decides, the others replay](../figures/part-04-consistency-and-execution/20-primary-space.svg)

*Figure 20.4 — Primary-space mode for order books: space A decides, the others replay.*

**Vote mode example.** Three spaces S1, S2 and S3 each execute "pay 30 from a wallet at 100". S1 and S2 answer 70. S3, after a fault, answers 75. The coordinator accepts 70, the majority result. S3 rolls back its own execution of this command and applies the accepted result, so it is correct again for the next command. Nothing else is copied.

**Why a primary for order books.** When many orders arrive at the same moment, two spaces that match them on their own could take them in a different order and produce different fills. Both results would be valid, and a vote would only show that they disagree. So for an order book one space decides and the others follow. Space A enters the orders and matches them. Its decided round is sent to the other spaces, which replay it and return their own results. The coordinator compares those results with the result of space A off the caller's path: the caller gets the answer of space A at once. A space whose result differs is corrected to the result of space A. The PHY keys `hosted.replication` and `hosted.spaces` select the replication mode and the number of spaces of a push group.

Automatic failover of the primary, to the next space in a successor order fixed in advance and driven by a pluggable liveness service, is in progress and not yet shipped.

### Joining a space and the coordinator log

A new or recovered space joins by a block-by-block rolling snapshot. The positions are divided into blocks. The coordinator assigns a source space, which handles one block at a time:

1. It freezes the block.
2. It forwards the operations it holds for that block and sends the block's contents.
3. It unfreezes the block. All other blocks keep working the whole time.

The joining space overwrites the block, applies the forwarded operations and answers for that block from then on. So it comes online partly before it is complete. Until all its blocks are synced it returns results only for synced blocks, and the coordinator corrects any early result per transaction. If the source space dies, the join continues from another normal space.

![Figure 20.5 — A space joins block by block while the other blocks keep working](../figures/part-04-consistency-and-execution/20-block-join.svg)

*Figure 20.5 — A space joins block by block while the other blocks keep working.*

The coordinator keeps the only record of the flow: a log of every command, written before the command is sent and completed when the results return, and shipped to a hot-standby coordinator. With no standby, the coordinator writes the log itself. There is no coordinator election and no lease between coordinators; a deployment gives the application one address by ordinary hot-standby means. Spaces hold no log and no file of their own.

## Coordinator Log and Restart Recovery (S++ Enterprise)

A client that gets no answer sends the request again. The QService coordinator answers such a retry with the result of the first attempt, so the transfer is not applied twice. It keeps recent results in memory and appends every result to a log that a background thread writes to disk, never once per request. Seven runtime keys shape this, each documented with its default in the QService runtime-keys reference that ships with S++ Enterprise:

|Key|Default|Effect|
|---|---|---|
|`qservice.log.dir`|empty (memory only)|Directory of the coordinator's persisted log. One coordinator per directory; files older than the idempotency validity are deleted.|
|`qservice.log.flushMillis`|20|How often the log thread writes what accumulated. A crash loses at most this interval from the file; no request waits for it.|
|`qservice.log.payloadCapBytes`|67108864|Size bound of the stored response payloads of order requests, so a retry returns the same fills. The oldest payloads age out; a retry of one of them is answered as in doubt and never executed again.|
|`qservice.seq.ring`|4096|Records in the coordinator's in-memory ring of recent results; older ones are answered from the log. Needs its own CPU core for the log copier thread.|
|`qservice.seq.serial`|off|Layout of the requester serial (`sep:<c>` or `fixed:<n>`) that lets the coordinator number requests instead of hashing keys. Change it only with the log empty or retained.|
|`qservice.space.seqRing`|16384|Records a space keeps per coordinator of the sequence numbers it applied, used to rebuild the tail a restarting coordinator did not flush.|
|`qservice.lane.groups`|true|Lets the typed transfer lane run groups of three or more plain legs; `false` sends every group through the generic path.|

After a restart the coordinator reads its log files, so retries are answered from them and numbering continues above the earlier run. It also asks a majority of the spaces for the highest sequence number they applied and for the records its log did not flush, and numbers above them. Exactly-once across the crash of one coordinator rests on its hot standby holding the entry markers.

There is one documented window. If both coordinators die together within the last `qservice.log.flushMillis`, the guarantee is best effort. A retry from a sender the log knows, whose number lies just above its last flushed number, is answered `IDEMPOTENCY_IN_DOUBT` and is not executed. The guard answers at most as often as the unflushed tail is long, so a genuinely new request in that range can be refused the same way, but never executed. A sender the log has never seen, whose first requests fell inside the unflushed tail, is not guarded, and its retry can be executed again. The window is at most `qservice.log.flushMillis` of traffic.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](19-transactions.md) · [Next Chapter](21-recovery.md)
