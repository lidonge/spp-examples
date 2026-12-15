# Bank-core conformance report

This report covers a capability demonstration built with S++ on the Ledger Core and mapped to BIAN Service Landscape 14.0. The demonstration exercises 87 of 214 HTTP operations across 10 mapped service domains.

[Explore the Ledger Core (QService)](https://servpp.com/product/qservice/) · [Contact sales](mailto:sales@servpp.com?subject=Ledger%20Core)

**Test date** 2026-12-15

**Contract version** BIAN Semantic APIs 14.0.0

**Build commit** `94f677fa5dc2b613f7b96e4b996bf4fbc8caabbb`

| Test result | LOCAL | Centralized QService |
| --- | ---: | ---: |
| HTTP service operations exercised | 87 | 87 |
| HTTP contract checks passed | 673 | 719 |
| Conservation difference after recovery, in minor currency units | 0 | 0 |

LOCAL runs the generated application with its service state and ledger in one JDBC database. Centralized QService runs the same service contracts with a centralized ledger and recovery coordination. The second mode includes additional paths for resolving interrupted settlement.

## What the HTTP checks establish

- **Route and payload.** Calls use the BIAN HTTP method, path, identifiers and JSON structure. The checks validate request examples and JSON responses against the pinned Semantic API definitions and check the expected status and response fields.
- **Accepted operations.** Each of the 87 operations has a positive case. Scenario assertions check the expected outcome, including account and product state, booked amounts, transfer receipts, balances and journal projections.
- **Rejected operations.** Each operation has a negative case. Checks exercise relevant conditions such as invalid inputs, missing records, mismatched identifiers or unauthorized ledger capture. State snapshots confirm that the counted rejections leave state unchanged.
- **Counting.** Counts are checked HTTP calls from the phase-one gate. Multi-step scenarios can exercise an operation more than once. The coverage matrix shows positive and negative calls per service domain and mode.

## Recovery checks

The fault cases interrupt processing after the bank debit and after issuer posting with its reply lost. Both modes recover by the original reference and verify exactly one effective repayment. Centralized QService also tests interruption after ledger settlement but before the service database commits. Recovery posts a compensating reverse transfer when required.

The checks verify balanced debits and credits, zero conservation difference, repeatable recovery and matching position and journal records. Day close remains blocked while an item or its accounting projection is unresolved, then completes after recovery. Reopening the application preserves the completed close.

## Use the Ledger Core in your application

The Ledger Core (QService) uses a unified quantum store for conserved transfers and recovery. A reversal is a linked reverse transfer. QService Disk edition serves small and midsize businesses. QService Enterprise provides distributed deployment for banks.

Applications in any language can call the Ledger Core through the space coordinator. Java applications can embed the coordinator. Applications in other languages can use an HTTP gateway. S++ offers built-in transfer syntax for writing against the Ledger Core. Applications can keep their existing language.

API documentation available on request.

BIAN is a trademark of its owner. This demonstration is not affiliated with or endorsed by BIAN.
