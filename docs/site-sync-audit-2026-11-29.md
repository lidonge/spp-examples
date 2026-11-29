# Site sync audit, 2026-11-29

Round 1 of keeping the public site in step with development.
Baseline of the site: last website commit `922215b` (2026-10-25); pinned SDK documentation at Basic `462b63b` (master, October).
Compared against: Basic `main` at `a669a9b` (2026-11-29) and QService `main` (`ad3329b1`, read-only).

Status values: **fixed** (changed in this round), **gap** (known, not changed, reason given), **upstream** (defect or decision outside this repository).

## Summary

The site predates the whole November language migration: type-only parameters with short names, one participant per role, APP `play`, arrow-only quantum transfers, check rollback of the enclosing transaction, commit-time locking, JDK 25. The Petstore and bank-deposit sources, the book's code-bearing chapters, the guide, the home-page excerpt, two articles and the pinned tutorial were out of date. All were fixed except the Chinese book material and a few evidence pages listed under "gap".

## Demos

| Item | Out of date | Status |
| --- | --- | --- |
| `demos/petstore` sources (`.spp`, `.app`, `.enum`) | Type-qualified references (`Buyer.wallet`, `StockLine[]`); `-=`/`+=` quantum writes (now compile errors); Buyer/Merchant/Goods players not bound in APP; `.enum` files differ | fixed: taken from Basic main's migrated copy, reformatted with `format_demo_sources.py` |
| `demos/petstore` web client (`app.js`) and tests | JSON participant names were type names (`Buyer`, `ShopOrder`); now generated short names (`buyer`, `shopOrder`, `cartLines`) | fixed |
| `demos/petstore` docs (`language-tour`, `running-demo`, `AGENTS.md`) | `take Person as Buyer` shown as the binding; JDK 17; "ordinary check does not roll back" | fixed |
| `demos/bank-deposit` sources (`.spp`, `.app`, `.enum`) | Same migration; new scene `bookOverdraftClaims` and signed overdraft claims absent | fixed |
| `demos/bank-deposit` docs, `pom.xml`, tests | JDK 17; no signed-overdraft section; test classifier dependency missing | fixed |
| `demos/*/pom.xml`, root `pom.xml` | Java 17 target, old plugin versions, Caffeine for the OpenAPI plugin | fixed (release 25) |
| `docs/legacy-source` of Basic's copy of the bank demo | Not published here | not copied, by rule (legacy-derived material stays out) |

## Book (`book/en`)

| Chapter | Gap | Status |
| --- | --- | --- |
| 3 Roles | no statement of one participant per role | fixed (short section) |
| 14 take | `CartLine.Buyer`; APP `play`; "a role carries its player's facts" missing | fixed |
| 15 Atomic services | "omitted instance name defaults to its type, aliases for duplicates"; check failure "not a rollback"; no `find ... by`; pricing snippet | fixed |
| 16 Calculation | declared rounding (`BigDecimal(p,s,MODE)`) absent; snippet names | fixed |
| 17 Scenarios | funding scenario in old syntax | fixed |
| 19 Transactions | read-locking table (`SELECT ... FOR UPDATE` on finds) contradicts `a669a9b`; `breakTransction` spelling; check semantics; failure snippet | fixed |
| 20 Quantum | `-=`/`+=` form; no arrow-only rule, no transfers over role collections, per-leg bounds, lock order, error codes, one QService command for several stores | fixed |
| 22 Build | JDK 17 | fixed |
| 29, 30, 31 Petstore | snippets in old syntax | fixed |
| 7, 35, App. E | check and rollback statements; concept table lacks `play`, `short`, `find by`; `breakTransction` | fixed |
| `complete-manuscript.md` | concatenated copy of the above | fixed (same edits applied; checked that no old forms remain) |
| Chapters 1, 2, 4-6, 8-13, 18, 21, 23-28, 32-34, App. A-D, F | prose only or no changed behaviour; chapter 32's APP excerpts still match | checked, no change |
| `book/exports/*` (PDF, HTML, MD of the complete book) | generated before this round | gap: regeneration needs the PDF tool chain (`tools/export-book-pdf.cjs`); not run |
| Chinese book (`book/第*`, `附录`, `编辑工作`) and `book/references/*` (Chinese reference notes) | old syntax and old locking text (for example `spp-transaction-reads.md`) | gap: reserved-rights Chinese manuscript; English chapter 19 now says the reference predates the change |

## Website pages

| Page | Gap | Status |
| --- | --- | --- |
| `/` home, payment excerpt | `Buyer.wallet`, `PaymentAgreement.receipt` | fixed |
| `/guide/` | same excerpt; no short names; no check rollback sentence | fixed |
| `/examples/` | text still accurate; does not list the overdraft-claim scene | gap (cosmetic) |
| `/articles/` | `role-oriented-order-lifecycle` (stale `take` body, "type name identifies the participant", "check does not roll back"), `business-transactions-and-infrastructure` (`-=`/`+=`) | fixed |
| `/articles/` | no summary of the language changes | fixed: new article `whats-new-roles-short-names-transfers` |
| `business-logic-and-database-design` | still accurate | no change |

## Pinned SDK documentation (`/tutorial/`, `/sdk/*`)

| Item | Gap | Status |
| --- | --- | --- |
| `spp-tutorial.md` | 223 new lines upstream (short names, find by, rounding, transfer loops, cross-domain quantum role) | fixed: re-pinned to Basic `a669a9b` |
| tutorial, quantum-loop paragraph | upstream text still says "each plural find locks the rows it reads", which `a669a9b` removed | upstream: patched locally with recorded `upstreamSha256` and `localPatch` in `website/manuals/upstream.json`; remove when upstream fixes it |
| `user-guide.md` | 600 new lines (serial numbers, interceptors, QService client TLS, diagnostics) | fixed: re-pinned; one link into the unpublished source tree rewritten to plain text (recorded as a local patch) |
| `builtin-technical-services.md`, custom-services README | updated | fixed |
| custom-services sample | grew from 8 to 50 files (positions, reserves, admission, composition fixtures); the pom and tests no longer build with the 8 files published | fixed: whole sample directory pinned (60 files in the manifest) |
| `tutorial-validation.md` | upstream record is dated 2026-10-23 and its test counts predate November | upstream: unchanged and still labelled with its date; ask upstream to rerun and refresh |
| `communication-services.md` (paid module) | not derived from Basic | not checked here |

## Basic features and where the site now covers them

| Feature (Basic main) | Site |
| --- | --- |
| Participant roles, one participant per role, type-only parameters, `short x, xs` | chapters 3, 15, App. E, guide, article, tutorial |
| `take` / `play`, role carries player facts | chapter 14, article, tutorial |
| `find<Role> by <role>` | chapter 15, article, tutorial |
| Quantum transfers over role collections in for-each, per-leg bounds, lock order, error codes | chapter 20, article, tutorial |
| Boolean default false | chapter 20, article, tutorial |
| Hydration finds take no row locks | chapter 19, article, tutorial (patched) |
| One QService command for several stores bound to one QService | chapter 20 (one sentence), article |
| Explicit debit bounds rule | **not documented**: only on branch `feat/explicit-debit-bounds` (`96f4aed`), not on `origin/main` at the time of the check |
| Check failure rolls back the enclosing transaction block | chapters 7, 15, 19, 35, App. E, guide, article |

## QService

The site mentions QService only through appendix F5 (two maintainer-reference paths) and one sentence in an article about unified quantum stores. The flow pipeline off the hot path and the CPU/CUDA/HIP device SPI are not described anywhere on the site, and this round adds no product claim about them. No measured numbers were taken. A public QService page is a separate decision; when it exists, quote only numbers from the QService repository's own documents with their commit.

## Observed limits of this check

- The demo build ran against Basic `main` `a669a9b` installed into a copy of the Maven repository.
- The new book snippets were compiled only as far as the compiler's parser and semantic checks allow without an APP file: the by-key read and the collection transfer parse and fail only for the missing APP binding. They are not complete programs.
- The existing public repository already contains legacy-derived naming in the deposit demo (module, test and file names); this round neither added nor removed such references. The maintainer may want to review them separately.

## Verification record of this round

- Basic `main` `a669a9b` built with `mvn -o -Pbasic -DskipTests install` (JDK 25.0.5, Maven repository copied from an existing one).
- `mvn -o clean test` in this repository: Petstore 42 tests, 0 failures, 1 skipped (the opt-in generated-service performance probe); bank deposit 90 tests, 0 failures. Build success.
- `format_demo_sources.py --check`: 0 files need formatting.
- `build_book.py`: 75 Petstore and 40 bank-deposit source pages, 52 book pages, 60 pinned SDK documentation and sample pages built.
- `check_site.py`: 239 pages, 23,771 local links and resources, no missing targets. `check_public_sources.py` and `check_english_demo_docs.py` pass.
- Not verified: the live site; PDF/HTML book exports; the paid communication manual; behaviour on a QService deployment (nothing about QService behaviour was changed).
