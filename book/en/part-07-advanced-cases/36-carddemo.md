# Chapter 36 — Case Study: AWS CardDemo (COBOL, CICS, VSAM, Db2)

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

AWS CardDemo is a public COBOL sample of credit-card processing (Apache-2.0). It applies the legacy-language route of Chapter 34 to batch jobs, CICS online flows and Db2 programs. The public material is in the repository's [CardDemo directory](../../../demos/carddemo/README.md) and its [report](../../../demos/carddemo/REPORT.md).

## Source System and Scale

The upstream is pinned at commit `59cc6c2f`. Its tracked files contain 44 COBOL sources (30,175 physical lines; 25 use `EXEC CICS`, 12 are core batch), 62 copybooks, 55 JCL members and 21 BMS maps. Data lives in VSAM key-sequenced files and, for an extension, in Db2 tables.

The published conversion covers 34 programs: the 12 core batch jobs and 22 online flows, three of which use Db2. These 34 programs have 25,640 COBOL lines and use 52 copybooks with 9,315 lines. Three IMS authorization programs are delivered as rule specifications only, because no IMS runtime is available for the oracle. After the public summary, a 35th program, the date-validation utility CSUTLDTC, was converted in the working repository (94 cases, 0 differences).

## Approach

Each program received a rule card and an S++ skeleton generated from its AST. The specialised model drafted S++ from them; the lead corrected the draft, and the per-program record states which parts were kept (in COACTUPC, for example, the draft mixed in Java and was rewritten). Money is integer cents with legacy field widths made explicit; outcomes are enums; balance effects are quantum transfers. A small adapter per program supplies what the original receives from files and the 3270 terminal: keyed access, fixed-width records and screen text. Adapters are migration scaffolding and are not counted as S++.

## Verification

The oracle is the original program compiled with GnuCOBOL 3.1.2 (IBM dialect, Berkeley DB indexed files, frozen clock), with OCESQL and PostgreSQL 14 for the Db2 programs. Our conversion toolkit was tried first for each online program; where it could not yet process one, the GnuCOBOL path was used and the converter defect was recorded. For every case the harness compares output records, file after-images, COMMAREA bytes, exit status and abend class.

|Evidence|Result|
|---|---|
|Differential cases, 34 programs|2,693 cases, 0 differences|
|Native `.spptest` suites exported from the archived runs|115 files, 3,481 tests, all pass|
|Case IDs with a complete native projection|2,652 of 2,693 (13 partial, 28 none)|

Source defects are reproduced, not fixed. In the daily transaction report (CBTRN03C) the last amount is added twice at end of file; in the interest job (CBACT04C) the last account group's totals are not rolled forward. Each such behaviour is listed per program and covered by cases. The fixtures are synthetic and finite: this is differential evidence, not a proof, and z/OS record framing and real CICS/IMS behaviour are outside it.

## What the S++ Looks Like

The daily posting job (CBTRN02C, 731 COBOL lines, 102 S++ lines) decides the outcome in a calculate and moves four balances in one quantum update:

```spp
quantum update postMovements(PostingFacts, PostingPlan, PostingLegs) {
    if (PostingPlan.balanceDelta < 0) {
        PostingFacts.balance -> PostingLegs.clearing : -PostingPlan.balanceDelta;
    } else {
        PostingLegs.clearing -> PostingFacts.balance : PostingPlan.balanceDelta;
    }
    // the same pattern for cycleCredit, cycleDebit and categoryBalance
}

Scenario serial postCardTransaction(PostingFacts, PostingPlan, PostingLegs) {
    decidePosting;
    if (PostingPlan.outcome == PostingOutcome.Posted) {
        transaction {
            postMovements bounds { PostingFacts.balance: [null, null]; /* ... */ };
        }
    }
}
```

The bill payment flow (COBIL00C, 572 COBOL lines, 77 S++ lines) keeps the whole decision chain in one calculate. The order of the branches is the order of the original checks:

```spp
atomic calculate planBillPayment(BillPaymentFacts, BillPaymentAccount, BillPaymentPlan) {
    if (!BillPaymentFacts.accountIdPresent) {
        BillPaymentPlan.outcome = BillOutcome.MissingAccountId;
    } else if (BillPaymentFacts.confirmation == BillConfirmation.No) {
        BillPaymentPlan.outcome = BillOutcome.Cancelled;
    } else if (BillPaymentFacts.lookup == BillAccountLookup.NotFound) {
        BillPaymentPlan.outcome = BillOutcome.MissingAccount;
    } else if (BillPaymentAccount.balance <= 0) {
        BillPaymentPlan.outcome = BillOutcome.NothingDue;
    } else {
        BillPaymentPlan.outcome = BillOutcome.AttemptPayment;
        BillPaymentPlan.amount = BillPaymentAccount.balance % amountModulus;
    }
}
```

The excerpt omits three branches, the initial assignments, the transaction-number line and the modulus constants that reproduce the legacy field widths. The payment itself is a one-line quantum update, `BillPaymentAccount.balance -> BillPaymentLeg.clearing : BillPaymentPlan.amount;`.

## Size and Structure

|Side|Files|Physical lines|
|---|---:|---:|
|COBOL programs (34)|34|25,640|
|Copybooks they use|52|9,315|
|S++ business code|32|3,422: 2,219 logic (scenarios, calculations), 949 definitions (entities, roles, contracts, enums), 254 blank|
|APP/PHY platform configuration, counted separately|11|268|

Structure changed more than size. COBOL paragraphs that move records field by field, check file status and format screens became adapter or APP concerns; what remains in S++ is the decision order, the amounts and the transfers. Three indexed listing programs share one 25-line S++ file, configured in APP for one or two output passes.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](35-design-review.md) · [Next Chapter](37-genapp.md)
