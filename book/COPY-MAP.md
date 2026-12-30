# Copy map

Maintenance index for every public text in this repository: the book, the website pages and data files,
the demo guides and the imported SDK manuals. Each row names what a text states and the source of truth for it.
When a feature, number or limitation changes, find it here, update every place listed and keep the book and the
site in agreement. The book is reserved-rights text: only factual updates to features, numbers and limitations;
the authorial text otherwise stays unchanged. The book is published in English only.

Rules for every change:

- Every performance number carries its hardware line. Never round, extrapolate or invent a figure.
- Coverage figures: only the directly verified figure is quoted, with its denominator and date. A translation that
  is not complete is never called complete.
- When a figure is superseded, replace it in all places: the chapter, `book/en/complete-manuscript.md`, the
  exports in `book/exports/`, the website page, its data file and the release notes.
- When a limitation is lifted, update the matching "Does not cover" or "not yet" statement.
- Edition names: S++ Community (open source), S++ Enterprise (closed modules); release 26.12 "Altair";
  S++ Language 1.0. "Basic" is not used as a product name in new text.
- No customer material, internal paths or personal contact details.

## Book chapters with factual claims

| Chapter | Claims to keep current | Source of truth |
|---|---|---|
| 10 Parallelism and costs; Appendix C | Worked timing examples (illustrative, not measurements) | Author text; no update needed unless the model changes |
| 19 Transactions | LOCAL joint commit; quantum-first ordering inside a boundary; staged LOCAL/XA commit, AT/SAGA row-image compensation, cross-data-source diagnostic, and NESTED quantum rollback by reverse transfer; `fail` example (Petstore reservation) | spp-basic main (LocalTx, LocalBlocks, DeploymentContracts, StagedMixedModeTest; A-452/A-453); Petstore demo sources |
| 20 Quantum execution | Conservation modes (central store, QService, TCC); which modes are Community or Enterprise; composing several domains on one QService (Enterprise); QService durability by replication; arbitration modes: vote (general) and primary-space for order-book push groups (QService `HostedPushCoordinator`, PHY `hosted.replication`, `hosted.spaces`), both shipping; primary failover by a fixed successor order with a liveness backend (`qservice.liveness`; shipped in 26.12); the website QService card "Two arbitration modes" states the same; section "Several Space Coordinators": why several space coordinators (one per application process, T1/T2), the membership table held by the spaces with its epoch (stale epoch refused and refreshed, admin-signed changes relayed by any space coordinator, admission list with mutual TLS), per-coordinator numbering, log and dedupe window, the shared vote rule (even count: the slowest does not vote), drained markers at a join, also across processes (`qservice.join.drainPollMillis`, `drainWaitMillis`; no automatic liveness registration of space coordinators), hot-standby takeover by resending marked commands with the same conservation ID, order-book push groups: one active space coordinator, successor order, liveness service (in-process timeout or etcd lease), generation fencing with `HOSTED_STALE_GENERATION` and the space-side generation fence, hosted idempotency after failover with its two stated limits, vote replies wait for live returns or dispatch timeout (A-446); replicated order books require one live, caught-up follower receipt (A-485); full replicas and signed rolling replacement (SpaceGroupAdminCli); hosted HTTP 200 uncertainty envelope and same-key retry (HostedCalculateService); one dead rule `qservice.spaces.deadAfterTimeouts` (default 3), links per remote space `qservice.spaces.connections` (1 to 64); limitations stated: standby log stream to another process not shipped, successor's space coordinator started by the deployment; worked example and who-decides-what table; block-by-block join; coordinator hot-standby log; one update is one command (reads see the command-start snapshot); coordinator log keys and restart recovery with its documented double-crash window (Enterprise) | spp-basic main (store selection, deployment scope in README); S++ Enterprise TCC module and QService client; Basic docs/quantum-transfer.md; QService docs/reference/qservice-runtime-keys.md at main dfb222b3 (defaults checked against QServiceKeys); several space coordinators: QService main 890a0e22 (SpaceGroup, SpaceGroupMembership, MajorityQuantumCoordinator join drain, InMemoryRecentEntanglementStatus, CoordinatorLog) and QService main 724fb745 (PRs #1, #2, #4, #5: SpaceLiveness, PrimarySpace, HostedPushCoordinator, HostedSpaceFence, QServiceKeys; design note space-coordinator-design-2026-12); editions page |
| 3–17 Parts I–III code examples | Every SPP, APP and PHY block is a verbatim excerpt of a compiled demo (Petstore) or compiles with its context in `tools/book_snippet_contexts.py`; chapter titles revised December 12, 2026 (6, 13–17) | `tools/check_book_snippets.py` with the CLI built from Basic main; Petstore demo sources |
| 13 Business models; 15 Atomic services; 16 Calculations | Per-member collection bounds (15, moved from 16); positional index `xs[i]` (16); Contextual keywords, `SPP_TECHNICAL_FIELD_NAME` warning, SQL-name quoting (13); set literal `in {..}`, array filter chains, projection and `.sum/.min/.max`, numeric operators (16); absent values and nested lists (16); constants in repository where-terms (12); every snippet compiled with the CLI on Basic main cf2167f9 (A-369 spellings only: no `pick`, no `Scenario serial`, short-name participants, `decimal`, member math, UPPER_SNAKE enum values) | Basic user guide "Names and keywords", tutorial "Sets, filters and aggregates over arrays" and "Numeric operators and properties"; cheat sheet |
| 14 Composing roles, section "Updating a role played in the same domain" | Same-domain played role may use the built-in update (written back to the player row); insert/delete refused; play must map the player key; no two writes to one row; cross-domain plays read-only | spp-basic main `5e34bb28`: `PlayedRoleUpdateTest`, cheat sheet; decision A-377 (G1) |
| 19 Transactions, section "Prepare Quantum Inputs Before the Boundary" | Inputs before the quantum boundary; the `CALC_BEFORE_QUANTUM` diagnostic warns by default and errors with `-Dspp.rule.CALC_BEFORE_QUANTUM=error` | spp-basic main `SppDomain.validateQuantumOrder` |
| 20 Quantum execution, sections "Amounts That Depend on a Balance" and "Prefab functions for longer rules" | Balance-dependent amounts are evaluated by supported stores; typed/logical QService vote paths carry fixed deltas, hosted VOTE evaluates per space; allowed operators; `SPP_QUANTUM_AMOUNT_UNSUPPORTED`, `QUANTUM_TRANSFER_INVALID_AMOUNT`, `QUANTUM_AMOUNT_SCALE`; prefab rules, hash versions, `spp-basic prefab deploy`, `QUANTUM_FUNCTION_UNKNOWN`/`_HASH_MISMATCH`. The text avoids describing how the store evaluates (interpreted today, generated code planned): recheck when the prefab runtime changes | spp-basic `docs/server-side-amount.md`, `PrefabDeclarationTest`, `ServerSideAmountTest`; decision 11-30#2 |
| 20 Quantum execution, subsections "Fault tolerance needs two failure domains", "What a space does, and what it does not do", and the vote/correction paragraphs under "Arbitration modes" | Failure-domain table; no sequencer, no disk, no vote in spaces, no reservation; three kinds of record (space / space coordinator / APP); vote compares per-leg outcomes, not balances; minority corrected per transaction, reverses before redos; DEAD and block join only for a silent space or a failed correction. Principles only, no figures | QService main `890a0e2`: `BlockJoinCrashTest`, `TypedTransferLane` (outcome vote, reverse-then-redo), `MajorityQuantumCoordinator`, `InMemoryParallelQuantumSpace.correctTransaction`; decisions A-240, A-249/A-375, A-252, A-255, A-256, A-384, S-1204-2 |
| 20 Quantum execution, subsection "Three deployment tiers", primary-space takeover and receipt paragraphs, fenced space coordinators; site /releases/26.12/, /articles/whats-new-26-12/, /product/qservice/#deployment | Tiers: Community + PostgreSQL; QService memory mode, at least 3 machines across zones, no disk; memory-mapped primary/follower x2, reply only after covering flush on both (group commit, 1 ms window), no async option; success needs one live, caught-up, non-joining follower, else in doubt; takeover seals from the most advanced verified copy, never short of a confirmed round; fenced coordinator refused on changing operations, ends UNKNOWN; Kubernetes text is guidance only (no chart shipped); QSR v4 / SpaceWire upgrade together. Principles only, no figures | QService main `b56766e2` (reports primary-failover-fix, vote-slow-path, mmap-pair 2026-12); spp-distributed main `2e16cb4` (TS sidecar); decisions A-446, A-484, A-485, A-488, A-489, A-496, A-497 |
| 22 Generation and runtime, section "Sharing PHY Settings Across Domains" | `shared environment`, `inherits`, restated block replaces only restated items, conflict/cycle/unknown-parent errors | spp-basic `docs/phy-environment-inheritance.md`, App.g4 `phySharedEnvironment`, `PhyInheritance`; decision A-060 |
| 23 Separation, section "Serial Numbers Are a Technical Service" | APP `serial` rule and `auto ... serial`; engines shipped (database sequence, gapless counter, in-memory, optional CosId); `SerialEngine`; full replacement by `intercept ... insert` | spp-basic `sdk-tools/docs/user-guide.md` "Technical values"; decision S-1126-2 |
| 24 Performance services, section "What Limits Throughput" | Quantum group update is the system ceiling; reads and ordinary writes scale out; authorization records stay out of the quantum log. Principle only: never add a figure here | Decision A-398 |
| 27 Operations, section "Operating QService (S++ Enterprise)" | Paths `/health/live`, `/health/ready`, `/metrics`, `/admin/status`, `/admin/drain`, `/admin/resume`; `qsvc-admin` commands and exit codes; separate admin port `qservice.admin.port` (local bind default) for space-group changes | QService main `890a0e2`: `HttpQuantumBoundaryServer`, `QServiceAdminCli`, `SpaceGroupAdminServer`, `docs/reference/qservice-runtime-keys.md`; decisions A-350, A-378 |
| 27 Operations, section "Localized Text: Identifiers in SPP, Words in Resources" | APP `i18n`, `template`, `format`; PHY `i18n { resources }`; `APP_I18N_MISSING_KEY`; `spp-basic i18n extract`; `SPP_DISPLAY_CONCAT` | spp-basic tutorial section 9, `ReplyFormats`; decision S-1202-1 |
| Appendix G (G1 prefab row; G5 amount and boundary bullets) | Same facts as Chapters 19 and 20 | As above |
| 21 Recovery | Reversal and compensation (APP compensation rules are generated by S++ Enterprise); "not yet implemented" automatic recovery of committed ordinary stages in the split-storage case | spp-basic saga/compensate implementation; recheck when SAGA recovery lands |
| 22 Generation and runtime | Hosted pushdown into QService; signed archive loading | QService hosted-push implementation and its tests |
| 22 Generation and runtime (section "One Source, Several Runtimes") | Targets `spring-mybatis` and `ts-nest` (commands, emitted stacks, quantum update as one local transaction with ordered locks, unsupported construct = build error); Community single process vs Enterprise distributed (`SPRING_TARGET_ENTERPRISE_REQUIRED`, `TS_TARGET_ENTERPRISE_REQUIRED`); transaction coordinators (Seata, DTM) vs the Java space coordinator; deployment-status table; T2 sidecar proof (payment/refund steps, no performance claim); Spring parity counts (Petstore 68/68, Bank Deposit 90/90, Invoicing 12/12, Wallet ledger 11/11, Booking 9/9 on H2 and PostgreSQL 16.14); no TypeScript count published except the credit card; credit card case box (Apache-2.0, BIAN 14.0, 24 Community domain packages, 138 scenarios, 347 test cases: native, TypeScript on Node 22 with PostgreSQL 16, Spring Boot with MyBatis on H2 with 0 skipped; Enterprise planned, no date). Snippet and emit checks run with the CLI built from Basic main `816d0569` | spp-basic `docs/design/emit-spring-mybatis.md` (phase 1i table), `docs/design/emit-typescript-nest.md`; private S++ Enterprise emit-integration design (public-safe summary only: no estimates, branches or internal paths); spp-credit-card README at main `914615d`. Update when the credit card gains other targets |
| 17 Scenarios; Appendix E | Scenario alias `readonly Scenario a = b;` (target is an atomic service, alias of a scenario is rejected); constant-set membership, `.empty`, `.length` in the language reference. Compiled with the CLI built from Basic main `816d0569` | Basic cheat sheet and `ScenarioAliasEmitTest`; Basic tutorial "Sets, filters and aggregates over arrays" |
| 23 Separation of business and technology (section "Two Ways to Separate Business from Technology") | Current service hooks (read-only participant facts, `complete` in `before`) and planned A-400 input/output wrapper with quantum opt-in. A-402 shows the same order book with default storage or APP bindings for the price grid and FIFO queue. Keep the English manuscript and exports in sync. | spp-basic main at `e4b3928e`, APP grammar and `TechnicalServices`, `docs/reference/app-collection-bindings.md`, `SppLibCollectionsTest` |
| 24 Performance services | Platform libraries referenced from APP (QService platform libraries are Enterprise) | editions page; optimisation-layer rules |
| 14 Composing roles, section "Field Mappings: Filling Role Facts"; Appendix H | A take used as a value never copies a quantum fact onto a quantum role fact (compile error "A take copies no quantum fact"); role players with a composite key work on every target, TypeScript included | spp-basic `TakeQuantumTargetTest`, `BusinessCalculationValidator.reportQuantumTargets`; basicfix8 (`813cb9d3`) |
| 17 Scenarios, section "Keep a Transfer Scenario Small" | Transfer scenarios keep the quantum update and the business record; limits and counters that constrain a transfer are quantum positions with bounds, not version-checked rows. Example compiled with the CLI built from spp-basic main | Decision A-576; `tools/book_snippet_contexts.py` |
| 23 Separation, section "Accept a write now, commit it later"; 24 Performance, section "Cache a Table by Key in APP" | Durable background insert through an APP before hook (`DurableAsyncService`, properties `spp.async.*`, limits, at-least-once); table `readCache` values, invalidation by write set, own-writes rule | spp-basic `docs/durable-async-service.md`, `docs/reference/app-performance-keys.md`; decisions A-579, A-477 |
| 32 Petstore validation | Test counts and the line-count comparison for the Petstore case | spp-basic examples and their test reports |
| 33 Banking; Appendix F | Code-count scope (22 programs), monolith estimate 6,000–10,000 lines, regression counts dated October 13, 2026 | Dated records in `book/references/`; historical, not refreshed |
| 36 CardDemo | Upstream pin `59cc6c2f`; 44 programs, 30,175 COBOL lines; 3,558 cases, 0 differences; 146 files, 4,404 `.spptest` tests; 3,467 of 3,558 fully projected; S++ line counts | `demos/carddemo` evidence and report; `website/static/data/verification/carddemo-programs.csv` |
| 37 GENAPP | Upstream pin `f6f3f4b2`; 31 programs, 8,982 lines; 746 operations, 0 differences; 781 S++ lines including 70 shared | `demos/genapp` evidence; `website/static/data/verification/genapp-programs.csv` |
| 38 S++ Exchange | Coverage figure (a): verified directly, REST, denominator 401; integrated checkpoint totals; what is not translated; perf table with hardware line and date | OPEX translation inventory (suite table and endpoint inventory, commit cited in `opex-coverage-summary.json`); S++ Exchange performance report and `website/static/data/performance/` |
| 39 Claims and evidence | Covers / does not cover per scenario; CardDemo, GENAPP and S++ Exchange totals; durability statement | Same sources as Chapters 36–38 |
| Appendix F | Sources and evidence; QService as a closed Enterprise module; what split-storage tests do not establish (network distribution, XA, Seata AT, TCC) | spp-basic and Enterprise test evidence; update when TCC or distributed acceptance evidence is published |
| Appendix G | Language quick reference for 26.12: declarations, types, operators, removed `SPP_LEGACY_SYNTAX` forms, quantum rules, call rules, names. Every block compiled with the CLI built from Basic main `3b233968` | Basic `docs/spp-cheatsheet.md` and `docs/reference/dates-enums-blank.md`; rerun `tools/check_book_snippets.py` after a language change |
| Appendix I | APP implementation bindings, collection and row-store contracts, the source conformance test, hosted custom-collection support on the generic engine and incompatible fast-path settings, documented typed transfer and credit-coalescing keys | spp-basic `docs/reference/app-collection-bindings.md`, `app-performance-keys.md`, `SppLibCollectionsTest`; QService hosted collection binding implementation |
| Appendix H; Chapter 22 "Choosing a target" | Emit targets and commands, implementation bindings, `as long(P,S)`, hosted keys, L3 placement guidance for the matcher and ingress lanes (qualitative, no figures), `concurrency`, `scenarioPath`, compiler properties, Community and Enterprise split. Blocks compiled as above | Basic `docs/reference/app-performance-keys.md`, `app-collection-bindings.md`, `compiler-properties.md`, `docs/design/emit-spring-mybatis.md`, `emit-typescript-nest.md` |
| Chapter 16 "Date literals, enum values and blank text" | `Date("...")`, `Date(y, m, d)`, `isDate`, enum with values, `isBlank` | Basic `docs/reference/dates-enums-blank.md` |

Pending updates to apply when the source merges:

- Automatic parallel updates and explicit parallel/serial groups: Chapters 9, 10 and 17 if behaviour statements
  change; the tutorial and the user guide.

## Website

| Page or file | Claims | Source of truth |
|---|---|---|
| `website/site_pages.py` home, product, editions, pricing, releases | Edition split, release name, feature lists | Editions decision; spp-basic README deployment scope; release notes |
| `website/site_pages.py` performance page | CardDemo, GENAPP, S++ Exchange correctness tables; S++ Exchange coverage cards; perf tables with hardware line | `website/static/data/verification/*`, `website/static/data/performance/*` |
| Positioning (home hero, pillars, #investors, /investors/, product, QService, /conversion/, /editions/) | Four pillars: reviewable by people; conservation verified by machines; generated order matching at 1.56 million orders/s on one thread of AWS c8a (linked to the throughput table with its hardware line; estimated rows labelled); legacy migration (COBOL proven, RPG/C assessed per codebase) | Approved vision text; QService throughput table; conversion evidence |
| Website `/credit-card/` (home, product, nav) | Apache-2.0, issuer side, BIAN 14.0. 24 Community domain packages, 138 scenarios and 347 test cases from 35 files. All 347 pass on native Java, Spring Boot with MyBatis (H2) and TypeScript (Node 22, PostgreSQL 16). The Spring/PostgreSQL table entry refers to the earlier 291-case suite. | spp-credit-card README and sources at main `914615d`; earlier PostgreSQL coverage in the 291-case release review |
| Website `/get-started/`, `/contact/`, `/sdk/`, `/releases/` | JDK 25 baseline; S++ Community source at spp-basic (rename to spp-community pending); platform device-flow sign-in; no account needed for Community; role addresses sales/support/investors at servpp.com, billing/privacy at servpp.top as in the policy pages | Platform docs `servpp-platform/docs/65-current-client-sign-in.md`; `website/policies/*.md`; `website/site_pages.py` constants |
| Website `/releases/26.12/` status switch | Upcoming vs Released with date | `website/site_config.json` key `release_2612_date` (null = Upcoming; "YYYY-MM-DD" = Released on that date) |
| Website `/pricing/` TEAM seat tiers, plans vs editions, credit packs | TEAM: $200 first seat, seats 2-10 $150, 11-30 $130, 31-100 $100, 101-1000 $80, above 1000 $50 per seat per month (copied exactly from the seat bands in spplang `servpp-platform/src/main/spp/membership/membership.spp` `calculateMembershipQuote`). Plan features per `membership.spp`: PRO, ULTRA and TEAM include distributed deployment; ULTRA and TEAM also include cloud containers; PLUS none. Credit packs $100/200 credits, $200/500, $500/1,500 (A-237, decision A-411), shown only when `site_config.json` `show_pack_prices` is true; flip it only after the platform release with these tiers is live | `membership.spp`; decisions A-237, A-411 |
| Performance page `#cpu-ladder` | CPU ladder: measured AWS c8a row (AMD EPYC 9R45, Zen 5) plus estimates scaled by PassMark single-thread scores; always labelled "estimated, not measured, about +/-30%" | AWS c8a measurement; PassMark single-thread ratings (cpubenchmark.net) |
| Performance page `#deployment-modes` | Six topologies, fault list, 56 runs / 2,135 journeys, 0 wallet mismatches, what is not covered | S++ Enterprise deployment-modes test report |
| `website/static/data/verification/opex-coverage-summary.json`, `opex-checkpoints.csv` | Coverage figure (a), checkpoint totals per suite | OPEX translation inventory at the cited commit |
| `website/static/data/verification/carddemo-programs.csv`, `genapp-programs.csv`, `oss-slices.csv` | Per-program and per-slice results | Demo evidence directories |
| `website/static/data/performance/*` | Raw passes and summaries | Performance reports at the cited commits |
| `/reference/string-operators/` | Text operator rules | spp-basic `docs/requirements/string-operators-v1.md` |
| `website/articles/*` | Dated "what's new" articles | The release they describe; not rewritten after publication except for factual errors |
| `website/manuals/` | Imported SDK manuals pinned in `upstream.json` | spp-basic at the pinned revision; local patches listed per file |

## Release-window gates (G1-G6, promo scripts)

- G4 (ladder, 1 microsecond target): the hand-written ladder numbers stay internal. Allowed as a labelled estimate next to the
  measured e3 figure (owner decision 2026-12-12): the CPU ladder on the performance page, never without the measured e3 row and its
  hardware line. epyc numbers are not publishable.

## SDK manuals (spp-basic, imported into the site)

| File | Kept current with |
|---|---|
| `docs/tutorial/spp-tutorial.md` | Language changes that a first application meets |
| `sdk-tools/docs/user-guide.md` | CLI, operators, rules of placement, quantum stores, client retries, interop |
| `sdk-tools/docs/builtin-technical-services.md` | Technical services, idempotency, web ingress status codes |
| `README.md`, `EXTENSION-CONTRACTS.md` | Deployment scope of S++ Community; extension interfaces |

After a manual change merges in spp-basic, re-import it here (`website/build_manuals.py`, `upstream.json`) and
drop any local patch that the upstream text now covers.

## Demo guides

| Guide | Kept current with |
|---|---|
| `demos/carddemo/README.md`, `demos/genapp/README.md` | Their evidence directories and the performance page |
| `demos/opex-exchange/README.md` and its walkthrough page | The running demo and Chapter 38 |
| `demos/petstore`, `demos/bank-deposit` | spp-basic examples |
| Open-source slice READMEs | Reviewed before they become public |

## Book publications

`book/exports/` holds the PDF, Markdown and HTML exports of the English book. Regenerate them at each release
window, after the last text change, as described in `website/README.md` ("Reserved-rights PDF publications").

## Open items

- Several chapters cite companion notes in `book/references/` that are written in Chinese. For each, write an
  English version or fold its content into the citing chapter, then retire the Chinese note.
