# Chapter 21 — Rollback, Inverse Transactions, Reversals and Compensation

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

"Undo" is one word for several different jobs. Keeping them apart explains what a failure actually leaves behind and who must act.

|Kind|What it does|Who writes it|Example|
|---|---|---|---|
|Rollback|Removes the effects of a transaction that has not committed|Nobody: the resource does it|The receipt insert fails, so the uncommitted wallet debit disappears|
|Automatic inverse transaction|Undoes a *committed* quantum transfer by moving the same amount back|Nobody: the runtime does it|The order save failed after the payment settled, so the runtime moves the money back|
|Version-guarded restore|Undoes a committed ordinary write, if nobody changed the row since|Nobody: the runtime does it, when the backend supports it|Put the old address back, unless a newer address was saved|
|Technical compensation|Runs a declared compensating service for a committed saga step|APP declares the pair; the runtime calls it|`releaseCredit` after `reserveCredit`|
|Business reversal|A new business activity that cancels or refunds an earlier one|The business developer, in SPP|A refund for a returned item|

The first four are technical recovery: they make a failed activity look as if it did not happen, as far as that is possible. The last one is business: it is a new activity with its own history.

## Rollback Undoes an Unfinished Transaction

Rollback removes the current transaction's uncommitted effects. Evidence of the failure stays, and so do other results that were committed independently. What a rollback can cover depends on the resource. In LOCAL mode (Chapter 19) one database transaction holds the wallet transfer, the order update and the receipt, so one rollback removes all three.

Rollback cannot reach anything that already committed. In a saga, each step is its own local transaction. If the third step fails, its own uncommitted effects roll back, but the first two steps are already committed and need separate recovery: inverse transfers or compensation, described next.

## Automatic Inverse Transactions for Quantum Transfers

Petstore pays an order with this quantum update:

```spp
quantum update payOrderFunds(Buyer, Merchant, PaymentAgreement) {
    buyer.wallet -> merchant.cash : paymentAgreement.paymentAmount;
}
```

Suppose the quantum store is separate from the order database. The payment of 30 settles and commits. Then saving the order fails. The runtime now applies the *inverse transaction*: it moves 30 from `merchant.cash` back to `buyer.wallet`, using the same positions as the original. Nobody writes this inverse; it is derived from the original transfer. There is no undo log of old balances and no two-phase "pending" state.

Why not simply restore the old balance? Because other activity may have happened in between. A wallet starts at 100. Request A adds 50, giving 150. Request B adds 20, giving 170. Now A must be undone.

- The inverse transaction subtracts 50: the wallet is 120, and B's 20 is still there.
- Restoring a snapshot of 100 would also erase B's 20, which nobody asked to undo.

![Figure 21.1 — An inverse transaction keeps later activity; restoring a snapshot erases it](../figures/part-04-consistency-and-execution/21-inverse-versus-snapshot.svg)

*Figure 21.1 — An inverse transaction keeps later activity; restoring a snapshot erases it.*

The system keeps the identity of the original request, so the inverse is applied once even if recovery is retried, and it confirms the result. APP handles technical confirmation. If the inverse request itself fails or times out, that does not prove the inverse did not settle; it must be confirmed like any other uncertain outcome.

## Ordinary Updates Can Be Restored by Version

Built-in ordinary updates contain no calculation or query. They save facts the scenario already prepared. So the system can keep the facts before the write and the version after it, and undo the write without a reverse service that recalculates anything.

Example: an address changes from A at version 8 to B at version 9.

- Recovery may restore A only if the row is still at version 9, the version this write produced. The restore creates a new version, 10. Setting the version back to 8 would be wrong: a stale request that read version 8 would then be accepted.
- If another request has meanwhile written C at version 10, recovery must not overwrite it. Even if someone later wrote B again, the row's version has moved on, and that is what counts.
- The version check and the restore must be one atomic conditional write, not a check followed by an unconditional write.

![Figure 21.2 — Restoring an ordinary write only if no later version exists](../figures/part-04-consistency-and-execution/21-version-guarded-restore.svg)

*Figure 21.2 — Restoring an ordinary write only if no later version exists.*

So quantum recovery and ordinary recovery behave differently. A quantum inverse negates one delta and keeps all later deltas. An ordinary restore puts the old facts back only if no later write exists. If one does, the result is a recovery conflict that APP must handle; later results are never overwritten.

## Technical Compensation Is Declared in APP (S++ Enterprise)

When ordinary steps commit one after another in separate local transactions, the plan is a *saga*. Each committed step needs a compensating step that undoes it. Take a sale with three steps:

1. `reserveCredit` reserves credit on the buyer's wallet.
2. `deductInventory` takes the goods out of stock.
3. `openSalesOrder` opens the sales order.

If step 3 fails, the saga runs `restoreInventory` and then `releaseCredit`: the compensations of the committed steps, in reverse order.

![Figure 21.3 — A saga runs the declared compensations of committed steps in reverse order](../figures/part-04-consistency-and-execution/21-saga-compensation.svg)

*Figure 21.3 — A saga runs the declared compensations of committed steps in reverse order.*

Restoring committed steps is technical work. The scenario does not orchestrate it and the front end does not drive it. APP names the compensating service for each step. The following APP block is an S++ Enterprise example: the S++ Community build refuses compensation rules as an Enterprise feature. A compensated service and its compensation both declare the resource they run in and the argument snapshots that serve as recovery evidence (the image at call time before the change, and the image after):

```app
at resource(shopRecords) snapshot(before, wallet.credit) snapshot(after, wallet.credit) compensate(releaseCredit) reserveCredit;
at resource(shopRecords) snapshot(after, wallet.credit) releaseCredit;
at resource(shopRecords) snapshot(before, stock.available) snapshot(after, stock.available) compensate(restoreInventory) deductInventory;
at resource(shopRecords) snapshot(after, stock.available) restoreInventory;
at resource(shopRecords) snapshot(before, salesOrder.total) snapshot(after, salesOrder.total) compensate(cancelSalesOrder) openSalesOrder;
at resource(shopRecords) snapshot(after, salesOrder.total) cancelSalesOrder;
```

The compiler checks that each target is a registered local update with recovery evidence (an after-image snapshot of its arguments), and that a compensation does not itself have a compensation. With `sagaImplementation = SEATA_SAGA` in PHY, the scenario's transaction group is compiled to an Apache Seata state machine. Seata runs the steps and, on failure, calls the declared compensations in reverse order. A missing transaction coordinator or state store fails at startup instead of falling back silently. Compensation rules are generated by S++ Enterprise; the Community native target reports them as an Enterprise feature. Pure quantum services take no compensation of this kind: their reversal is the inverse transaction handled inside the quantum service.

## Recovering Mixed Cross-Domain Transactions

One SPP boundary may update several domains, processes and databases. It states a joint business requirement; it does not promise one shared database transaction. The APP plan and the PHY capabilities decide how restoration works.

Consider a purchase with four updates:

|Update|Effect|Domain|
|---|---|---|
|Q1|Buyer wallet −100, merchant funds +100|Payment roles' domains|
|Q2|Available stock −1, order hold +1|Inventory|
|U1|Save order and agreed lines|Order|
|U2|Save processing receipt|Receipt owner|

Q1 and Q2 conserve different dimensions, money and goods. Their roles can belong to separate domains while one quantum execution handles all deltas. The ordinary repositories may be remote. Current non-LOCAL plans settle the quantum group first, then run the ordinary phases and keep commit records. What happens when something fails depends on where it fails.

**The quantum group does not settle.** Ordinary execution stops. A balance or stock bound can reject the whole group. Its resource removes the uncommitted effects, and U1 and U2 never run. So a purchase cannot debit money without stock, and cannot save a success receipt without settlement. If it is unknown whether the quantum group committed, that must be confirmed; it is not a definite rejection.

**The quantum group settles, but an ordinary commit fails.** Suppose Q1 and Q2 settle, U1 runs and U2 reports a definite conflict. If U1 and U2 belong to a supported XA or Seata AT scope (transaction coordinators that hold several ordinary writes open and commit or roll them back together), that transaction coordinator first rolls back their writes. Then the mixed plan reverses the quantum group automatically. That U1 ran does not mean it committed on its own; its status follows its phase.

```text
Q1 + Q2 settled
  → Execute U1 and U2
  → U2 definitely fails
  → Undo unfinished ordinary transaction
  → Automatically reverse settled quantum group
  → Confirm every recovery result
```

**Ordinary phases committed independently.** Under a saga, U1 may commit before U2 fails. U2's unfinished transaction rolls back, but that cannot remove U1. So U1 is restored next (committed phases in reverse order), and then the quantum changes are reversed. The restore of U1 uses its before facts and the version it wrote. If no later version exists, it can restore without any business recalculation; otherwise a recovery conflict is kept under the APP policy.

**A phase outcome is unknown.** A remote U2 timeout may mean the receipt committed, or that it never ran. Current mixed plans keep the recovery pending instead of reversing earlier commits at once. APP looks up the original request and then completes or restores according to the actual records. Reversing blindly could take back funds and stock for an order and receipt that were in fact saved.

**Recovery itself fails.** If restoring U1 fails or the answer to the quantum reversal is lost, the original evidence and the recovery evidence are both kept. The current implementation records the failed recovery phase and still attempts the others, so the result can be a partial recovery. Every result must be checked: "recovery started" is not "fully undone". APP defines later confirmation, retry and handling. Duplicate protection on quantum inverses prevents a refund being paid twice, and what business is allowed during recovery follows explicit policy.

These capabilities need before facts, versions, records and backend protocols. A shared database does not imply a shared connection, and naming XA, Seata AT or a saga does not prove that a deployment provides it. Multi-process deployment and the distributed transaction engines (DTM, TCC, Seata) are S++ Enterprise modules; S++ Community runs in one process. See [environments](../../references/deployment-environments-and-physical-defaults.md) and [storage contracts](../../references/transaction-storage-v1.md).

## Local Rollback and Split-Storage Recovery in the Bank Case

The bank case in Part VII, Chapter 33 gives a concrete comparison. A cash reversal has already applied the reverse fund movements when saving the reversal postings fails.

|Deployment and Failure Point|Actual Funds and Ordinary Facts|System Outcome|
|---|---|---|
|Shared local transaction resource; reversal postings fail to save|Funds, the original-transaction flag and reversal contract roll back together; the original remains unreversed|`ROLLED_BACK`|
|Separate quantum and ordinary storage; posting save fails after some ordinary stages commit|Quantum inverse transactions restore funds; ordinary flags or reversal contracts may remain|`RECOVERY_REQUIRED`, `handled=false`|
|Saving the failure-disposition record also fails|Preserve the original failure, actual recovery state and secondary disposition failure|Entering `fail` does not establish successful disposition|

The case's split-storage repository does not yet restore committed ordinary stages automatically. The principle of version-guarded restore is unchanged, but this shows that a backend protocol must actually be implemented and verified before anyone relies on it. Recording reconciliation facts is failure disposition; restoring funds and ordinary records is transaction recovery. They are different things.

The tests also change an original contract's version after it was queried, and verify that the reversal cannot overwrite that later change. Even when split-storage funds are restored, earlier ordinary stages may remain. The system keeps the pending-recovery result instead of letting a direct retry hide it. The [case verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) documents the persisted outcomes.

## Business Reversal Is a New Activity

A business reversal undoes a *completed* activity for a business reason. It is not recovery from a technical failure. Petstore's return refund is written in SPP as its own quantum update, with the arrow pointing the other way:

```spp
quantum update refundReturnFunds(Buyer, Merchant, ReturnRefundAgreement) {
    merchant.cash -> buyer.wallet : returnRefundAgreement.refundAmount;
}
```

The refund has its own contract (`ReturnRefundAgreement`), its own eligibility checks, its own amount, which may be partial, and its own transaction and failure handling. The original payment stays in the history; the refund is added next to it.

A bank reversal works the same way. It finds the original transaction, checks eligibility and forms a new result. The original principal and interest components are restored as they were, not recalculated under today's rates. Cross-day rules, later dependent transactions, funds already paid out and external effects may limit eligibility. None of this applies to a technical rollback before the original commit.

## Compensation Requires Business Decisions

Some effects cannot be undone by a database. Goods that were consumed or shipped, or a message sent to another company, need a remedy that the parties agree on: what it contains, what triggers it and when it counts as done. Systems then execute, record and retry the agreed rules.

Automatic inverses and version-guarded restores do not decide on physical returns or substitute delivery. Database restoration cannot erase external effects, and a later version forbids forcing old values back.

## APP Converts Definite Technical Failures into Business Failures

A technical failure may become a business failure only when its outcome is definite and its business meaning is agreed. A unique-key write that was definitely rejected may become "number already taken". An optimistic-locking conflict may become "the information has changed; please confirm again". SPP then handles the result without seeing database error types. APP defines these mappings one by one, instead of turning every error into one rejection.

A timeout, a disconnection or a lost commit confirmation can happen after the commit. They mean that no definite answer arrived, not that the business failed. APP confirms the outcome before it returns success or rejection. Until then the uncertainty stays a technical recovery case, and no business compensation starts.

So the separation still lets failure information cross layers: definite, meaningful failures become business failures; uncertain ones are confirmed first.

## Evidence and Coverage

When a confirmation is lost, a stable request identity and a way to look up its result are essential. Appendix F separates the recovery paths that are implemented from the coordination and compensation cases that are still open.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](20-quantum-execution.md) · [Next Chapter](22-generation-and-runtime.md)
