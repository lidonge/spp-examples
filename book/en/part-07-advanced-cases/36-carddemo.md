# Chapter 36 — Case Study: AWS CardDemo (COBOL, CICS, VSAM, Db2)

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

AWS CardDemo is a public COBOL sample of credit-card processing (Apache-2.0). It applies the legacy-language route of Chapter 34 to batch jobs, CICS online flows and Db2 programs. The public material is in the repository's [CardDemo directory](../../../demos/carddemo/README.md) and its [report](../../../demos/carddemo/REPORT.md).

## Source System and Scale

The upstream is pinned at commit `59cc6c2f`. Its tracked files contain 44 COBOL sources (30,175 physical lines; 25 use `EXEC CICS`, 12 are core batch), 62 copybooks, 55 JCL members and 21 BMS maps. Data lives in VSAM key-sequenced files and, for an extension, in Db2 tables.

The published conversion covers 44 programs: the 12 core batch jobs and 22 online flows, three of which use Db2 (34 programs, 25,640 COBOL lines), and ten further programs added later, each with its own difftest suite and 0 differences (4,535 COBOL lines). Together the 44 programs have 30,175 COBOL lines and use 59 copybooks with 10,467 lines. The ten added programs are: the three IMS authorization programs, the IMS batch utilities (PAUDBUNL, DBUNLDGS, PAUDBLOD, CBPAUP0C), the date-validation utility CSUTLDTC, the wait utility COBSWAIT and the Db2 batch COBTUPDT. The IMS programs run against a DL/I call shim in the oracle, because no IMS runtime is available. All line counts below cover the 44 programs, counted by the same rule on both sides (physical lines of whole COBOL programs against the S++ files that hold their rules).

## Approach

Each program received a rule card and an S++ skeleton generated from its AST. The specialised model drafted S++ from them; the lead corrected the draft, and the per-program record states which parts were kept (in COACTUPC, for example, the draft mixed in Java and was rewritten). Money is integer cents with legacy field widths made explicit; outcomes are enums; balance effects are quantum transfers. A small adapter per program supplies what the original receives from files and the 3270 terminal: keyed access, fixed-width records and screen text. Adapters are migration scaffolding and are not counted as S++.

## Verification

The oracle is the original program compiled with GnuCOBOL 3.1.2 (IBM dialect, Berkeley DB indexed files, frozen clock), with OCESQL and PostgreSQL 14 for the Db2 programs. Our conversion toolkit was tried first for each online program; where it could not yet process one, the GnuCOBOL path was used and the converter defect was recorded. For every case the harness compares output records, file after-images, COMMAREA bytes, exit status and abend class.

|Evidence|Result|
|---|---|
|Differential cases, 44 programs|3,558 cases, 0 differences|
|Native `.spptest` suites exported from the archived runs|146 files, 4,404 tests, all pass|
|Case IDs with a complete native projection|3,467 of 3,558 (13 partial, 78 none)|

Source defects are reproduced, not fixed. In the daily transaction report (CBTRN03C) the last amount is added twice at end of file; in the interest job (CBACT04C) the last account group's totals are not rolled forward. Each such behaviour is listed per program and covered by cases. The fixtures are synthetic and finite: this is differential evidence, not a proof, and z/OS record framing and real CICS/IMS behaviour are outside it.

## What the S++ Looks Like

The daily posting job (CBTRN02C, 731 COBOL lines, 102 S++ lines) decides the outcome in a calculate and moves four balances in one quantum update:

```spp
quantum update postMovements(PostingFacts, PostingPlan, PostingLegs) {
    if (postingPlan.balanceDelta < 0) {
        postingFacts.balance -> postingLegs.clearing : -postingPlan.balanceDelta;
    } else {
        postingLegs.clearing -> postingFacts.balance : postingPlan.balanceDelta;
    }
    // the same pattern for cycleCredit, cycleDebit and categoryBalance
}

Scenario postCardTransaction(PostingFacts, PostingPlan, PostingLegs) {
    decidePosting;
    if (postingPlan.outcome == PostingOutcome.POSTED) {
        transaction {
            postMovements bounds { postingFacts.balance: [null, null]; /* ... */ };
        }
    }
}
```

The bill payment flow (COBIL00C, 572 COBOL lines, 74 S++ lines) keeps the whole decision chain in one calculate. The order of the branches is the order of the original checks:

```spp
atomic calculate planBillPayment(BillPaymentFacts, BillPaymentAccount, BillPaymentPlan) {
    if (!billPaymentFacts.accountIdPresent) {
        billPaymentPlan.outcome = BillOutcome.MISSING_ACCOUNT_ID;
    } else if (billPaymentFacts.confirmation == BillConfirmation.NO) {
        billPaymentPlan.outcome = BillOutcome.CANCELLED;
    } else if (billPaymentFacts.lookup == BillAccountLookup.NOT_FOUND) {
        billPaymentPlan.outcome = BillOutcome.MISSING_ACCOUNT;
    } else if (billPaymentAccount.balance <= 0) {
        billPaymentPlan.outcome = BillOutcome.NOTHING_DUE;
    } else {
        billPaymentPlan.outcome = BillOutcome.ATTEMPT_PAYMENT;
        billPaymentPlan.amount = billPaymentAccount.balance % amountModulus;
    }
}
```

The excerpt omits three branches, the initial assignments, the transaction-number line and the modulus constants that reproduce the legacy field widths. The payment itself is a one-line quantum update, `billPaymentAccount.balance -> billPaymentLeg.clearing : billPaymentPlan.amount;`.

## Size and Structure

|Side|Files|Physical lines|
|---|---:|---:|
|COBOL programs (44)|44|30,175|
|Copybooks they use|59|10,467|
|S++ business code|41|3,976: 2,527 logic (scenarios, calculations), 1,128 definitions (entities, roles, contracts, enums), 321 blank|
|APP/PHY platform configuration, counted separately|11|268|

Structure changed more than size. COBOL paragraphs that move records field by field, check file status and format screens became adapter or APP concerns; what remains in S++ is the decision order, the amounts and the transfers. Three indexed listing programs share one 23-line S++ file, configured in APP for one or two output passes, and the two pending-authorization unload utilities share one 12-line file. The first 34 programs alone are 25,640 COBOL lines against 3,372 S++ lines (13.2 %); the ten added ones are 4,535 against 604 (13.3 %).

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](35-design-review.md) · [Next Chapter](37-genapp.md)
