# AWS CardDemo to S++: report

## Scope and source

The target is the public [AWS CardDemo](https://github.com/aws-samples/aws-mainframe-modernization-carddemo) at commit `59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e` (Apache-2.0; the licence and Amazon's NOTICE are kept in this directory). No file in that repository carries a different licence for the translated COBOL, copybooks or JCL. Vendor runtimes and sample bundles were not used. All test data is synthetic.

Inventory of the pinned upstream (tracked files, physical lines): 44 COBOL sources with 30,175 lines (25 with `EXEC CICS`, 12 core batch, 7 other non-CICS), 62 copybooks with 10,651 lines, 55 JCL members with 3,388 lines, 21 BMS maps with 5,756 lines. See [evidence/inventory.md](evidence/inventory.md).

Translated: the 12 core batch programs (CBACT01C-04C, CBCUS01C, CBEXPORT, CBIMPORT, CBSTM03A/B, CBTRN01C-03C), 22 online flows including three Db2 programs (COTRTLIC, COTRTUPC, COPAUS2C), and, added later with their own difftest suites, the three IMS authorization programs (COPAUA0C, COPAUS0C, COPAUS1C), the IMS batch utilities (PAUDBUNL, DBUNLDGS, PAUDBLOD, CBPAUP0C), the date-validation utility CSUTLDTC, the wait utility COBSWAIT and the Db2 batch COBTUPDT.

## Method

1. Each COBOL program is analysed and written up as a business-rule card ([specs/](specs/)).
2. The rules are written as S++ scenarios ([spp/](spp/)). Money is integer cents with the legacy field widths made explicit; outcomes are semantic enums; stored-field effects are quantum transfers or declared persistence. Shared APP/PHY files bind them to a local H2 database with a quantum journal.
3. The Basic CLI generates Java services. A small adapter per program supplies what the original gets from the file system and the CICS terminal: keyed file access, fixed-width records, JCL-style inputs and outputs, screen text from [app/locale/en.json](app/locale/en.json). The adapters live in [tools/](tools/) (Python, for the differential harness) and in [web/java/](web/java/) (Java, for the live demo).
4. The original program is compiled with GnuCOBOL 3.1.2 (`-std=ibm`, Berkeley DB indexed files, frozen clock; OCESQL 1.4.0 and PostgreSQL 14 for the Db2 programs). CICS programs run through entry patches that replace terminal I/O with keyed files ([oracle/patches/](oracle/patches/)). `CEE3ABD`, `CEEDAYS` and `COBDATFT` are small shims ([oracle/](oracle/)).
5. For every case the harness compares the full output records, file after-images, COMMAREA bytes, exit status and abend class between the original and the S++ service ([tools/difftest.py](tools/difftest.py)).
6. The archived differential runs are exported as native S++ functional tests ([tests/spptest/](tests/spptest/)) and executed with `spp test --functional`.

## Results

3,558 differential cases, 0 differences; 4,404 native tests, all passing. The native count exceeds the case count for some programs because larger batch cases are split into named parts and Db2 request sequences are kept together with their seeded rows. Across the 3,558 case IDs, 2,652 have a complete native projection, 13 a partial one and 28 none; the remaining cases are covered by the differential evidence only.

Line counts are physical lines of the whole COBOL program (declarations, file handling, diagnostics, comments) against the S++ file that holds the business rules. Shared S++ files (`indexed-listing.spp`) serve several programs. The adapters are not counted on the S++ side; they are test and demo infrastructure.

| Program | COBOL lines | S++ file | S++ lines | Difftest cases | Cases with a difference | Native .spptest passed |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| CBACT01C | 430 | CBACT01C.spp | 40 | 69 | 0 | 67 |
| CBACT02C | 178 | indexed-listing.spp | 25 | 67 | 0 | 67 |
| CBACT03C | 178 | indexed-listing.spp | 25 | 67 | 0 | 67 |
| CBACT04C | 652 | CBACT04C.spp | 103 | 76 | 0 | 75 |
| CBCUS01C | 178 | indexed-listing.spp | 25 | 67 | 0 | 67 |
| CBEXPORT | 582 | CBEXPORT.spp | 53 | 74 | 0 | 173 |
| CBIMPORT | 487 | CBIMPORT.spp | 34 | 71 | 0 | 127 |
| CBSTM03A | 924 | CBSTM03A.spp | 56 | 80 | 0 | 332 |
| CBSTM03B | 230 | CBSTM03B.spp | 39 | 74 | 0 | 276 |
| CBTRN01C | 494 | CBTRN01C.spp | 29 | 74 | 0 | 68 |
| CBTRN02C | 731 | CBTRN02C.spp | 102 | 76 | 0 | 75 |
| CBTRN03C | 649 | CBTRN03C.spp | 90 | 77 | 0 | 147 |
| COACCT01 | 620 | COACCT01.spp | 43 | 79 | 0 | 79 |
| COACTUPC | 4236 | COACTUPC.spp | 353 | 142 | 0 | 271 |
| COACTVWC | 941 | COACTVWC.spp | 62 | 82 | 0 | 82 |
| COADM01C | 288 | COADM01C.spp | 19 | 80 | 0 | 80 |
| COBIL00C | 572 | COBIL00C.spp | 77 | 80 | 0 | 80 |
| COCRDLIC | 1459 | COCRDLIC.spp | 173 | 93 | 0 | 93 |
| COCRDSLC | 887 | COCRDSLC.spp | 89 | 87 | 0 | 87 |
| COCRDUPC | 1560 | COCRDUPC.spp | 223 | 108 | 0 | 103 |
| CODATE01 | 524 | CODATE01.spp | 18 | 70 | 0 | 70 |
| COMEN01C | 308 | COMEN01C.spp | 26 | 92 | 0 | 92 |
| COPAUS2C | 244 | COPAUS2C.spp | 128 | 30 | 0 | 28 |
| CORPT00C | 649 | CORPT00C.spp | 175 | 109 | 0 | 109 |
| COSGN00C | 260 | COSGN00C.spp | 79 | 79 | 0 | 79 |
| COTRN00C | 699 | COTRN00C.spp | 108 | 91 | 0 | 91 |
| COTRN01C | 330 | COTRN01C.spp | 57 | 76 | 0 | 76 |
| COTRN02C | 783 | COTRN02C.spp | 206 | 112 | 0 | 112 |
| COTRTLIC | 2098 | COTRTLIC.spp | 382 | 45 | 0 | 45 |
| COTRTUPC | 1702 | COTRTUPC.spp | 256 | 33 | 0 | 33 |
| COUSR00C | 695 | COUSR00C.spp | 121 | 88 | 0 | 88 |
| COUSR01C | 299 | COUSR01C.spp | 65 | 82 | 0 | 81 |
| COUSR02C | 414 | COUSR02C.spp | 116 | 85 | 0 | 84 |
| COUSR03C | 359 | COUSR03C.spp | 75 | 78 | 0 | 77 |
| **Total, first 34 programs** | | | | **2693** | **0** | **3481** |

### Programs added later

These ten programs have no COBOL/S++ line counts in this table.

| Program | Difftest cases | Differences | Native tests passing |
| --- | ---: | ---: | ---: |
| COPAUA0C | 93 | 0 | 164 |
| COPAUS0C | 102 | 0 | 96 |
| COPAUS1C | 86 | 0 | 82 |
| CSUTLDTC | 94 | 0 | 94 |
| COBSWAIT | 87 | 0 | 87 |
| COBTUPDT | 84 | 0 | 83 |
| PAUDBUNL | 77 | 0 | 68 |
| DBUNLDGS | 77 | 0 | 63 |
| PAUDBLOD | 78 | 0 | 76 |
| CBPAUP0C | 87 | 0 | 110 |
| **Total, ten added programs** | **865** | **0** | **923** |
| **Total, all 44 programs** | **3558** | **0** | **4404** |

## Behaviour preserved on purpose

The original's quirks are reproduced, not fixed, so that the comparison stays byte-exact. Examples, all covered by cases:

* **CBTRN02C (daily posting).** With both limit and expiry violated, expiry wins. A duplicate transaction ID fails at the write, after the category balance and account updates, so those two changes are visible when the job abends. The credit-limit test uses a signed 11-digit temporary field and a signed cycle debit.
* **CBACT04C (interest).** The end-of-file branch resets the loop flag, so the last account group's interest transaction is written but its balance and cycle totals are not rolled forward. Interest is truncated per category and a non-zero rate writes a transaction even when the amount truncates to zero.
* **CBTRN03C (daily report).** The first out-of-range transaction ends the scan; the last amount is added a second time at end of file; the last account has no subtotal.
* **CBACT01C.** Seven zero bytes in the packed field until the first zero-debit account; afterwards the previous non-zero debit value carries over.
* **CBIMPORT.** An unknown record type writes an error record and continues; the error sequence keeps only the low seven digits.

## Limits

* The synthetic fixtures are broad but finite; the result is differential evidence, not a proof.
* z/OS specifics (BDW/RDW record framing, real CICS and IMS runtime, unexercised physical I/O faults) are not covered. Diagnostics such as run-time start/end banners are compared only where the original's business output depends on them.
* The IMS programs are exercised through a DL/I call shim, not a real IMS runtime.
* Intermediate typed expectations in some `.spptest` files are S++ snapshots; the archived oracle hashes gate the business output they belong to.
* The S++ toolchain is not part of this repository.
