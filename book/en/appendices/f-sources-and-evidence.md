# Appendix F — Sources and Verification Evidence

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

This appendix lists the sources behind the book: design documents, language references, test records and line counts. For each claim it says what was measured, when, and what the evidence does not cover. Open issues between documents are tracked in the project's issue records, not in this book.

## F1 Theory and Methods

|Reference|Coverage|
|---|---|
|S++ Concepts and Applications (maintainer reference: `../../../../spp/docs/cn/concept.md`)|Service model, decomposition, quantum services, polymorphism, separation and performance|
|S++ Modeling (maintainer reference: `../../../../spp/docs/cn/modeling.md`)|Shop participants, identity, agreements and storage|
|Scenario Composition Design (maintainer reference: `../../../scenario/docs/Composit.docx`)|Categories, dependency groups and scheduling|
|Application Framework Design (maintainer reference: `../../../lang/doc/ApplicationFrame.docx`)|Runtime, technical handling and transactions|

The neighboring spp repository must be obtained separately. Relative source references require that checkout beside this repository.

## F2 Language and Engineering Specifications

|Topic|Reference|
|---|---|
|Meaning and participation|[Business model boundaries](../../references/spp-business-model-boundary.md)|
|Query, identity and control|[Participant execution](../../references/spp-participant-execution.md)|
|Calculation rules|[Atomic calculation](../../references/atomic-calculation-services.md)|
|Representation and rounding|[Numeric semantics](../../references/numeric-physical-semantics.md)|
|Quantum bounds|[Call bounds](../../references/quantum-call-bounds.md)|
|Ownership, commit and recovery|[Transaction/storage](../../references/transaction-storage-v1.md)|
|Environments and resources|[Deployment/physical configuration](../../references/deployment-environments-and-physical-defaults.md)|

Petstore counts retain the separate baseline in F7. Bank source and newly added capabilities are checked against main revision `0fafa21d`. Specifications state goals and constraints, source expresses implementation, and runtime records evidence specific paths. No single layer replaces the others.

## F3 Petstore Functional Verification

[October 13, 2026 technical-service verification](../../references/app-technical-services.md) records 1,123 passing tests: language 362, runtime 617, generator 105, Petstore 39, with zero failures, errors or skips. Coverage includes matching, compilation, phases, access rejection, observer isolation, concurrency and replay. Remote proxies use controlled transport, without real cross-JVM acceptance. The [Petstore example](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/technical-services.md) shows all-service tracing. Capability comes from main revision `65c766fc`; this book cites existing records.

[October 13 failure handling](../../references/spp-transaction-failure-handling.md) records 1,104 develop tests: language 356, runtime 607, generator 105, Petstore 36, all passing without skips. [Reservation evidence](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/reservation-failure-handling.md) covers insufficient stock, ordinary-save fault and replay. Framework tests separately establish real JDBC settled inverse before fail. Petstore used LOCAL, not real distributed TCC/external quantum acceptance. These are cited records, not tests rerun for the manuscript.

[October 12 final regression](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/regression-2026-10-12-conserved-transfers.md) records 1,080 passing tests: lang 340, appframe 581, generator 105, appframe-seata 20, Petstore 34; no failures, errors or skips.

That record also covers complete Chrome flows in develop, three-JVM testing with four isolated file databases, and shop restart. After shutdown, checks compare fund totals, per-goods stock/supply and per-transaction delta sums.

Temporary log paths identify original evidence; independent environments must rerun commands to obtain their own results. [Known limitations](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/known-issues.md) cover opening retries and split zero recovery, detailed in [recovery design](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/quantum-opening-recovery.md). Functional regression is not Appendix C's serial/parallel benchmark.

## F4 Verification of the Bank Deposit Case

The bank deposit case has completed its migration to current syntax and runtime protocols. Its [production source](../../../demos/bank-deposit/src/main/spp/bankdeposit) uses only SPP, APP and PHY, with no handwritten production Java. SPP does not use `try/catch/throw`; generated Java and runtime internals can still use exception handling for technical failures. Historical source remains for rule comparison, not as current executable examples.

This section checks the case against main revision `0fafa21d` and cites existing repository evidence. The manuscript update did not rerun bank tests. The [latest verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) preserves commands, results and scope by batch:

|Verification Batch|Result|Scope|
|---|---|---|
|October 13, 2026 clean develop joint regression|1,226 tests; zero failures, errors or skips|Language 366, runtime 628, generator 107, bank case 86, Petstore 39; internal recipient accounts, historical snapshots and included fault/concurrency tests|
|Subsequent testing bank regression|86 tests; zero failures or errors, two skips|Separate quantum and ordinary H2 data sources in one JVM; two LOCAL-only commit-fault tests skipped|
|Independent reversal-preview tests|Two passing tests in each of develop and testing|No preview writes; formal reversal preserves later deposits; missing originals are rejected without side effects|
|Chinese workbench verification|Backend tests and browser flows pass in both environments|Exact decimal display, negative-amount rejection, preview, reversal, receipt lookup and mobile layout; see [workbench acceptance](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/web-workbench.md)|

Split-storage testing does not constitute complete acceptance of real network distribution, XA, Seata AT or TCC. Independent JVM restart and forced exit after confirmed settlement cover their specified persistence paths, not automatic resolution of interrupted or unknown commits. Later targeted tests must not be added together and represented as one unexecuted joint regression.

The [completion audit](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/completion-audit.md) identifies implemented scenarios, storage, transactions and technical capabilities. The [86-entry historical migration inventory](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/legacy-entry-migration.md) lists evidence, differences and unmigrated parts entry by entry. Those 86 historical entries and the 86 JUnit tests above are different measures; equal numbers do not establish one-to-one equivalence.

[Known issues](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/known-issues-latest.md) retain boundaries for committed ordinary Saga recovery, persisted pending authorization and cross-process resumption, automatic confirmation of unknown settlement, and durable auditing of every invocation. A split-storage failure can restore quantum funds while leaving ordinary committed facts. The system explicitly reports `RECOVERY_REQUIRED` and `handled=false`, not complete rollback.

[Source mapping](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/source-map.md) gives current directories and original rule locations. Source derivation, mathematical expectations, demonstration inputs, generated execution comparisons, original COBOL execution and bank-confirmed results represent different evidence levels. Case success does not establish every bank policy or original-system output equivalence.

## F5 QService References

The neighboring qservice repository's SPP boundary contract (maintainer reference: `../../../../qservice/docs/spp-qservice-boundary-contract.md`) and quantum design (maintainer reference: `../../../../qservice/docs/qservice-early-design.md`) describe commands, durable identities, lookup and recovery.

QService is a closed-source S++ Enterprise module. It has separate artifacts and baselines. Verify the backend protocol actually integrated; independent-project tests do not extend to arbitrary deployments.

## F6 Using Evidence

Parsing establishes accepted expression; compilation checks artifacts; runtime exercises paths; fault/restart tests cover specified recovery. Performance needs workload/resources.

For each claim, identify participants, behavior and configuration, then input, expectation, result and fault scope. These connections make conceptual arguments reviewable as engineering practice.

## F7 Petstore Code-Size Statistics

The figures in this section describe their recorded source baseline. Subsequent English/USD presentation and expanded source formatting change physical line counts; they do not retroactively change these measurements.

On October 13, 2026, source at book branch `5b9b182c` was measured; that manuscript change did not alter demo source. develop generation began with no existing generated Java directory, excluding stale files. Run at root:

```bash
mvn -pl :petstore-demo -am package -DskipTests -Dspp.environment=develop
```

Inputs are `.spp`, `.enum`, `.app` and `.phy` under `demos/petstore/src/main/spp/`; output is `.java` under `demos/petstore/target/generated-sources/openapi/src/main/java/`. Excluded are tests, pages, resources, build scripts, generator and shared runtime dependencies. Java includes both S++ and OpenAPI generation. Reproduce in a clean directory and recount after source/tool changes.

|Category|Files|Physical Lines Including Blanks/Comments|Code Lines|
|---|---:|---:|---:|
|SPP|63|1,104|999|
|Enums|2|25|18|
|APP|4|126|117|
|PHY|4|222|214|
|Inputs total|73|1,477|1,348|
|Generated Java|962|131,107|100,151|

Models account for 64,431 code lines, services 21,031, interfaces/handlers 14,535, and mapping/configuration 154. Model and request/response expansion is substantial; every line is not independently designed business logic.

This script removes blank, line-comment and block-comment lines while preserving comment symbols in strings and brace-only lines. It fits this source, not every language construct:

```python
from pathlib import Path
import re

pattern = re.compile(
    r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*[\s\S]*?\*/'
)

def code_lines(source):
    def remove_comment(match):
        token = match.group()
        if token.startswith(("//", "/*")):
            return "\n" * token.count("\n")
        return token
    source = pattern.sub(remove_comment, source)
    return sum(bool(line.strip()) for line in source.splitlines())

source_root = Path("demos/petstore/src/main/spp")
java_root = Path("demos/petstore/target/generated-sources/openapi/src/main/java")
for suffix in (".spp", ".enum", ".app", ".phy", ".java"):
    root = java_root if suffix == ".java" else source_root
    files = sorted(root.rglob("*" + suffix))
    sources = [path.read_text(encoding="utf-8") for path in files]
    print(suffix, len(files),
          sum(len(source.splitlines()) for source in sources),
          sum(code_lines(source) for source in sources))
```

SPP can place multiple declarations/calls on one line, while Java formatting, accessors and request/response types expand lines. This is version-specific scale, not a universal expressiveness, productivity or speed ratio. Exact handwritten Java comparison requires an independent implementation with equivalent business, capability and acceptance. The following is an estimate by responsibility.

### Estimate with Common Java Frameworks

Assume Spring Boot + MyBatis + Lombok, existing reusable components, no separate remote interface for every internal operation and no manually expanded accessors. Lombok provides model boilerplate, MyBatis SQL mapping and Spring declarative transactions. Their source is dependency, not project-maintained code. See [Lombok Data](https://projectlombok.org/features/Data), [MyBatis Mapper](https://mybatis.org/mybatis-3/sqlmap-xml.html) and [Spring transactions](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative.html). Documentation establishes capabilities; estimates are the book's engineering judgment, not vendor benchmarks.

|Maintained Content|Estimated Lines|Basis|
|---|---:|---|
|Models, DTOs and enums|1,000–2,000|Four domains, reused models and Lombok|
|Entries, conversion and mapping|1,000–2,000|34 scenario boundaries|
|Orchestration, calculation and eligibility|3,000–5,000|Approximately 90–150 per scenario including shared rules|
|Persistence, SQL, mappings and schema|2,000–4,000|Facts, snapshots, version conditions and associations|
|Conservation, idempotency and recovery integration|2,000–5,000|Bilateral deltas, bounds, original confirmation and phase recovery|
|Domain calls, environments and technical errors|1,000–2,000|Local/remote adaptation, resources and environment selection|
|Total|10,000–20,000|Java, SQL/Mapper and necessary configuration|

Responsibilities are allocated to avoid duplication: business rejection belongs to scenario/checks; timeout confirmation to recovery/technical handling. Proposed general cache pruning and full security/governance not yet implemented in the case are excluded, as is developing the shared framework itself.

A conventional monolith with local transactions, merged models, less domain adaptation and only local rollback may need 6,000–10,000 lines. That narrower scope omits domain deployment and its confirmation/recovery and is not an equivalent-capability baseline.

Mature accounting, idempotency and coordination middleware reduces handwritten code; building such general facilities can exceed these ranges. Formatting also matters. Ten to twenty thousand describes maintenance scale, not an exact productivity multiplier or development time.

## F8 Test Parity Across Runtimes

The same `.spptest` suites can run against every emit target (Appendix H). The table gives the number of tests that pass on each runtime, with 0 differences from the native S++ Community run. For CardDemo, the Native column was measured on the full suite (146 files, 4,404 tests), which is in the public demo in this repository; all pass (tools/run-spptest.sh, Basic 26.12). The Spring Boot and TypeScript columns were last measured on the earlier 3,823-test suite (126 files) and have not been re-run.

|Demo|Native|Spring Boot, H2|Spring Boot, PostgreSQL|TypeScript|
|---|---|---|---|---|
|AWS CardDemo|4,404|3,823|3,823|3,823|
|IBM GENAPP|842|842|842|842|
|Bank deposit|90|90|90|90|
|Petstore|42 (+1 skipped)|68|68|28|
|Credit card platform|347|347|291 (earlier suite)|347|

Petstore counts differ per runtime because each runtime's suite has its own test set; they are not meant to be equal. GENAPP's generated project uses no database tables, so the PostgreSQL run verifies datasource wiring, not DB-backed logic.

## F9 Open-Source Slice Demos

Eleven slices of widely used open-source projects were rewritten in S++ and replayed against the unmodified upstream code at a pinned commit: 153,113 cases and 1,959,885 compared fields, with no unexplained difference. Each demo directory holds the S++ source, the case generator, the oracle driver, the recorded evidence (comparison, mutation check, line counts), the upstream license and a NOTICE; the upstream source is fetched at the pinned commit and is not stored in the repository. Hyperswitch has 624 cases where the original computes money in floating point; those are classified departures against the exact decimal value. OFBiz has 165 classified departures. The per-slice figures, pinned commits and out-of-scope parts are in the downloadable `oss-slices.csv` on the Performance and test data page.

|Upstream project|Demo directory|License|Slice|Cases|
|---|---|---|---|---|
|Apache Fineract|[`demos/fineract`](https://github.com/lidonge/spp-examples/tree/main/demos/fineract)|Apache-2.0|Loan repayment schedule generation|2,880|
|Kill Bill|[`demos/killbill`](https://github.com/lidonge/spp-examples/tree/main/demos/killbill)|Apache-2.0|Recurring and fixed invoice items, proration|7,697|
|Formance Ledger and Numscript|[`demos/formance`](https://github.com/lidonge/spp-examples/tree/main/demos/formance)|MIT|Numscript posting semantics|7,620|
|eShop Ordering.Domain|[`demos/eshop`](https://github.com/lidonge/spp-examples/tree/main/demos/eshop)|MIT|Order, order item and buyer aggregates|69,669|
|Apache OFBiz manufacturing|[`demos/ofbiz-bom`](https://github.com/lidonge/spp-examples/tree/main/demos/ofbiz-bom)|Apache-2.0|Bill of materials explosion|9,400|
|Solidus|[`demos/solidus`](https://github.com/lidonge/spp-examples/tree/main/demos/solidus)|BSD-3-Clause|Promotion calculators, default tax, eligibility rules|9,000|
|Hyperswitch|[`demos/hyperswitch`](https://github.com/lidonge/spp-examples/tree/main/demos/hyperswitch)|Apache-2.0|Amount conversion, surcharges, status rules|29,041|
|Cbox Tax|[`demos/cbox-tax`](https://github.com/lidonge/spp-examples/tree/main/demos/cbox-tax)|MIT|EU VAT place of supply, rate bands, invoice rounding|3,840|
|Kamra PMS|[`demos/kamra-pms`](https://github.com/lidonge/spp-examples/tree/main/demos/kamra-pms)|Apache-2.0|Hotel inventory, pricing, cancellation fees, folio|4,846|
|LoyaltyOS|[`demos/loyaltyos`](https://github.com/lidonge/spp-examples/tree/main/demos/loyaltyos)|MIT|Points earn, redeem, expire, reverse|4,800|
|ClaimPilot|[`demos/claimpilot`](https://github.com/lidonge/spp-examples/tree/main/demos/claimpilot)|MIT|Insurance rating, endorsement planning, claim handling|4,320|

These are differential tests on seeded grids. They are evidence, not a proof of equivalence.

---

[Appendix Contents](README.md) · [Full Book Contents](../README.md) · [Previous](e-language-and-build.md) · [Next](g-language-reference-2612.md)
