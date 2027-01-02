# Chapter 39 — Feature Scenarios: Claims Checked Against the Cases

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

The S++ project makes several claims about readability, conservation, performance and verifiable conversion. This chapter takes each claim to a concrete scenario in the cases of Chapters 36–38, shows the S++ pattern, and states what the evidence covers and what it does not.

## Scenario 1 — Several Legs, One Quantum Update

**Claim:** all conservation moves of a transaction are submitted as one atomic command; every leg conserves, with no two-phase commit and no cross-service locks.

The CardDemo posting job moves balance, cycle credit, cycle debit and category balance in one `quantum update` (Chapter 36). In S++ Exchange (rebuilt from the open-source OPEX exchange), a fill moves goods, buyer proceeds, buyer fee, seller proceeds, seller fee and possibly a price improvement in one reconcile round (Chapter 38). Neither contains rollback code. Bounds are checked once per command against the starting value plus the net delta of all legs; if any bound fails, no leg is applied (Chapter 20). Atomicity is a property of the command, not of code the developer writes.

Bounds are the allowed ranges written at the call (`bounds { balance: [0, null]; }`), checked when the command runs.

**Covers:** the 76 posting cases of CBTRN02C and the S++ Exchange trading replays. **Does not cover:** distributed transfers across separate QService deployments, which are reported as not yet supported.

## Scenario 2 — A Bound Instead of a Procedural Check

**Claim:** settlement checks the withdrawal limit against the current balance. The demo also checks the business transfer ID for duplicates.

The public exchange demo adds a small credit-custody layer (Chapter 38). Its rules have identifiers such as CR002, CR007 and CR009. Rule CR007 says a user may move out at most what that user has moved in, net. The limit is a quantum position, not a computed check:

```spp
Entity CreditLedger short ledger {
    String(64) trader;
    quantum decimal(32,14) allowance;
    TransferReceipt[] receipts ordered by transferId unique;
}
```

A move in transfers from the gateway's `mirror` into `allowance`; a move out transfers back (`ledger.allowance -> gateway.mirror : move.amount;`). The scenario runs a check `checkNetOut` for a named rejection, and the call declares `bounds { ledger.allowance: [0, null]; ... }`. If two moves out pass the check on the same stale value, the bound rejects the one that would make the allowance negative, with `QUANTUM_BOUND_REJECTED`. A receipt keyed by transfer id makes a replay answer "duplicate" (CR002) and a reused id with different content a conflict (CR009).

The hosted command key is separate from the transfer ID. A retry can recover a retained receipt. If the response payload has aged out, the service can return `IDEMPOTENCY_IN_DOUBT`.

**Covers:** the rule set exercised through the generated scenarios and the hosted endpoint, on the QService-hosted public demo. **Does not cover:** a load test of concurrent moves out.

## Scenario 3 — A Matching Engine as a Generated Pushdown Service

**Claim:** the compiler generates the hosted matching services from S++. The parity tests compare their results with local execution in the tested configurations.

The order book is four quantum updates and two scheduled calculates in an APP push group. The compiler generates the hosted services from the checked S++; APP chooses decimal representation and ring-backed arrays (Chapters 22, 24). The same S++ executed by S++ Community locally and by the hosted group agrees on 32 cases and 129 checkpoints in four configurations. See the matching and transfer benchmarks in Chapter 38 for the hardware, workload and measurement boundaries.

The tables, comparison summaries and test counts behind this chapter are published at <https://servpp.com/performance/>.

## Scenario 4 — COBOL Paragraphs Collapse into One Calculate

**Claim:** business rules live in one place, concise enough for reviewers to read line by line; redundancy is a defect.

The CardDemo bill payment flow (572 COBOL lines) becomes 74 S++ lines; its decision chain is one calculate whose branch order is the original check order (Chapter 36). Field-by-field record moves, file-status handling and screen formatting leave the business code. Across the 44 published CardDemo programs, 30,175 COBOL lines and 10,467 copybook lines correspond to 3,820 physical lines of S++ in 41 files (adapters and deployment files excluded). In GENAPP, 8,982 COBOL lines correspond to 781 physical lines of S++ in 33 files, including 70 shared lines, with storage still in a migration adapter.

**Does not cover:** effort or productivity. Physical lines measure what a reviewer must read, not how long the conversion took; APP/PHY configuration (268 lines in CardDemo) is counted separately.

## Scenario 5 — Reversal as Transfers Back

**Claim:** money is never created or lost; totals are checked at runtime and in every test.

An S++ Exchange cancellation moves the two entry legs back: the remaining goods claim returns to the order, the held money returns from the market to the buyer, and any accumulated price improvement is released. A fill-or-kill order that cannot be filled completely is reversed the same way inside the reconcile round, before any fill. Reversal is therefore ordinary transfers under the same conservation and bounds, not a separate restore path. Technical inverses of settled commands negate the original deltas and keep later changes (Chapter 21).

**Covers:** per-command conservation checks over the 23,266-command workload (both assets, holds and claims recomputed from snapshots), and the cancellation cases of the trading replay.

## Scenario 6 — Crash and Restart

**Claim:** QService's space coordinator writes a log of committed commands (the **flow**) in the background, ships it to a standby space coordinator, and recovers from it after a crash. Quantum balances are made durable by replication, not by forcing each transaction to disk (fsync).

S++ Exchange slices 4 and 13 (Chapter 38) stop the writer JVM abruptly after committed trades. On reopening, the live book, order holds, wallet balances and retry markers are compared with the committed flow; a two-market test restores a common checkpoint and continues with cancellations. Slice 5 deletes the derived trade rows and rebuilds them from the reopened flow, comparing every field. In the hosted exchange demo, `kill -9` and restart leave balances, open orders and order ids identical.

**Does not cover:** multi-space replica failure in these cases; see Chapter 20 for the limits of each storage profile.

## Scenario 7 — The Old System as the Answer Key

**Claim:** We export supported comparisons as S++ regression tests and report any gaps in the export.

CardDemo matched the archived COBOL results on 3,558 cases across 44 programs. Of these, 3,467 have complete native projections, 13 have partial projections and 78 have none. The separate native suite passed 4,404 tests. GENAPP: 746 operations compared with a Java translation of the COBOL in a simulated CICS/Db2 environment; 0 differences on these fixtures. Source defects are kept and documented, such as the double-counted last amount in the CardDemo daily report. S++ Exchange shows the classification at work: of 2,783 checkpoints in the 26.12 release, 55 are classified departures and none differs unexplained; rejected-row differences and reproduced source defects are listed, not hidden.

**Does not cover:** proof of equivalence. Fixtures are synthetic and finite. The IMS cases use a call shim. Native IMS and real CICS behaviour remain unverified.

## Scenario 8 — AI Drafts, Gates Decide, the Lead Reviews

**Claim:** AI-generated code stays short enough for line-by-line review; compiler, difftest and `.spptest` gate it; people review business meaning.

Each CardDemo program record states which parts of the model's draft were kept and what the lead corrected. Some drafts were usable in structure (guard order, branch outcomes); some were rejected, for example drafts that mixed in Java or sample data. No draft reached acceptance without passing the compiler and the difftest gate.

**Does not cover:** a measured share of work done by the model; no such figure is published here.

## Summary

|Scenario|Claim substantiated|Case evidence|
|---|---|---|
|1 Several legs, one quantum update|One atomic command per transaction; all legs conserve|CardDemo CBTRN02C (76 cases); S++ Exchange trading replay|
|2 Bound instead of check|Settlement bounds and transfer ID checks|S++ Exchange demo layer CR007, CR002, CR009 (public demo)|
|3 Generated pushdown matching|Generated matching agreed with local execution in the tested configurations|S++ Exchange parity 32 cases / 129 checkpoints × 4 configurations; measurements in Chapter 38|
|4 Paragraphs into one calculate|Rules in one reviewable place|CardDemo 3,820 S++ lines for 44 programs; GENAPP 781 lines for 31 programs|
|5 Reversal as transfers back|Money is never created or lost|Per-command conservation over 23,266 commands|
|6 Crash and restart|Asynchronous space coordinator flow and recovery|S++ Exchange slices 4, 5, 13; demo `kill -9` restart|
|7 Old system as answer key|Verifiable conversion with a delivered test suite|CardDemo matched 3,558 cases and passed 4,404 native tests. GENAPP: 746 operations compared with a Java translation of the COBOL in a simulated CICS/Db2 environment; 0 differences on these fixtures.|
|8 AI drafts, gates decide|Reviewable AI output|CardDemo per-program draft records|

Claims not listed here, such as QService raw conservation throughput, are outside these cases and need their own benchmark reports.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](38-opex.md) · [Next Chapter](../appendices/a-service-model.md)
