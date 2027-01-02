# Chapter 19 — Transaction Boundaries, Locking and Failure Handling

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

"These changes must hold together" is a business requirement. Which database, which lock and which protocol make them hold together is implementation. S++ splits the two. SPP marks the boundary with `transaction { }`. APP chooses the strategy. PHY supplies the real resources. The compiler generates a plan that connects them.

Petstore's order payment shows a boundary:

```spp
Scenario payShopOrder(Buyer, Merchant, ShopOrder, PaymentAgreement) {
    checkBuyerCredential;
    initializePaymentAgreement;
    configureMerchantLookup;
    parallel {
        findBuyer;
        findMerchant;
    }
    identify(buyer);
    identify(merchant);
    findShopOrder;
    identify(shopOrder);
    checkOrderOwner;
    checkPaymentEligibility;
    preparePayment;
    preparePaymentAgreementReceipt;
    transaction {
        transaction REQUIRED {
            payOrderFunds bounds {
                buyer.wallet: [0, null];
                merchant.cash: [0, null];
            };
        }
        updateShopOrder;
        insertReceipt(paymentAgreement.receipt);
    }
}
```

Everything before `transaction` reads, checks and calculates. Nothing is written yet. Inside the boundary there are three changes: the quantum update `payOrderFunds` moves money from the buyer's wallet to the merchant, `updateShopOrder` marks the order paid, and `insertReceipt` stores a receipt. The business rule is simple: all three happen, or none of them does. The rest of this chapter explains how the runtime keeps that promise and what happens when it cannot.

## Ordinary Updates Use Optimistic Locking

When a query loads a participant, the runtime keeps its baseline revision (Chapter 18). After the scenario has calculated and checked, a built-in update writes only if the row still has that revision. If another request changed the row in the meantime, the update reports a conflict instead of overwriting it. APP decides whether to retry or how to recover.

Example: two requests read the same customer profile. The first changes the address and saves. The second changes the phone number, but it still holds the old address. Its save must detect the changed revision. Otherwise it would write the whole old profile back and silently undo the new address. This is *optimistic* locking: no lock is held while the scenario reads and calculates, and competition is checked only at the moment of writing.

The finds that load participants are plain snapshot reads, inside or outside a transaction. They take no row locks. Locks are taken later, once per transaction. So two scenarios that find the same positions in opposite order cannot deadlock in the database before they reach the quantum step.

|Queried Facts|What Protects Them|
|---|---|
|Ordinary participant|The write locks the row and compares the revision token read at the find. A concurrent change can produce `PERSISTENCE_VERSION_CONFLICT`. See the step retry rules below.|
|Quantum facts|No ordinary read lock. The transaction locks every position it moves in one sorted order, by attribute and then position key, and checks bounds at settlement|
|Participant with ordinary and quantum facts|Ordinary facts are protected by the revision compare at the write; quantum facts by the sorted settlement lock|
|Query the APP declares `locked`|Keeps its row lock, because the application asked for it; declare it only on one scalar key|

SPP has no `select for update`. The runtime locks at the write and at settlement, not at the find. Locking an ordinary record does not lock the wallet's quantum facts. The [transaction reads reference](../../references/spp-transaction-reads.md) describes the earlier read-locking design; this chapter reflects the current rule.

## Bounded Automatic Retry

An eligible serial step reads from a repository and ends in a top-level `REQUIRED` transaction. The transaction makes a versioned write or a quantum transfer. There is no independent commit inside the transaction. On `PERSISTENCE_VERSION_CONFLICT` or `QUANTUM_BOUND_REJECTED` from the transfer's own bound check, the runtime can read the facts again, recompute the plan and run that step again. In native code the runtime restores the step inputs before retrying. Earlier commits stay in place.

A native retry requires a confirmed `ROLLED_BACK` outcome and no suppressed failures. A business check that raises `QUANTUM_BOUND_REJECTED` by name does not trigger a retry. The APP setting `@optimisticRetry` allows three retries by default. Zero turns them off. If the bound still fails when the retries run out, the caller gets the last rejection. See Appendix H for the keys.

## LOCAL: One Resource, One Commit

Petstore's develop environment selects the LOCAL mode in its APP:

```app
transactions {
    mode: LOCAL;
    resource: shopRecordsResource;
    ordinaryUpdates: PARALLEL;
}
```

LOCAL means that all domains of the application run in one JVM and share one database resource: the same database, schema and connection. The quantum positions and the ordinary tables live in that one resource. So in `payShopOrder` the wallet transfer, the order update and the receipt insert enter one local database transaction. If the receipt insert fails, the database rolls back the transfer and the order update too. Nobody has to write recovery code, because nothing was committed.

A LOCAL transaction that moves no quantum commits as a plain JDBC transaction on the shared resource. A quantum transfer in LOCAL also needs that shared resource.

Two cautions. The same database *name* does not prove a shared connection. And separate processes do not get LOCAL just because they reach one database. Compilation and startup check the actual resource identities and refuse a LOCAL plan they cannot honour.

## Quantum First Inside a Boundary

Inside a boundary the compiler schedules the quantum updates before the ordinary updates. In `payShopOrder`, `payOrderFunds` runs first. `updateShopOrder` and `insertReceipt` run after it, and with `ordinaryUpdates: PARALLEL` they may run at the same time.

This order is safe because of an S++ rule: built-in ordinary updates contain no query, calculation or check. They only write facts that the scenario has already prepared. Writing the order row cannot change how much money moves, and the transfer does not read the order row. The order is also useful: the step most likely to fail, a wallet bound, runs first. If the wallet is short, nothing else is attempted.

Quantum deltas may also be merged or reordered with each other, but only within the rules of one command and its settlement (Chapter 20). "Quantum first" describes the order of phases. In LOCAL, all phases still commit together at the end.

## Prepare Quantum Inputs Before the Boundary

Inside a boundary nothing is calculated before a quantum update. The compiler reports `CALC_BEFORE_QUANTUM` for a calculation that runs before a quantum update on the same path inside the transaction. It is a migration warning by default; `-Dspp.rule.CALC_BEFORE_QUANTUM=error` makes it a compile error, and new code should treat it as one. Reading reference or configuration data, such as a fee rate or an asset identifier, needs no lock and no calculation, so a query may stay inside the boundary ahead of the update. The reads and calculations that produce a transfer's amount run before `transaction {`, as in `payShopOrder` above, where `preparePayment` runs outside. A refund follows the same pattern:

```spp
Scenario refundShopOrder(Buyer, Merchant, ShopOrder, RefundAgreement) {
    findShopOrder;
    identify(shopOrder);
    findBuyer;
    identify(buyer);
    findMerchant;
    identify(merchant);
    calculateRefund;
    transaction {
        refundOrderFunds bounds {
            merchant.cash: [0, null];
        };
        updateShopOrder;
    }
}
```

The quantum positions are the most contended data in the system. Every step inside the boundary before the transfer would keep them waiting longer. So the boundary starts with the transfer, and the ordinary writes that must commit with it follow it.

Every bound is checked at settlement against the authoritative value. Stores that support balance-dependent amounts compute them during execution (Chapter 20). Suppose the merchant spends some of the cash after `calculateRefund`. If the refund would now take the cash below zero, the transfer is refused. After a clean rollback, an eligible step can read the facts and calculate the refund again within the retry limit. This retry takes place inside the original call.

A calculation followed by a quantum update on the same path within a transaction raises `CALC_BEFORE_QUANTUM`. The compiler treats this as a warning by default and as an error with `-Dspp.rule.CALC_BEFORE_QUANTUM=error`. Move input preparation before the boundary. A calculation that uses settled facts belongs after the final quantum update.

## Split Storage: Phases and Reverse Transfers

When quantum positions are held in QService and ordinary tables are held in an application database, the two resources commit separately. The plan runs in *phases*:

1. The quantum group settles and commits in QService. The money has moved.
2. The ordinary updates commit in their own database.

Suppose step 2 fails: the order database rejects `insertReceipt`. The transfer of step 1 is already committed, and a later ordinary rollback cannot undo it. For a compensable transfer the runtime attempts a reversal. It submits the opposite transfer, `merchant.cash -> buyer.wallet` with the same amount, under the original request’s identity. Check the outcome before reporting that the money is back. The scenario contains no code for this. There is no undo log of old balances; the reversal is just another conserved transfer (Chapter 21 explains why this keeps later activity intact).

![Figure 19.1 — One boundary, two deployments: LOCAL commit versus phases with a reverse transfer](../figures/part-04-consistency-and-execution/19-local-versus-phases.svg)

*Figure 19.1 — One boundary, two deployments: LOCAL commit versus phases with a reverse transfer.*

If several ordinary phases commit one after another, each in its own local transaction, the plan is a *saga*: a sequence of local transactions in which every committed step has a compensating step that undoes it. On failure the compensations run in reverse order. Chapter 21 shows how APP declares them.

A plan must state which recovery each phase has. A combination that has no recovery should be rejected at build or startup, not patched with invented compensation. Joint success across phases is weaker than an atomic commit in one resource, and the result reports which phases committed.

### Mixed transactions in S++ Community

In a single process, the generated plan settles quantum transfers first. A calculation such as `confirmPetReservation` can then prepare the next ordinary write. LOCAL and XA stages on the same JDBC data source share one local transaction that commits last. AT writes on that resource join it. Community rejects a LOCAL or XA group that would need a second data source. A single-resource AT or XA block uses a local JDBC transaction. If the AT or XA block requires writes through a second data source, the SDK reports `SPP_XA_MULTI_DATASOURCE`. This can surface during deployment validation when resources are known, or at the call that attempts the conflicting write. Use one data source for the block or configure an S++ Enterprise transaction coordinator such as Seata or DTM.

For each independently committed AT or SAGA stage, generated writes capture the stored row under lock before its first change and read it again just before commit. These images live only in the request. On a definite failure, the plan rolls back open work, restores committed stages and rows in reverse order, and attempts to reverse compensable quantum transfers. It leaves irreversible writes to business failure handling.

If another writer has changed a row since commit, recovery preserves that change and reports `AT_COMPENSATION_CONFLICT` or `SAGA_COMPENSATION_CONFLICT` with outcome `UNKNOWN`. An uncertain commit also requires reconciliation. Request-local images cannot recover a process crash. Chapter 21 describes the separate Enterprise compensation rules.

PHY selects the quantum execution mode. S++ Community runs in one process and keeps business data and quantum positions in the application database through the standard quantum store. Distributed deployments use QService in memory mode or Disk edition, or TCC when each domain must keep its own database. Chapter 20 describes these execution modes.

## Nested Boundaries

`REQUIRED` joins the boundary that is already open. Ending the inner block does not commit anything by itself. In `payShopOrder`, the inner `transaction REQUIRED { payOrderFunds ... }` marks a logical scope for the payment. The payment does not commit before the order update; it commits with the outer boundary.

`REQUIRES_NEW` opens an independent transaction that commits on its own. It does not join the outer recovery chain. Example: an account opening that must stay valid even if the rest of the request fails. If the outer transaction later fails, the opened account remains, and the business must decide what to do with it. Appendix E lists which propagation modes each example backend supports.

A `NESTED` quantum block has its own conservation boundary. It settles inside its savepoint and must conserve value within the block. A failed block reverses its own transfers. After a successful block, the outer transaction takes responsibility for reversing those transfers if the outer transaction later fails.

Two sibling boundaries in one scenario are independent too. The reservation example later in this chapter saves the acceptance in a first transaction, then reserves stock in a second one.

## Business Rejection and Technical Failure

SPP has no `try`, `catch` or `throw`. A business condition is an explicit check. A failing check leaves its enclosing block; at transaction level it rolls back the transaction. `breakTransaction` rolls back from any depth (Chapter 15). Technical failures, such as a lost connection or a timeout, follow a policy that APP defines and the runtime and PHY carry out.

Keep the two apart. A database error does not prove that an order is absent. A payment timeout does not prove that settlement failed: the money may have moved and only the answer was lost. APP must confirm an uncertain outcome before any retry or business decision. Generated Java and the runtime may use exceptions internally; SPP never sees them. See [participant execution](../../references/spp-participant-execution.md).

## Business Failure: What Should Happen Next?

When a business condition turns out to be false after some results already exist, the business must decide what happens to those results. Different businesses choose differently.

Insufficient stock may lead to waiting for a restock, or to cancellation and refund. The framework can confirm what was reserved and what was paid, but it cannot choose for the parties. `transaction { ... } fail { ... }` states the business response. Technical rollback and recovery run first; then the `fail` block receives the facts of the failure. Any saves in `fail` use a new, explicit transaction.

|Failure|Decision Required from Business Developers|
|---|---|
|Admission rejects before changes|Reject with reason; do not refund a debit that never happened|
|Inventory held but later business validation rejects|Whether to cancel, releasing the actual reservation if canceled|
|Payment settled but fulfillment impossible|Keep payment for later handling, or cancel, refund and release holds|
|Application independently accepted but approval rejected|Keep for retry or mark rejected/canceled, and decide fee treatment|
|Goods delivered but later business cannot finish|Return, refund or another remedy; state changes do not return physical goods|

The runtime rolls back open work and can reverse a committed transfer in a split transaction. There is an exception in native code. Suppose a bound hosted push commits and the same block also runs another update. If the block fails, the push stays in effect. The trace records `HOSTED_PUSH_NOT_REVERSED`. The outcome is `UNKNOWN` and the recovery status is `RECOVERY_REQUIRED`. Check what the push changed before reporting a reversal.

The business still decides on cancellation, release or continued fulfilment. A later partial refund or fee is a new activity. It does not erase the original payment history.

The layers stay separate here too. Whether a refund is allowed, and for how much, is SPP. What to do when executing the refund times out is APP: confirm, retry, recover. A timeout is not a business rejection.

## Example: Keep an Accepted Reservation and Record the Rejection

Petstore saves the acceptance of a reservation before it reserves stock. With ten pets available and eleven requested, the acceptance exists but the reservation cannot settle. The scenario keeps the reservation number and records a rejection for insufficient stock. From the [actual scenario](../../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp), without the first checks:

```spp
transaction { insertPetReservationAgreement; }
prepareReservationInventory; findStockLine; identify(stockLines);
transaction {
    reserveRequestedInventory bounds {
        stockLines.available: [0, null]; stockLines.reserved: [0, null]; };
    confirmPetReservation; updatePetReservationAgreement;
} fail {
    if (ResultInfo.failure.recoveryStatus == "ROLLED_BACK" || ResultInfo.failure.recoveryStatus == "REVERSED") {
        findStockLine; identify(stockLines);
        rejectPetReservation;
        transaction { updatePetReservationAgreement; }
    }
}
```

What happens, step by step:

1. The first transaction saves the acceptance and commits. A later failure does not delete it.
2. The second transaction tries to move 11 from `available` to `reserved`. The bound `available: [0, null]` fails, because 10 − 11 is below zero.
3. The runtime rolls back the uncommitted effects of that transaction. If a compensable quantum phase had already committed in split storage, recovery would require a confirmed reversal.
4. Before calling `fail`, the native runtime sets `ResultInfo.failure.recoveryStatus`. On confirmed rollback or reversal it restores the scenario participants in place to their transaction-entry values, except for `ResultInfo` itself. The handler can also run with `RECOVERY_REQUIRED`, when it cannot assume the participants were restored. This handler acts only on `ROLLED_BACK` or `REVERSED`.
5. Once recovery is confirmed, it reads the stock again, calls `rejectPetReservation` and saves the agreement in a fresh transaction, outside the failed one.

![Figure 19.2 — An accepted reservation survives a failed stock reservation](../figures/part-04-consistency-and-execution/19-reservation-fail.svg)

*Figure 19.2 — An accepted reservation survives a failed stock reservation.*

The [rejection calculation](../../../demos/petstore/src/main/spp/petshop/reservation/petshop-35-reservation.spp) marks the reservation REJECTED. It uses the recovered stock and the requested quantity to tell INSUFFICIENT_STOCK apart from RESERVATION_NOT_COMPLETED. Ten available against eleven gives the same reservation number, the insufficient-stock reason and unchanged stock: 10 available, 0 reserved. If stock was sufficient but a later ordinary save failed, the reason is reservation not completed.

The `fail` block does not add the stock back by hand. Rollback or automatic reversal does that. `fail` only expresses the business choice: keep the acceptance and record a final rejection.

If the outcome is unknown, the status is `RECOVERY_REQUIRED`, and this example does not record a rejection. A `fail` block may record facts that are pending verification, but the technical failure still goes to APP. Running `fail` does not mean the failure is recovered. After successful handling the status stays FAILED with handled set to true; the original transaction does not turn into a success. Today `fail` is supported on an outer transaction in a serial scenario; with several input contracts, write `fail(targetContract)`. See [failure and system results](../../references/spp-transaction-failure-handling.md).

## Technical Recovery and Actual Results

APP defines how the original request is confirmed, which retries are allowed, which recovery tasks are stored durably and when a case is escalated to people. A timeout alone never triggers a cancellation or a refund. Compensation follows the same rule: confirm the real effect and prevent duplicates before reporting it complete.

A failed request can mean three different things: nothing committed, some phases committed, or the outcome is unknown. Example: the front end sends `payShopOrder` and the HTTP call times out. The settlement and recovery records, looked up by the request's identity, tell which of the three happened. The HTTP error alone does not prove that everything rolled back.

Explicit boundaries and checked deployment capabilities turn "these changes hold together" into a promise the system can keep. Appendices D and F state the detailed support.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](18-facts-and-storage.md) · [Next Chapter](20-quantum-execution.md)
