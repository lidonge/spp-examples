# Chapter 34 — Migrating an Existing Object-Oriented System

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Migrate one complete, verifiable activity at a time, starting from its promised result.

## Choose a Verifiable Business Line

Select clear inputs, durable results and failure rules, such as funding or payment. Preserve normal, rejection, duplicate and competition cases. Existing databases/interfaces can remain technical infrastructure.

The migration unit needs completion criteria. Moving a formula without actual settlement is calculation migration, not replacement of a transaction.

## Identify Participating Identities from Classes

Read requirements and calls to separate User/Product duties by scenario. Identify buyer, payer, owner and fulfillment roles, players, borrowed and owned facts.

DTO fields are clues, not ready-made Roles. Reassess use, ownership and lifecycle; move technical keys and versions to application configuration.

## Make Hidden Cooperation Visible

Identify access, qualification, calculation and persistence and establish atomic contracts. Place whole-activity order and boundaries in scenarios for review.

Pure calculation can migrate first with equal-input comparison, then facts, identity and settlement. Use independent expected results or historical evidence; copying a formula twice is not a correctness proof.

## Control Deployment

Initially co-locate new services and existing adapters, limiting simultaneous changes to models, protocols and resources. Later split according to capacity and team ownership.

Data migration needs its own design for changed role, detail and snapshot structures. Decoding old records does not prove correct identity/ownership. Define authoritative writers during transition to avoid conflicting double writes.

## Legacy-Language Systems

COBOL, RPG and C systems have no class model to start from, so the method above is applied per program, with the original system as the answer key:

1. **Oracle.** Run the pinned original. The cb2j (cobol2java) toolkit converts COBOL/CICS programs to executable Java for this purpose; where it cannot yet handle a program, the original is compiled with GnuCOBOL, with OCESQL and PostgreSQL for embedded SQL. A C program can be run natively. Shims that stand in for missing runtime services, such as a date service or a subset of IMS calls, are labelled as such in the evidence.
2. **Fragments.** AST tooling splits each program into paragraphs and sections and produces a rule card (SPEC) and an S++ skeleton. The interface (participants, roles, contracts) is designed first by the lead.
3. **Drafting.** A specialised model drafts S++ per fragment. Whole programs are not drafted in one piece.
4. **Gates.** The compiler, then a differential test (difftest) that runs the original and the generated S++ service on the same inputs and compares output records, file or table after-images, communication areas, exit status and abend class byte by byte.
5. **Review.** The lead corrects drafts and classifies every remaining difference: intentional, converter defect, approved, or environment limit. Source defects are preserved unless a decision says otherwise.
6. **Hand-over.** Accepted difftest cases are exported as `.spptest` suites, so the delivered S++ can be tested without the old system.

Migration adapters (record codecs, file and screen boundaries) are counted as scaffolding, separately from both the legacy source and the S++ business code. Chapters 36 and 37 apply this route to two public COBOL samples; at the time of writing no RPG or C case is published.

## Advance with Evidence

Retain versions, examples, durable outcomes and faults. Generation, local calculation, actual settlement and cross-process recovery represent different progress.

Completion returns to acceptance conditions: clear model, correct behavior, resources and operational recovery. Then new boundaries become maintainable system structure.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](33-banking.md) · [Next Chapter](35-design-review.md)
