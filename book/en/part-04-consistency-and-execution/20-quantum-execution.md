# Chapter 20 — Quantum Properties, Call Bounds and Conserved Settlement

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Balances and inventory frequently face concurrent changes. “Enough when queried” is insufficient; actual settlement requires bounds and consistency. Quantum properties and services make that need explicit.

## Properties and Deltas

Petstore declares wallet quantum and defines bilateral funding:

```spp
quantum update transferWalletFunds(
    Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

The arrow moves one amount from the first position to the second. The amount is evaluated once, a negative or null amount is rejected, and zero has no effect. The compiler rejects a direct assignment or increment of a quantum field, so a transfer is the only way to change one. Two roles of one entity can move the same attribute between different keys, and writing the same endpoint on both sides is an error. Several transfers in one service are several movements, each with its own amount. The service states the relationship; bounds specify this call's range. Limits generally belong to wallet-role properties, so scenarios query them before passing them. One transfer service can serve wallets with different limits.

## Transfers over a Collection

A slip with several lines moves each line's units between two holders. The quantum update loops over participant collections and each iteration is one conserved transfer; the whole slip is all or none:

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

The two collections can be roles of one player, or one collection of the player. Each element is a distinct position of the player's conserved attribute. A transfer endpoint must be a participant parameter or an element of a loop over a participant collection parameter, otherwise compilation fails with `SPP_QUANTUM_LOOP_ENDPOINT`. A position is one object: key it once in its collection however many lines move it, because a key that occurs twice is rejected with `QUANTUM_COLLECTION_IDENTITY_REQUIRED_OR_DUPLICATED`.

Instead of the nested loops and `if`, the transfer can name its two positions with a filter and `.one`:

```spp
quantum update moveSlip(Slip, Giving[], Receiving[]) {
    for (SlipLine line : slip.lines) {
        Giving source = givings[owner == slip.giver && kind == line.kind].one;
        Receiving target = receivings[owner == slip.taker && kind == line.kind].one;
        source.pieces -> target.pieces : line.units;
    }
}
```

Each `.one` yields exactly one element of the collection parameter, and the local is that element, usable as a transfer endpoint. A line with no matching position is `QUANTUM_MATCH_MISSING`, and one matching two is `QUANTUM_MATCH_AMBIGUOUS`; either rolls back the whole slip, where the nested loops would silently do nothing or transfer twice. The key must cover the whole position identity, otherwise the compiler reports `PICK_KEY_INCOMPLETE`; fields that the find hydrating the collection already fixes may be left out. `.first` and `.last` state which of several matches to take. The same expression reads one element in a calculate or check.

The transaction locks positions in a consistent order, by attribute and then position key, to avoid cyclic lock acquisition. Bounds are checked once per command for each constrained position, against its authoritative starting value plus the net delta of all legs in that command. Intermediate leg balances are not separate admission conditions. If any bound fails, the entire command is rejected without applying any leg. Every position a call can debit, including the elements of a loop, needs an explicit entry in the call's `bounds` block, named by the scenario argument; an unlimited debit is written `[null, null]`, and a missing entry is the compile error `SPP_QUANTUM_BOUND_REQUIRED`. The limit is a fact of the business transaction, usually read from the contract, so it is not declared on the account. Credit-only positions need no entry. An empty slip applies no transfer and is rejected. A boolean fact that nothing set is `false` in generated models.

With S++ Enterprise, several domains can be composed in one application on one QService: the application binds every domain's quantum store to the same endpoint and namespace, and a consumer domain whose quantum roles are all played by other domains declares no store of its own. One transaction then reaches the service as one command covering every store it touches; stores bound to a different service are still reported as a distributed transfer that is not yet supported. Each domain contributes its own quantum definitions to the shared store; an attribute declared by several domains must be declared identically, or deployment fails with `QUANTUM_DEFINITION_CONFLICT` naming both domains. A play that moves no quantum needs no coordinator in any transaction mode, because the consumer only reads the provider's record. The service also enforces call bounds itself, inside the command, so no leg is applied when a bound is violated; the committed value of one quantum can also be read from the service without taking part in a transaction. The client reads the quantum facts of repository objects through that committed read, so a scenario sees its own settled commands, and a position is opened, idempotently, once the owner object has committed.

## One Update Is One Command

A `quantum update` is one command. An amount that reads a quantum field reads the value the position held when the command started, whatever the order of the statements. An earlier transfer of the same update does not change what a later statement reads:

```spp
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.cash -> origin.hold : dest.cash;
}
```

With `dest.cash` equal to 30 and `transfer.amount` equal to 10, the second transfer moves 30, the old value, not 40. The legs of the command net as one group and the bounds are checked once on the net result. To use the result of a transfer, read it after the update, in the scenario or in a later update.

## Transfers Stay in Quantum Services

The arrow appears only in a `quantum update`. A calculate computes amounts and a check decides admission; neither moves value, and the compiler rejects a transfer inside a calculate with `QUANTUM_TRANSFER_IN_CALCULATE`. Scenarios only orchestrate.

A quantum update may use locals, `if`, bounded `for`-each loops, `break` and `continue`; `while` is not allowed, so every service terminates. Control flow may depend on quantum values read at execution time, which lets an amount that depends on a current balance be evaluated where the balance is held instead of read first and transferred later. A service may create array elements with `new`, add them to a participant array and transfer into them in the same command. Non-quantum outputs such as a match report are ordinary participants. The S++ Exchange (rebuilt from the open-source OPEX exchange) order book in Chapter 38 uses these forms; one reconcile round is one quantum update containing many transfers.

## Query Wallet Limits First

A normal wallet may range from zero to 10,000 US dollars, while overdraft permits −500. Such facts belong to particular wallets rather than a hard-coded universal nonnegative transfer rule.

Payment queries the source lower bound; funding queries the destination upper bound; transfers obtain both sides' relevant limits. Adding 300 to 9,800 with a 10,000 maximum violates the range.

Limit queries retrieve settlement rules; balance queries support display or preliminary judgment. The scenario passes the limits, and execution checks them against actual settlement values. An earlier balance cannot guarantee success.

## Bounds Apply at Settlement

Two requests see 100 and each pays 80. Both preliminary checks can pass, but at most one settles without overdraft. The quantum implementation processes current values and checks constraints before commit.

Limits are evaluated before the call; null disables that direction's check. It does not mean unknown amount or replace a legitimate funding source. Eligibility remains explicit validation.

For each constrained position q, let x(q) be its authoritative value and Δ(q) the sum of incoming amounts minus outgoing amounts in the command. Admission requires L(q) ≤ x(q) + Δ(q) ≤ U(q), omitting an unbounded side. For example, a position at 100 with lower bound 0 can send 150 and receive 80 within one command: its net delta is −70 and its final value is 30. The intermediate −50 is not a rejection condition. Separate commands do not share this netting permission; concurrent commands still require correct admission and atomic settlement. Conservation and all other constraints remain mandatory.

## Conserve Actual Relationships

Payment source decrease and destination increase match. Reservation moves available to reserved; shipping reserved to sold. Each goods identity conserves separately; another product's increase cannot hide this one's loss.

Money and inventory use different dimensions, not one numerical conservation equation. They can cooperate under a scenario with separate conservation groups and an overall transaction or recovery plan.

## Settlement Results and Participant Completion

The framework fills participants with settlement results. These describe the transaction's facts, not a global simultaneous snapshot across sources. Later transactions can continue changing values.

Ordinary prepared inputs remain stable as agreed; dynamic quantum facts belong to quantum execution. Business must not bypass it to save nonzero balance changes.

## Automatic Inverse Transactions

Recovery applies opposite deltas to the original settlement participants, preserving later changes rather than restoring old balances. The system owns identity, deduplication and technical recovery. Chapter 21 distinguishes this automatic inverse from business reversal and compensation.

## Coordinator Log and Restart Recovery (S++ Enterprise)

The QService coordinator answers a retried request with the result of the first attempt. It keeps recent results in memory and appends every result to a log that a background thread writes to disk, never once per request. Seven runtime keys shape this, each documented with its default in the QService runtime-keys reference that ships with S++ Enterprise:

|Key|Default|Effect|
|---|---|---|
|`qservice.log.dir`|empty (memory only)|Directory of the coordinator's persisted log. One coordinator per directory; files older than the idempotency validity are deleted.|
|`qservice.log.flushMillis`|20|How often the log thread writes what accumulated. A crash loses at most this interval from the file; no request waits for it.|
|`qservice.log.payloadCapBytes`|67108864|Size bound of the stored response payloads of order requests, so a retry returns the same fills. The oldest payloads age out; a retry of one of them is answered as in doubt and never executed again.|
|`qservice.seq.ring`|4096|Records in the coordinator's in-memory ring of recent results; older ones are answered from the log. Needs its own CPU core for the log copier thread.|
|`qservice.seq.serial`|off|Layout of the requester serial (`sep:<c>` or `fixed:<n>`) that lets the coordinator number requests instead of hashing keys. Change it only with the log empty or retained.|
|`qservice.space.seqRing`|16384|Records a space keeps per coordinator of the sequence numbers it applied, used to rebuild the tail a restarting coordinator did not flush.|
|`qservice.lane.groups`|true|Lets the typed transfer lane run groups of three or more plain legs; `false` sends every group through the generic path.|

After a restart the coordinator reads its log files, so retries are answered from them and numbering continues above the earlier incarnation. It also asks a majority of the spaces for the highest sequence number they applied and for the records its log did not flush, and numbers above them. Exactly-once across the crash of one coordinator rests on its hot standby holding the entry markers.

There is one documented window. If both coordinators die together within the last `qservice.log.flushMillis`, the guarantee is best effort. A retry from a sender the log knows, whose number lies just above its last flushed number, is answered `IDEMPOTENCY_IN_DOUBT` and is not executed; the guard answers at most as often as the unflushed tail is long, so a genuinely new request in that range can be refused the same way, but never executed. A sender the log has never seen, whose first requests fell inside the unflushed tail, is not guarded, and its retry can be executed again. The window is at most `qservice.log.flushMillis` of traffic.


---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](19-transactions.md) · [Next Chapter](21-recovery.md)
