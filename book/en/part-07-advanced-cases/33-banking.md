# Chapter 33 — Bank Deposits, Repayment Allocation and Reversal

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

The Petstore showed the method on a simple shop. The bank deposit case tests it on harder rules: who may deposit (admission), who must approve (authorization), how a deposit pays off debts (repayment allocation), interest, accounting entries and reversal.

This chapter uses the repository's [bank deposit case study](../../../demos/bank-deposit/README.md). All business logic is written in SPP, APP and PHY; the tools generate the production Java code. The tests only prepare inputs, call the generated services, check the outcomes and inject technical faults. The business rules and the demo configuration come from different sources, and the case does not claim to cover every policy of the original bank system.

## Two Cores in a Bank: the Ledger Core and the Service Core

A bank core system does two different jobs, and S++ separates them.

- The **ledger core** holds balances and applies every movement of value. It is made of quantum positions and quantum transfers, backed by the standard quantum store or by QService. It has one task: keep conservation and the bounds right, quickly. It knows only numbers. Currencies, exchange rates and the rule that a transfer stays within one currency belong to the service core; each currency of an account is a separate position in the ledger core.
- The **service core** holds everything else: customers, product terms, the contract life cycle, interest and fee calculation, rule checks and queries. Its services correspond to the service domains of a bank architecture such as BIAN. Because they only read facts and write ordinary records, they can run in parallel and scale out.

A deposit or a repayment is a scenario in the service core that ends in one quantum update on the ledger core. The chapters on quantum execution (Chapter 20) describe the ledger core; this chapter's rules about admission, authorization and allocation live in the service core.

## Facts That Look Alike but Mean Different Things

Many facts take part in a deposit: accounts, debts, product policies, the business date, authorization evidence, funding sources, processing plans and original transactions. Several of them are amounts:

- the **account balance**: money the customer has;
- the **interest-bearing amount**: the part of the balance that earns interest;
- **interest owed** and **principal owed**: what the customer owes the bank on an overdraft;
- **overdraft exposure**: how much credit the bank has extended.

They are all numbers in the same currency, but they answer different questions. Putting them into one field would make the rules impossible to check.

Different layers of the bank can also have different rules for the same amount. The front office may refuse a cash deposit of zero. The core calculation may still need to handle a zero amount on its repayment path. A rule in one layer is not a reason to delete a path in another. Service contracts must keep these differences between callers.

The case is organized into capability folders: accounts, eligibility, calculations, fees, accruals, postings, deposits and reversals. Each scenario has its own file and calls its queries, checks, calculations and updates directly. No single umbrella scenario hides all the steps. The [source guide](../../../demos/bank-deposit/docs/language-tour.md) lists the capabilities.

## Repayment Allocation and Where the Money Actually Goes

When a customer with an overdraft deposits cash, the deposit first pays off what the customer owes. Calculations split the deposit into explicit components: how much pays overdraft interest, how much pays collection interest (interest charged on overdue amounts), how much pays overdraft principal, and how much is left to add to the customer's interest-bearing balance. The scenario then applies the account changes and the accounting entries (postings). Eligibility and authorization checks are visible in the scenario; APP and PHY connect the queries and the storage.

The transfers are in one quantum update, `settleCashDeposit`:

```spp
quantum update settleCashDeposit(
    DepositAccount,
    CashSettlementAccount,
    InterestIncomeAccount,
    CollectionInterestIncomeAccount,
    CashDepositAgreement
) {
    if (cashDepositAgreement.interestBaseDelta >= 0) {
        cashSettlementAccount.balance -> depositAccount.interestBase : cashDepositAgreement.interestBaseDelta;
    } else {
        depositAccount.interestBase -> cashSettlementAccount.balance : -cashDepositAgreement.interestBaseDelta;
    }
    cashSettlementAccount.balance -> depositAccount.overdraftInterest : cashDepositAgreement.interestPaid;
    cashSettlementAccount.balance -> depositAccount.collectionInterest : cashDepositAgreement.collectionPaid;
    cashSettlementAccount.balance -> depositAccount.overdraftPrincipal : cashDepositAgreement.principalPaid;
}
```

The amounts owed are stored as negative quantum balances on the customer's account: an overdraft interest debt of 10 is `overdraftInterest = −10`. Paying it is a transfer from the cash settlement account into that position, which brings it back towards zero. The scenario's bounds make sure a payment never overshoots: `depositAccount.overdraftInterest: [null, 0]` means the debt position may never rise above zero, so the bank can never end up owing the customer through a debt field.

Take a cash deposit of 100 US dollars by a customer who owes 10 US dollars of overdraft interest. The calculation assigns 10 to interest and 90 to the interest-bearing balance. The transfers give:

```text
Cash settlement account          −100
Customer interest-bearing balance  +90
Customer overdraft interest owed   +10   (from −10 to 0: the debt is paid)
Total movement                       0
```

The cash arrived, and every unit of it went somewhere visible: 90 to the customer's balance and 10 to paying off the debt. Nothing was created or lost, and the debt is not counted twice, because paying the debt is the transfer itself.

![Figure 33.1 — A 100 USD cash deposit pays the debt first, then the balance](../figures/part-07-advanced-cases/33-deposit-allocation.svg)

*Figure 33.1 — A 100 USD cash deposit pays the debt first, then the balance.*

Recognising the 10 as the bank's interest income is a separate accounting step. This transfer does not do it. The deposit contract records the amounts paid and the internal accounts involved, and the postings provide the accounting evidence for the income.

Components need enough precision. If interest is computed to three decimal places by the agreed business formula, the database columns must not silently cut it to two. Any rounding must be a written business rule. Demo parameters must also be kept apart from rules traced to original sources.

## Prepare with Queries and Calculations, Then Settle in the Transaction

The [cash-deposit scenario](../../../demos/bank-deposit/src/main/spp/bankdeposit/deposit/bankdeposit-scene-depositCash.spp) first loads, in parallel, the customer account, its eligibility, the internal counterparty accounts and the accrual facts. It then checks ownership, eligibility and authorization, and calculates fees, repayment components, postings and accruals. Updates that must succeed or fail together are placed inside one explicit `transaction`.

Opening an account creates only zero balances; a cash deposit creates real movements. The cash settlement account and the bank's internal accounts that the contract refers to must also be opened before the first deposit.

Inside the transaction, quantum settlement comes first. Further calculations then prepare accrual and processing facts for the ordinary saves, which store the account details, the deposit contract and the postings. These calculations depend on each other, and the serial order of the scenario keeps those dependencies. Ordinary saves that may run in parallel still wait for the facts they need. The scenario states the complete business boundary; APP and PHY implement it on the real resources.

## Authorization Checks and Resuming After Approval

A large deposit may need a supervisor's approval. “Pending authorization” is a business outcome, not a technical error. The current case checks eligibility and decides whether authorization is required. It does not yet store pending requests, choose which domain handles authorization, or resume a request in another process.

A complete resumption flow would work like this: when the approval arrives, read the account again, check eligibility again (it may have changed while waiting), then run the deposit against the current facts. The existing checks are not yet that complete workflow. The case's [known issues](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/known-issues-latest.md) record this gap.

## Reversal Driven by the Original Transaction

A reversal cancels an earlier deposit, for example one entered by mistake. The [cash-reversal scenario](../../../demos/bank-deposit/src/main/spp/bankdeposit/reversal/bankdeposit-scene-reverseCash.spp) loads the original contract, the postings it produced and the current account facts. It checks who owned the original, which internal accounts the original contract recorded, whether reversal is allowed, and the posting evidence. It then derives the reverse movements from the components that were actually settled. If policies or the loan status changed since, the original amount must not be allocated again under the new rules.

Example: 100 US dollars is deposited, and later another 5 US dollars arrives. Reversing the first deposit must keep the later 5. It must not reset the account to its old snapshot. In the same way, the original contract records the fee and the internal accounts. The reversal uses those, not today's rates or today's account routing.

The contract keeps a snapshot of the postings that were settled. Before reversing, the system compares the actual postings with that snapshot. If an account, an amount or a record has been damaged, the reversal is rejected with a clear reason. Totals that happen to balance are not enough to proceed. Reversals on a later business day, accruals and current eligibility have their own checks and calculations.

A separate [read-only reversal preview](../../../demos/bank-deposit/src/main/spp/bankdeposit/reversal/bankdeposit-scene-previewCashReversal.spp) runs the same queries, checks and candidate calculations, but settles and stores nothing. It may show eight candidate posting lines; no accounting fact has changed. The real reversal checks the current facts again.

## The Same Failure Under Two Deployments

The case runs in two environments, as the Petstore does (Chapter 32).

In **develop**, all updates share one local database transaction. If saving the reversal postings fails, the quantum and ordinary changes roll back together. The original deposit stays unreversed, and the reversal can be retried once the outcome is confirmed.

In **testing**, quantum balances and ordinary records are in separate stores. The ordinary saves are run as a **Saga**: a sequence of separately committed steps, where a failure is handled by undoing the steps already done. After quantum settlement, some ordinary steps may already have committed. If a later posting save fails, the runtime can reverse the quantum funds, but ordinary facts that were already committed may remain. The case reports this honestly as `RECOVERY_REQUIRED` with `handled=false`. Getting the money back is not proof that the whole business activity was undone.

This is the implementation boundary discussed in Part IV, Chapter 21. The architecture allows automatic, version-guarded undo of ordinary updates, but not every repository and deployment supports it yet. The case's `fail` block saves a failure-disposition record. It records “this transaction moved no money” only after the system confirms `ROLLED_BACK` or `REVERSED`. A reconciliation record cannot replace real recovery.

The disposition record keeps the contract and the system failure information as they were at that moment. Later queries must still show the original cause, phase and recovery status, not current balances or links that changed since. If saving this record also fails, the original failure and the real recovery state must still be available.

## From Web Operations to Verification Evidence

The [Chinese-language deposit workbench](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/web-workbench.md) supports opening accounts, cash deposits, reversal previews, real reversals and accounting queries. The page only submits participants and shows results; it does not compute fees or repayment allocation itself. When the connection is lost, the page shows the outcome as unconfirmed. It does not resend the update automatically, and it does not present the entered balances or candidate postings as settled facts.

Verification covers real JDBC storage, rule test vectors, failures in both environments, concurrent contention, duplicate requests, restarts of independent processes and browser flows. See the [latest verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) and Appendix F for configurations, batches and limits. Three items remain open and are documented in the [completion audit](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/completion-audit.md): Saga recovery of ordinary saves, complete authorization resumption, and automatic resolution of unknown settlement outcomes.

Complex business becomes manageable when rules, facts, processing plans, settlement and recovery are each written down separately and then connected through scenarios. The existing evidence supports the paths it tested. Running the original COBOL program and results confirmed by a bank are stronger, separate levels of evidence. Test counts alone cannot prove business equivalence.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](../part-06-petstore/32-validation-and-performance.md) · [Next Chapter](34-migration.md)
