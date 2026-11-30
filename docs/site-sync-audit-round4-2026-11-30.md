# Site sync audit, round 4, 2026-11-30

Baseline: spp-examples `c8d25fb` (pinned Basic `286efe2`). Compared against Basic `main` at `5ee037c` (18 commits, `286efe2..5ee037c`, read one by one). QService was not re-compared in this round: no QService commit is covered by this task.

| Basic change | Site impact | Status |
| --- | --- | --- |
| Multi-take roles: takes supplied together are joint; performers bound only for roles with several takes; a blank unidentified role is not materialized (`becadff`, `8ab708f`, `1953ff7`) | Book chapter 14 (and manuscript), new article | fixed |
| Runtime hot path: per-class bean-property and reflective-lookup caching, no repeated service description per call (`92eb67e`, `99db3ba`, `64a7fb2`, `745e40c`, `35dfb1e`); harness `f51b48e` | Short note in the new article. The only figures quoted (21.6 to about 260 deposits per second, BIAN proof-of-concept loop) come from the commit messages and are labelled single-machine observations | fixed |
| APP interface adapters: `@parameter` method, `@payload`, `@rejectionStatus`, `openApiClient` PHY adapter, dispatcher, plain-decimal money (`87612c0`, `31c673c`, `feb4e27`) | New section in book chapter 22 (and manuscript), new article. The event-publishing part of `docs/app-interface-adapters.md` is a design note, not built; described as such, not as a feature | fixed |
| Composed QService domains: several domains on one QService, service-enforced invocation bounds and committed reads in the client, per-domain quantum definitions (`QUANTUM_DEFINITION_CONFLICT`), plays without quantum need no coordinator (`ee4cb84`, `b71bec5`, `db171fb`, `566ceb4`) | Chapter 20 paragraph (and manuscript), new article, user guide re-pinned | fixed |
| Order-independent resolution: validate all domains before generating, two-pass APP compilation, several APP files per domain, mutual plays (`5ee037c`) | Chapter 22 paragraph (and manuscript), new article | fixed |

## Manuals

`website/manuals/upstream.json` re-pinned to `5ee037c`. Only `sdk-tools/docs/user-guide.md` changed upstream. It now says that, with one QService, every leg of the transaction is netted into one command. Because the bounds semantics are being unified on a separate branch and the site must not state "net" or "per leg" until then, the sentence is reworded locally (the transaction reaches the service as one `ONE_PHASE` command). This second local patch is recorded in `localPatch` next to the existing diagnostic-link patch; drop it when upstream settles the wording. The tutorial, built-in services text, samples and demos are byte-identical upstream (`examples/` has no change in the range).

## Not documented

- Saga/compensation, DTM, blankable key parts and cross-domain write-back: not on Basic `main`.
- The semantics of bounds (net per command or per leg): left in the existing neutral wording pending unification. Existing chapter 20 text that predates this round ("checked after each leg" for the local case) was not touched; revisit when the unification lands.
- Event publishing from committed flow: design note only.

## Unverified

- Performance figures are the authors' commit-message numbers; this round did not reproduce them.
- `/sdk/validation/` still carries upstream's October validation counts (open since round 1).

## Demos

Built Basic `5ee037c` from a clean clone into a private Maven repository and ran `mvn clean test` on the site demos; both demos pass, zero failures: petstore 42 tests (1 skipped, the opt-in performance probe), bank-deposit 90 tests (online Maven with the private repository, because the empty private repository lacked plugins offline).
