# Double-entry ledger system design: build around conservation invariants

A payment service can update two balances and still lose track of money. What happens when a request is retried, a process crashes halfway through posting, or two withdrawals compete for the same available funds? A double-entry ledger system design makes the accounting effect explicit, then gives the database and tests concrete rules to enforce.

## 1. Start with the debit and credit invariant

Every posted journal transaction must balance within its accounting boundary and unit of account. For each currency represented in that transaction:

```text
sum(debit amounts) = sum(credit amounts)
sum(signed postings) = 0   # debit positive, credit negative
```

For example, consider a wallet operator moving $40 from Alice's wallet liability to Bob's wallet liability. Both balances are amounts owed by the operator.

| Account | Debit | Credit |
|---|---:|---:|
| Alice wallet liability | $40 | — |
| Bob wallet liability | — | $40 |
| Total | $40 | $40 |

Alice's liability decreases and Bob's increases. Debit does not universally mean money arriving: assets normally increase with debits, liabilities with credits. A compound journal may have several postings, but its totals still match.

Never sum dollars, euros and reward points as if they were interchangeable. These wallet amounts are illustrative, not customer or performance data. Model exchange as coordinated, separately balanced legs with explicit rates, fees and rounding rules. See [TigerBeetle's data model](https://docs.tigerbeetle.com/coding/data-modeling/) and [Modern Treasury's ledger guarantees](https://docs.moderntreasury.com/ledgers/docs/ledgers-guarantees) for examples of partitioned accounting and balancing.

## 2. Model a double-entry ledger database

A useful starting schema separates accounts, business transactions and individual postings:

| Record | Representative fields |
|---|---|
| Account | account_id, ledger_id, unit, normal_side, status |
| Journal | journal_id, ledger_id, operation_key, recorded_at, effective_at, status, original_journal_id |
| Posting | posting_id, journal_id, account_id, side, amount_minor |
| Balance projection | account_id, posted_debits, posted_credits, reserved_outgoing, revision |

Use fixed-scale decimal or integer quantities with explicit unit precision. Avoid binary floating-point arithmetic for exact monetary postings; define rounding and overflow policies. Enforce positive posting magnitudes, valid sides, matching ledger and unit, and referential integrity. In this example, the account supplies the posting's unit.

The journal is the atomic accounting boundary. Derive posted balances from committed entries, including opening entries; treat stored totals as reconstructable projections. A debit-normal account's posted balance is cumulative debits minus cumulative credits; a credit-normal account uses the opposite sign. Keep event time distinct from posting time so late-arriving activity can be audited.

Martin Fowler's [Accounting Entry pattern](https://martinfowler.com/eaaDev/AccountingEntry.html) is a useful introduction to entries and their classification.

## 3. Make retries idempotent

A timeout does not tell a caller whether a payment committed. Require a stable operation key chosen before submission (see [Modern Treasury’s idempotency and atomic-write guarantees](https://docs.moderntreasury.com/ledgers/docs/ledgers-guarantees) for an example). Scope uniqueness to the ledger (or an explicitly defined tenant and operation namespace), and store a fingerprint of the normalized business request.

For an identical retry, return the previous committed outcome without inserting another journal. Reject the same key with different economic parameters. Enforce uniqueness and record the outcome with the postings in the same database transaction, not through a separate best-effort cache. Specify the retention horizon and behavior for failed attempts. If the outcome remains uncertain, reconcile before resubmitting with a new key.

When notifying another service, persist a delivery event in the local transaction and make consumers deduplicate. A balanced local journal alone does not guarantee that a remote payment occurred.

## 4. Preserve the history: reversal versus correction

Posted accounting effects should not be silently overwritten. Suppose the wallet transfer above was $40 but should have been $35.

- Full reversal: debit Bob and credit Alice $40; then post the intended $35 transfer.
- Difference correction: debit Bob and credit Alice $5, with an explicit reference to the erroneous journal.

Both produce the same net movement in this simplified example, but different histories. Select the method according to business policy, closed periods and downstream reporting requirements. A reversal is not necessarily a refund through an external network. Prevent repeated or excessive reversals and record the reason, authorization and effective date.

Fowler's draft patterns distinguish [reversal adjustments](https://martinfowler.com/eaaDev/ReversalAdjustment.html) from [difference adjustments](https://martinfowler.com/eaaDev/DifferenceAdjustment.html).

## 5. Enforce balance checks under concurrency

Suppose Alice has $50 available and two independent requests each try to spend $40. Each request might balance its own debit and credit, yet accepting both violates the no-overdraft rule. The ledger conservation invariant and the account availability invariant are different checks.

For a relational implementation, lock affected account rows in a consistent order, calculate availability from current committed state and outstanding reservations, then insert all postings, update projections and commit together. Every writer must follow the same protocol. Alternatively, use serializable transactions with whole-transaction retries on serialization failures, as described in [PostgreSQL's isolation documentation](https://www.postgresql.org/docs/18/transaction-iso.html). Do not retry external side effects as part of a database transaction.

Pending authorizations need a separate lifecycle: reserve capacity, capture it, release it or expire it. Avoid deducting a reservation twice when capture posts. [TigerBeetle's two-phase transfer documentation](https://docs.tigerbeetle.com/coding/two-phase-transfers/) illustrates such a reservation lifecycle.

## 6. Check invariants automatically

Make balancing a write-time requirement, not just a nightly report. Ordinary PostgreSQL row-level CHECK constraints cannot enforce arbitrary sums across postings ([constraint documentation](https://www.postgresql.org/docs/18/ddl-constraints.html)). Use a controlled posting routine or properly designed commit-time validation, with permissions that prevent bypasses and concurrency controls protecting the entire journal.

For an independent audit of posted journals, an illustrative query using the schema above (not a complete posting validator) is:

```sql
SELECT j.journal_id, a.unit
FROM journal j
JOIN posting p ON p.journal_id = j.journal_id
JOIN account a ON a.account_id = p.account_id
WHERE j.status = 'POSTED'
GROUP BY j.journal_id, a.unit
HAVING SUM(CASE p.side WHEN 'DEBIT' THEN p.amount_minor
                       ELSE -p.amount_minor END) <> 0;
```

Expect no rows. This diagnostic assumes valid non-null sides, amounts and references; separately detect empty journals, wrong-ledger postings and missing references. Run audits against a consistent snapshot. Recompute balances and compare them with projections. Test duplicate requests, concurrent overdraft attempts, failed commits, rounding, reversals and reservation races. Reconcile against external settlement evidence.

A balanced but duplicated or misclassified journal can still be wrong. Conservation is necessary, not sufficient.

## 7. Express transfers as conserved quantities in a business language

S++ represents balances as conserved quantities. Its [public examples](/examples/) document that an arrow transfer subtracts and adds the same quantity together, or does neither: the transfer itself cannot create or lose value. Here is a complete wallet transfer in the same terms as the example above. The business source is one file; a separate application file maps `Wallet` to a table.

```spp
domain wallets;

Entity Wallet { String code; quantum long cash; }
Role Origin short origin;
Role Dest short dest;
take Wallet as Origin;
take Wallet as Dest;

Contract Transfer short transfer { String from; String to; long amount; }

atomic calculate selectWallets(Transfer, Origin, Dest) {
    origin.code = transfer.from;
    dest.code = transfer.to;
}

quantum update moveCash(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
}

Scenario transferCash(Transfer, Origin, Dest) {
    selectWallets;
    findOrigin; findDest;
    identify(origin); identify(dest);
    transaction {
        moveCash bounds { origin.cash: [0, null]; };
    }
}
```

Validate and choose the amount before the transaction; each arrow expresses one source, one destination and one quantity. The caller's bound requires the source position to remain non-negative at settlement, not just at an earlier read, so two competing withdrawals cannot both pass on a stale balance. The [bank deposit demonstration](/demos/) shows calculation, settlement bounds and recovery handling in a larger scenario.

In the [open S++ credit card platform](/credit-card/), credit capacity and money are modeled as separate conservation spaces. A hold or release moves capacity, while a monetary posting moves value in the money space. A business reversal uses a reverse transfer and preserves its own evidence. It is not the same as aborting an uncommitted transaction or resolving an uncertain external payment. Conservation does not by itself prove correct account selection, authorization, idempotency, accounting classification or distributed recovery.

## FAQ

**What is a double-entry ledger?**  
A record of economic activity in which each journal's debit and credit totals agree within its accounting unit.

**Can I use PostgreSQL for a double-entry ledger database?**  
Yes, with a carefully designed atomic posting path, constraints, concurrency control and reconciliation. A table definition alone is insufficient.

**What is a ledger conservation invariant?**  
A rule requiring a balanced accounting effect for every committed journal, or a zero net change in a defined closed quantity-transfer model. The accounting boundary and units must be explicit.

**How do I prevent a duplicate payment?**  
Use a durable unique operation key and atomic result recording; independently reconcile any remote payment outcome.

**Does balanced accounting prove that a payment is correct?**  
No. Authorization, account selection, amount, availability, timing and external settlement must also be verified.
