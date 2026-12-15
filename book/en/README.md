# Role-Oriented Service Architecture

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

## S++ (SPP): Modeling, Language Mechanisms and Engineering Practice

This book is for developers familiar with object-oriented programming. Roles describe the capacities in which participants enter a business activity; services describe their behavior; scenarios organize cooperation; contracts record agreements and results. Beginning with “service = participants × behavior,” the book connects role modeling, service composition and engineering practice into one system.

The main text explains concepts through business examples and can be read in order. Formal definitions, proofs, counterexamples and performance derivations appear in the appendices. Equations use plain text without requiring a LaTeX plugin; examples link to case source.

The complete manuscript has seven parts, 39 chapters and nine appendices. Each part has its own introduction and contents; each chapter links to its part, the whole book and adjacent chapters.

The initial English translation follows the Chinese manuscript at revision `39287373`, including the discussions of modeling expressiveness and the bank case. S++ keywords, identifiers and executable examples retain their source forms; referenced engineering documents and editorial issue records retain their original language. The bank is described generically; real repository paths remain in source links. Chapters 3 and 14 were updated in both languages on October 16, 2026 for intrinsic role composition, joint and alternative take relationships and independent APP storage identity; translation-map.json records those section updates. On December 6, 2026 the English edition alone gained Chapters 36–39 (conversion case studies and claim checks) and short updates in Chapters 16 and 19–24 and 34; the Chinese edition is no longer published. For release 26.12 "Altair" the English edition gained Appendix G (language quick reference, checked against the compiler) and Appendix H (emit targets, APP keys, implementation bindings, compiler properties and the Community and Enterprise split), and Appendix I (moving work into APP and writing implementation classes, with S++ Exchange as the worked example).


![Figure 0.1 — The S++ system at a glance: one business source in three layers, one compiler, three emit targets, and two editions that differ only in how the result is deployed; in Enterprise, space coordinators run in the application process (or a sidecar) and QService holds the spaces](figures/overview/architecture.svg)

*Figure 0.1 — The S++ system at a glance: one business source in three layers, one compiler, three emit targets, and two editions that differ only in how the result is deployed; in Enterprise, space coordinators run in the application process (or a sidecar) and QService holds the spaces.*

## [Part I — The Basic Model of Roles and Services](part-01-roles-and-services/README.md)

- [Chapter 1 — From Objects to Business Activities](part-01-roles-and-services/01-business-activities.md)
- [Chapter 2 — Service Equals Participants Multiplied by Behavior](part-01-roles-and-services/02-service-model.md)
- [Chapter 3 — Roles and Business Identity](part-01-roles-and-services/03-roles.md)
- [Chapter 4 — Service Categories and Scenario Organization](part-01-roles-and-services/04-decomposition.md)
- [Chapter 5 — Quantum Behavior and Quantum Services](part-01-roles-and-services/05-quantum-services.md)
- [Chapter 6 — How Quantum Changes Combine: Superposition, Commutativity and Entanglement](part-01-roles-and-services/06-composition-and-conservation.md)
- [Chapter 7 — Queries, Calculations, Validations and Ordinary Updates](part-01-roles-and-services/07-business-service-characteristics.md)
- [Chapter 8 — Reusing Services and Scenarios Through Role Polymorphism](part-01-roles-and-services/08-polymorphism-and-separation.md)

## [Part II — Service Cooperation and Execution](part-02-service-cooperation/README.md)

- [Chapter 9 — Service Cooperation and Execution Order](part-02-service-cooperation/09-service-coordination.md)
- [Chapter 10 — Parallel Execution and Service Call Costs](part-02-service-cooperation/10-parallelism-and-costs.md)
- [Chapter 11 — Minimum Service Granularity and Deployment Principles](part-02-service-cooperation/11-deployment-granularity.md)

## [Part III — Expressing Roles and Services in S++](part-03-the-spp-language/README.md)

- [Chapter 12 — Responsibilities of SPP, APP and PHY](part-03-the-spp-language/12-layers.md)
- [Chapter 13 — Declaring Business Types: Entity, Reference, Role and Contract](part-03-the-spp-language/13-business-models.md)
- [Chapter 14 — Composing Roles: take, Field Mappings, play and Role Storage](part-03-the-spp-language/14-take.md)
- [Chapter 15 — Atomic Services: Query, Check, Calculate, Update and Quantum Update](part-03-the-spp-language/15-atomic-services.md)
- [Chapter 16 — Writing Calculations: Rounding, Collections, Numbers and Dates](part-03-the-spp-language/16-calculation-and-rules.md)
- [Chapter 17 — Scenarios: Orchestration, Transactions and Contracts](part-03-the-spp-language/17-scenarios.md)

## [Part IV — Consistency and Execution Guarantees](part-04-consistency-and-execution/README.md)

- [Chapter 18 — Business Facts, Participant Identity and Storage Ownership](part-04-consistency-and-execution/18-facts-and-storage.md)
- [Chapter 19 — Transaction Boundaries, Locking and Failure Handling](part-04-consistency-and-execution/19-transactions.md)
- [Chapter 20 — Quantum Transfers, Bounds and Settlement Execution](part-04-consistency-and-execution/20-quantum-execution.md)
- [Chapter 21 — Rollback, Inverse Transactions, Reversals and Compensation](part-04-consistency-and-execution/21-recovery.md)
- [Chapter 22 — Code Generation, Interfaces and Target Runtimes](part-04-consistency-and-execution/22-generation-and-runtime.md)

## [Part V — Separating Business and Technology](part-05-business-and-technology/README.md)

- [Chapter 23 — Separating Business and Technology: Interceptors and Implementers](part-05-business-and-technology/23-separation-benefits.md)
- [Chapter 24 — Performance: Caching, On-Demand Data and Optimisation Layers](part-05-business-and-technology/24-performance-services.md)
- [Chapter 25 — Security Services: Encryption, Fingerprints, Access Control and Audit](part-05-business-and-technology/25-security-services.md)
- [Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution](part-05-business-and-technology/26-reliability-services.md)
- [Chapter 27 — Observability, Resource Protection and Safe Technical Change](part-05-business-and-technology/27-operations-and-evolution.md)

## [Part VI — Complete Petstore Practice](part-06-petstore/README.md)

- [Chapter 28 — Identifying Roles, Behavior and Services from Requirements](part-06-petstore/28-petstore-modeling.md)
- [Chapter 29 — Opening at Zero, Funding and Stock Receipt](part-06-petstore/29-opening-and-transfers.md)
- [Chapter 30 — Quotation, Ordering, Payment and Shipping](part-06-petstore/30-order-lifecycle.md)
- [Chapter 31 — Cancellation, Returns, Reservations and Failure Handling](part-06-petstore/31-returns-and-reservations.md)
- [Chapter 32 — Technical Configuration, Deployment and Integrated Verification](part-06-petstore/32-validation-and-performance.md)

## [Part VII — Advanced Cases and Architectural Methods](part-07-advanced-cases/README.md)

- [Chapter 33 — Bank Deposits, Repayment Allocation and Reversal](part-07-advanced-cases/33-banking.md)
- [Chapter 34 — Migrating an Existing System: Object-Oriented and Legacy Code](part-07-advanced-cases/34-migration.md)
- [Chapter 35 — Architecture Review: Modeling Method, Scope and Limits](part-07-advanced-cases/35-design-review.md)
- [Chapter 36 — Case Study: AWS CardDemo (COBOL, CICS, VSAM, Db2)](part-07-advanced-cases/36-carddemo.md)
- [Chapter 37 — Case Study: IBM GENAPP (COBOL, CICS, Db2 Insurance)](part-07-advanced-cases/37-genapp.md)
- [Chapter 38 — Case Study: S++ Exchange, Rebuilt from the Open-Source OPEX Exchange (Kotlin, Partial Conversion)](part-07-advanced-cases/38-opex.md)
- [Chapter 39 — Feature Scenarios: Claims Checked Against the Cases](part-07-advanced-cases/39-claims-and-evidence.md)

## [Appendices](appendices/README.md)

- [Appendix A — The Service Model and Formal Derivations](appendices/a-service-model.md)
- [Appendix B — Conditions for Exchange, Reordering and Parallelism](appendices/b-parallel-conditions.md)
- [Appendix C — Performance Models and Experimental Methods](appendices/c-performance.md)
- [Appendix D — Quantum Services and Conservation Mechanisms](appendices/d-quantum-contracts.md)
- [Appendix E — Language and Engineering Reference](appendices/e-language-and-build.md)
- [Appendix F — Sources and Verification Evidence](appendices/f-sources-and-evidence.md)
- [Appendix G — S++ Language Quick Reference (Release 26.12)](appendices/g-language-reference-2612.md)
- [Appendix H — Emit Targets, APP Keys and Implementation Bindings (Release 26.12)](appendices/h-app-keys-and-targets.md)
- [Appendix I — Moving Work into APP: Writing Implementation Classes (Worked Example: S++ Exchange)](appendices/i-sinking-and-implementation.md)

## Supporting Material

Build and test a wallet app with one of the quickstarts for [Java](quickstarts/java.md), [TypeScript](quickstarts/typescript.md) or [Python](quickstarts/python.md) developers.

Editorial issues are author working notes kept outside the reading sequence and outside this repository. Appendix F contains source references and verification evidence. The [translation map](translation-map.json) records corresponding Chinese and English files.
