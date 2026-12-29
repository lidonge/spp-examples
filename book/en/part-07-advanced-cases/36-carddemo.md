# Chapter 36 — Case Study: AWS CardDemo (COBOL, CICS, VSAM, Db2)

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

AWS CardDemo is a public COBOL sample of credit-card processing (Apache-2.0). It applies the legacy-language route of Chapter 34 to batch jobs, CICS online flows and Db2 programs. The public material is in the repository's [CardDemo directory](../../../demos/carddemo/README.md) and its [report](../../../demos/carddemo/REPORT.md).

## Mainframe Terms Used in This Chapter

Chapters 36 and 37 use a few IBM mainframe terms. You do not need mainframe experience to follow them:

- **CICS** is the transaction monitor that runs online programs, the ones a clerk uses at a terminal.
- **Batch jobs** run without a user, usually at night, and are started by **JCL** (job control language) scripts.
- **VSAM** is a file system with keyed records, similar to a simple key-value table. **Db2** is IBM's relational database. **IMS** is an older hierarchical database; **DL/I** is its call interface.
- A **copybook** is a shared COBOL source fragment, usually a record layout, included by several programs.
- A **BMS map** describes one screen of a 3270 terminal.
- The **COMMAREA** (communication area) is the block of bytes a CICS program receives from its caller and hands back.
- An **abend** is an abnormal end of a program, similar to an uncaught exception; its **abend class** says what kind of failure it was.

## Source System and Scale

The upstream is pinned at commit `59cc6c2f`. Its tracked files contain 44 COBOL sources (30,175 physical lines; 25 use `EXEC CICS`, 12 are core batch), 62 copybooks, 55 JCL members and 21 BMS maps. Data lives in VSAM key-sequenced files and, for an extension, in Db2 tables.

The published conversion covers 44 programs: the 12 core batch jobs and 22 online flows, three of which use Db2 (34 programs, 25,640 COBOL lines), and ten further programs added later, each with its own difftest suite and 0 differences (4,535 COBOL lines). Together the 44 programs have 30,175 COBOL lines and use 59 copybooks with 10,467 lines. The ten added programs are: the three IMS authorization programs, the IMS batch utilities (PAUDBUNL, DBUNLDGS, PAUDBLOD, CBPAUP0C), the date-validation utility CSUTLDTC, the wait utility COBSWAIT and the Db2 batch COBTUPDT. The IMS programs run against a DL/I call shim in the oracle, because no IMS runtime is available. All line counts below cover the 44 programs, counted by the same rule on both sides (physical lines of whole COBOL programs against the S++ files that hold their rules).

## Approach

The route of Chapter 34 was applied to each program. Tools generated a rule card and an S++ skeleton from the program's syntax tree (AST). A specialised AI model drafted the S++ from them, and the lead engineer corrected the draft; and the per-program record states which parts were kept (in COACTUPC, for example, the draft mixed in Java and was rewritten). Three modeling choices run through the whole case. Money is held as whole cents, and the field widths of the old records are stated explicitly, so overflow behaves as in COBOL. Outcomes, such as “posted” or “rejected”, are enum values instead of status codes. Every change to a balance is a quantum transfer. A small adapter per program supplies what the original receives from files and the 3270 terminal: keyed access, fixed-width records and screen text. Adapters are migration scaffolding and are not counted as S++.

## Verification

The oracle, the trusted source of correct answers, is the original program compiled with GnuCOBOL 3.1.2 (IBM dialect, Berkeley DB indexed files, frozen clock), with OCESQL and PostgreSQL 14 for the Db2 programs. Our conversion toolkit was tried first for each online program; where it could not yet process one, the GnuCOBOL path was used and the converter defect was recorded. For every case the harness compares output records, file after-images, COMMAREA bytes, exit status and abend class.

![Figure 36.1 — CardDemo verification: the original COBOL as oracle](../figures/part-07-advanced-cases/36-carddemo-oracle.svg)

*Figure 36.1 — CardDemo verification: the original COBOL as oracle.*

|Evidence|Result|
|---|---|
|Differential cases, 44 programs|3,558 cases, 0 differences|
|Separate native `.spptest` regression suite|146 files, 4,404 tests, all pass|
|Native projections of the 3,558 archived cases|3,467 complete, 13 partial, 78 absent|

A native test can contain several calls, and a large batch case can span several tests. Some intermediate expectations come from S++ snapshots.

Source defects are reproduced, not fixed. In the daily transaction report (CBTRN03C) the last amount is added twice at end of file; in the interest job (CBACT04C) the last account group's totals are not rolled forward. Each such behaviour is listed per program and covered by cases. The fixtures are synthetic and finite: this is differential evidence, not a proof, and z/OS record framing and real CICS/IMS behaviour are outside it.

## What the S++ Looks Like

The daily posting job (CBTRN02C, 731 COBOL lines, 102 S++ lines) reads each card transaction and posts it to the account. A calculation decides the outcome first. Then one quantum update moves four balances together, so either all four change or none does:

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

The code picks the direction of each arrow from the sign of the change, so the amount moved is never negative. The scenario calls the transfer only when the outcome is “posted”; a rejected transaction moves nothing.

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
        billPaymentPlan.amount = billPaymentAccount.balance % (DisplayBase * BillAmountWidthFactor);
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
