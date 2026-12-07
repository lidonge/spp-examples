# Chapter 37 — Case Study: IBM GENAPP (COBOL, CICS, Db2 Insurance)

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

GENAPP is IBM's public CICS sample of a general insurance application: customers and Motor, House, Endowment and Commercial policies, stored in Db2 with VSAM copies. It is licensed under EPL-2.0, so the converted S++ files carry IBM's notice and the same licence. This case uses our conversion toolkit as the oracle, where CardDemo (Chapter 36) mostly used GnuCOBOL.

## Source System and Scale

The upstream [cics-genapp](https://github.com/cicsdev/cics-genapp) is pinned at commit `f6f3f4b2`. It has 31 COBOL programs with 8,982 physical lines, 500 `EXEC CICS` and 56 `EXEC SQL` statements, 13 copybooks (417 lines), 29 JCL members and one BMS map. The Db2 JCL defines 8 tables and 9 indexes. All 31 programs are covered: customer add, inquiry and update; policy add, inquiry, update and delete for Motor, House and Endowment; add, inquiry and delete for Commercial; five headless front-end transactions; statistics, setup and diagnostic-queue programs.

## Approach

The route of Chapter 34 was applied per program: rule card, S++ skeleton, model draft, lead correction, difftest gate. In this pilot S++ holds the business decisions. A Java adapter, generated APP services and an H2 database perform the COMMAREA encoding, Db2 access and VSAM record operations. The adapter and test harness (1,763 lines) are migration scaffolding, counted on neither side below.

## Verification

The oracle is the pinned COBOL converted to Java by our toolkit and run against its own H2 database. Converter defects found on the way, such as a ten-digit number overflowing a nine-digit binary receiving field, were patched and recorded, so the oracle follows COBOL semantics rather than the converter's. Each operation compares the complete 32,500-byte COMMAREA, the abend code, seven business tables and two VSAM mirror tables; front-end transactions also compare response fields and the control queue.

|Evidence|Result|
|---|---|
|Independent cases across 20 entry programs|714, 0 differences|
|Lifecycles (Motor, House, Endowment, Commercial), 8 steps each, using the keys generated in earlier steps|32 operations, 0 differences|
|Total|746 operations, 0 differences|

Compatibility behaviour is preserved and recorded. For example, when the House or Endowment add fails, the original writes its error text into the Motor field, so the House reply carries an empty message; and a Motor update with a stale revision keeps the Db2 row while the VSAM copy is still rewritten. CICS screens, production Db2 concurrency and external named counters are outside the pilot. Native `.spptest` suites have not yet been generated for this case.

## What the S++ Looks Like

The policy insert program LGAPDB01 has 595 COBOL lines, including the SQL for four policy types. Its S++ file has 27 lines; the decision is:

```spp
atomic calculate decideLGAPDB01(StoreFacts, StoreDecision) {
    StoreDecision.returnCode = ReturnCode.Ok;
    StoreDecision.applyChanges = false;
    if (StoreFacts.requestKind != RequestKind.Motor && StoreFacts.requestKind != RequestKind.House &&
        StoreFacts.requestKind != RequestKind.Endowment && StoreFacts.requestKind != RequestKind.Commercial) {
        StoreDecision.returnCode = ReturnCode.Unsupported;
    } else if ((StoreFacts.requestKind == RequestKind.Motor && StoreFacts.areaLength < MotorLength) ||
               /* the same length check for House, Endowment and Commercial */) {
        StoreDecision.returnCode = ReturnCode.ShortArea;
    } else if (StoreFacts.sql == StoreResult.ForeignKey) {
        StoreDecision.returnCode = ReturnCode.MissingCustomer;
    } else if (StoreFacts.sql != StoreResult.Success) {
        StoreDecision.returnCode = ReturnCode.SqlError;
    } else {
        StoreDecision.applyChanges = true;
    }
}
```

The scenario that exposes it is read-only: `readonly Scenario serial policyInsertResult(StoreFacts, StoreDecision) { decideLGAPDB01; }`. Storage outcomes enter as the enum `StoreResult`, so the rule reads as insurance logic rather than SQLCODE handling.

## Size and Structure

|Side|Physical lines|
|---|---:|
|COBOL, 31 programs (whole files, including branches and terminal control outside the pilot)|8,982|
|S++ business code, one file per program|850|
|Shared S++|73|
|APP declarations, front-end locale resources, counter and statistics configuration, counted separately|7, 58, 77|

Because storage is still performed by the migration adapter, this ratio compares decision logic with whole programs; it is less like-for-like than CardDemo, where much of the persistence is declared in APP.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](36-carddemo.md) · [Next Chapter](38-opex.md)
