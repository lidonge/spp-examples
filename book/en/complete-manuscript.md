# Role-Oriented Service Architecture

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

S++ (SPP): Modeling, Language Mechanisms and Engineering Practice

## Contents

- [Part I — The Basic Model of Roles and Services](#section-00)
  - [Chapter 1 — From Objects to Business Activities](#section-01)
  - [Chapter 2 — Service Equals Participants Multiplied by Behavior](#section-02)
  - [Chapter 3 — Roles and Business Identity](#section-03)
  - [Chapter 4 — Service Categories and Scenario Organization](#section-04)
  - [Chapter 5 — Quantum Behavior and Quantum Services](#section-05)
  - [Chapter 6 — Superposition, Commutativity and Entanglement](#section-06)
  - [Chapter 7 — Queries, Calculations, Validations and Ordinary Updates](#section-07)
  - [Chapter 8 — Reusing Services and Scenarios Through Role Polymorphism](#section-08)
- [Part II — Service Cooperation and Execution](#section-09)
  - [Chapter 9 — Service Cooperation and Execution Order](#section-10)
  - [Chapter 10 — Parallel Execution and Service Call Costs](#section-11)
  - [Chapter 11 — Minimum Service Granularity and Deployment Principles](#section-12)
- [Part III — Expressing Roles and Services in S++](#section-13)
  - [Chapter 12 — Responsibilities of SPP, APP and PHY](#section-14)
  - [Chapter 13 — Entity, Reference, Role and Contract](#section-15)
  - [Chapter 14 — Role Composition and take Relationships](#section-16)
  - [Chapter 15 — Four Categories of Atomic Service](#section-17)
  - [Chapter 16 — Calculation Rules and Collection Participants](#section-18)
  - [Chapter 17 — Serial and Parallel Scenarios and Contract Formation](#section-19)
- [Part IV — Consistency and Execution Guarantees](#section-20)
  - [Chapter 18 — Business Facts, Participant Identity and Storage Ownership](#section-21)
  - [Chapter 19 — Transaction Boundaries, Execution Plans and Deployment Capabilities](#section-22)
  - [Chapter 20 — Quantum Properties, Call Bounds and Conserved Settlement](#section-23)
  - [Chapter 21 — Rollback, Inverse Transactions, Reversals and Compensation](#section-24)
  - [Chapter 22 — Generation, Physical Resources and Runtime Configuration](#section-25)
- [Part V — Separating Business and Technology](#section-26)
  - [Chapter 23 — Benefits of Separating Business and Technology](#section-27)
  - [Chapter 24 — Performance Through Caching and On-Demand Data](#section-28)
  - [Chapter 25 — Encryption, Fingerprints and Security Services](#section-29)
  - [Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution](#section-30)
  - [Chapter 27 — Runtime Governance and Technical Evolution](#section-31)
- [Part VI — Complete Petstore Practice](#section-32)
  - [Chapter 28 — Identifying Roles, Behavior and Services from Requirements](#section-33)
  - [Chapter 29 — Opening at Zero, Funding and Stock Receipt](#section-34)
  - [Chapter 30 — Quotation, Ordering, Payment and Shipping](#section-35)
  - [Chapter 31 — Cancellation, Returns, Reservations and Failure Handling](#section-36)
  - [Chapter 32 — Technical Configuration, Deployment and Integrated Verification](#section-37)
- [Part VII — Advanced Cases and Architectural Methods](#section-38)
  - [Chapter 33 — Bank Deposits, Repayment Allocation and Reversal](#section-39)
  - [Chapter 34 — Migrating an Existing System: Object-Oriented and Legacy Code](#section-40)
  - [Chapter 35 — Architecture Review: Modeling Method, Scope and Limits](#section-41)
  - [Chapter 36 — Case Study: AWS CardDemo (COBOL, CICS, VSAM, Db2)](#section-42)
  - [Chapter 37 — Case Study: IBM GENAPP (COBOL, CICS, Db2 Insurance)](#section-43)
  - [Chapter 38 — Case Study: S++ Exchange, Rebuilt from the Open-Source OPEX Exchange (Kotlin, Partial Conversion)](#section-44)
  - [Chapter 39 — Feature Scenarios: Claims Checked Against the Cases](#section-45)
- [Appendices](#section-46)
  - [Appendix A — The Service Model and Formal Derivations](#section-47)
  - [Appendix B — Conditions for Exchange, Reordering and Parallelism](#section-48)
  - [Appendix C — Performance Models and Experimental Methods](#section-49)
  - [Appendix D — Quantum Services and Conservation Mechanisms](#section-50)
  - [Appendix E — Language and Engineering Reference](#section-51)
  - [Appendix F — Sources and Verification Evidence](#section-52)
  - [Appendix G — S++ Language Quick Reference (Release 26.12)](#section-53)
  - [Appendix H — Emit Targets, APP Keys and Implementation Bindings (Release 26.12)](#section-54)
  - [Appendix I — Moving Work into APP: Writing Implementation Classes (Worked Example: S++ Exchange)](#section-55)


---

<a id="section-00"></a>

# Part I — The Basic Model of Roles and Services

Part I establishes behavior-centered modeling, the participant–behavior service model, role identity, atomic service responsibilities, quantum conservation, and role-based reuse. Execution costs and deployment belong to Part II; language syntax and formal proof obligations are developed in later parts and appendices.


---

<a id="section-01"></a>

# Chapter 1 — From Objects to Business Activities

Object-oriented modeling starts with entities and assigns operations to them. Role-oriented modeling starts with a business activity: its objective, participants, rules and completion conditions. Both can use objects; the difference is which concept organizes the model.

## The Modeling Subject

For a purchase, an object-oriented design may begin with Customer, Product, Inventory and Order, then distribute purchasing across their methods. Each method can be correct while the purchase remains incomplete.

A role-oriented design instead asks:

1. What business result constitutes a completed purchase?
2. Which participating capacities are required?
3. Which facts and changes establish that result?
4. Which operations must succeed together?

The model identifies Buyer, Goods and Seller as participating roles; concrete entities provide their facts. Roles are defined in [Chapter 3](part-01-roles-and-services/03-roles.md), while the reusable behavior is organized through services and scenarios.

## Actions Are Not Complete Behavior

Setting an order status, reserving inventory or sending a payment request is an action. Purchasing is a behavior with an objective and a completion criterion. If inventory is reserved but the order agreement is not established, the complete behavior has not succeeded, regardless of the success of an individual operation.

Similarly, serialization and transport are useful operations, but are not business completion criteria. The business result determines which actions matter and which effects require joint settlement or recovery.

## One Running Example

Alex purchases two units of goods from a store. The activity must establish eligibility, agreed quantity and price, an inventory commitment and an order record. A successful outcome satisfies those terms together. The model then assigns the necessary responsibilities to participants rather than declaring any single object's method to be the whole purchase.

This change of starting point does not eliminate entities or their data. It makes their *capacity in an activity* and the *activity's result* explicit. The next chapter gives that relationship a compact expression.


---

<a id="section-02"></a>

# Chapter 2 — Service Equals Participants Multiplied by Behavior

A transfer behavior cannot identify a payment without a source, destination and agreed terms. Two accounts, conversely, do not move money merely by existing. A business result depends on both the participating capacities and the behavior applied to them.

## The Service Model

The conceptual expression is:

```text
B = p × b
B: business activity or result
p: participant (or structured combination of participants)
b: behavior applied in their business capacities
```

The word *service* in the familiar phrase “service = participants × behavior” denotes a complete business activity. In SPP's language model, an atomic **service** has one defined responsibility, while a **scenario** composes services and participants toward the complete objective. These are different levels of description.

The multiplication sign expresses *joint contribution to a business result*, not the numerical product of a database object and a function. Its important consequence is that a behavior cannot be interpreted independently of participant roles and their contracts. Payment, refund and wallet funding may share a transfer mechanism but have different sources, destinations, permissions and business meanings.

## Contribution, Decomposition and Composition

A complex activity can be analyzed into smaller responsibilities:

```text
Purchase = eligibility + quotation + inventory commitment + order formation
```

This is a decomposition of responsibilities, not an arithmetic equality of money or inventory. A scenario can compose the corresponding services, preserve dependencies and define the common completion result.

For a *fixed participant context* and a composition operator that preserves the behavior's meaning, one may express a distributive modeling rule:

```text
p × (b1 ⊕ b2) ≡ (p × b1) ⊕ (p × b2)
```

Here `⊕` means a specified composition of compatible activities and `≡` means equivalence of the intended business result. This is conditional: the component behaviors must have well-defined roles, contracts, ordering and failure semantics; neither the algebraic notation nor S++ syntax alone proves arbitrary distribution or reordering. Appendix A develops the formal assumptions.

## The Boundary Between Service and Scenario

For payment, querying payer facts, validating eligibility, calculating the amount and transferring funds are separate responsibilities. A scenario binds them to the order and payment agreement, establishes the transaction boundary and determines whether the entire payment completed.

This separation lets a service remain precise without pretending it alone represents the complete business. Chapters 4–7 define the atomic categories and their guarantees.


---

<a id="section-03"></a>

# Chapter 3 — Roles and Business Identity

An entity is a concrete business subject; a role is the capacity in which it participates. Product may have a catalog name and specifications, while Goods adds selling status and price. These facts are related but need not have the same owner.

## Facts, Qualification and Identity

A person can play Buyer and Merchant, but membership tier belongs to Buyer while store identity belongs to Merchant. Creating the person does not automatically establish authorization to trade. Eligibility and role-specific facts must be established for the participation in question.

Conversely, a person or a company may play Buyer when each satisfies the Buyer's contract. Role polymorphism is treated in [Chapter 8](part-01-roles-and-services/08-polymorphism-and-separation.md); here the issue is how the participating identity is modeled.

## Relationships Can Be Roles

A cart line depends on both a Buyer and Goods. Its quantity is a fact of their relationship, not a permanent property of either player alone. A composed role can express those participants together:

```spp
Role CartLine {
    Buyer;
    Goods;
    int quantity;
}
```

A role can itself play another role. Goods used in an OrderLine may provide current product facts, while OrderLine separately retains agreed quantity, unit price and description. A later price or name change must not rewrite the historical agreement.

## Composition Is Not Flattening

A participant member declares intrinsic role composition. When a `take` relationship supplies players, it joins them with those required members; distinct `take` alternatives are not replacements for the role's intrinsic structure. Intermediate role identities remain meaningful. [Chapter 14](part-03-the-spp-language/14-take.md) specifies these rules.

A service names each participant once by its role. If two cash drawers appear in a transfer, source and destination are distinct participating roles even if they have the same underlying entity type; [Chapter 15](part-03-the-spp-language/15-atomic-services.md) shows how rules refer to them.

Extensible roles also have stable storage identities. APP maps player associations without replacing a role's own primary key; inline versus separate-table storage is a technical choice, not a change in business uniqueness.

Roles therefore distinguish *what an entity is*, *how it participates* and *which facts belong to that participation*.


---

<a id="section-04"></a>

# Chapter 4 — Service Categories and Scenario Organization

A business scenario should expose distinct responsibilities rather than disguise an entire workflow as one operation. SPP classifies business services by the effects they are allowed to have.

## Business and Technical Responsibilities

Checking whether a buyer may pay is a business validation. Checking a message signature is technical security. The former belongs to business meaning; the latter supports trustworthy execution. Protocols, serialization and database connections should be provided through technical contracts without changing the underlying business rule.

## Atomic Categories

| Category | Responsibility | Payment example |
|---|---|---|
| Query | Obtain and confirm participant facts | Load order and payer |
| Validation | Decide whether execution may continue | Check eligibility |
| Calculation | Derive results from prepared facts | Determine amount due |
| Update | Apply prepared business changes | Transfer funds or save a receipt |

The update category has two distinct forms:

- **Ordinary update** persists descriptive facts or status, such as an address or order state.
- **Quantum service** applies conserved deltas to quantifiable transaction properties, such as balances or available/reserved inventory.

Classification follows meaning, not data type: a numeric selling price may be descriptive, while inventory quantity is transactional. Quantum services receive their own definition in [Chapter 5](part-01-roles-and-services/05-quantum-services.md).

## Scenarios Define Completion

A payment scenario identifies participants, confirms facts, validates conditions, prepares the amount, settles funds and records the agreed outcome. Not every scenario uses every category—for example, quotation can finish without settling a quantum change.

The atomic categories make effects visible. The scenario provides the composition, ordering, boundary and completion criterion. Detailed call restrictions appear in [Chapter 7](part-01-roles-and-services/07-business-service-characteristics.md); the language syntax appears in Part III.


---

<a id="section-05"></a>

# Chapter 5 — Quantum Behavior and Quantum Services

A descriptive update records information; a quantum service transfers a measurable business quantity. Money, stock and reserved inventory require source, destination, amount, bounds and a settlement result rather than merely a new stored value.

## Definition and Minimum Unit

A **quantum service** is the conserved transfer between two quantum properties within one business dimension. Its minimum unit is a paired decrement and increment:

```text
A.balance -= 100 USD
B.balance += 100 USD
sum of deltas = 0 USD
```

The two changes form one indivisible business transfer. Crediting B without debiting A, or committing only A, does not satisfy the service. Different dimensions such as USD and item counts are not added to claim conservation. Sources for wallet funding or inventory receipt must also be explicit, even when the counterparty is an internal account or supply role.

## Deltas Instead of Stale Values

Suppose a wallet is queried at 500 USD, receives 20 USD and then makes a 100 USD payment. A stale assignment of 400 would lose the receipt. The transfer instead applies `−100` to the settled state, yielding 420 USD if those are the only changes.

The service describes *the change* rather than fixing the eventual observed balance. The executor must check the permitted bounds against the authoritative state and decide the complete conserved transfer. Chapter 20 describes call bounds and settlement; this definition makes no promise that application-side reads protect them.

## Settlement Guarantees

A correct quantum execution must provide:

- **Atomicity and conservation:** the paired change succeeds or fails as one result.
- **Bound enforcement under contention:** simultaneous debits cannot overspend a lower bound.
- **Idempotent confirmation:** retrying after a lost response must not repeat a settled transfer.
- **Traceability and inverse recovery:** original deltas and identity remain available for reversal without overwriting later changes.

These are required semantics, not automatic consequences of writing two arithmetic expressions. Execution protocols, failure recovery and deployment guarantees are developed in Part IV and Appendix D.

A scenario can combine quantum settlement with ordinary updates, such as recording the order receipt. Its completion rule must account for both. The next chapter examines the properties of delta-based execution.


---

<a id="section-06"></a>

# Chapter 6 — Superposition, Commutativity and Entanglement

S++ borrows three words from quantum physics as *architectural analogies*, not claims of physical quantum computation. They describe how uncertain observations, additive deltas and conserved relationships affect transaction execution.

## Superposition: The Observed Value Is Not Fixed by One Delta

A query sees 1,000 USD and a quantum service settles a debit of 100 USD. If an independent debit of 200 also settles, a later observation may show 700 USD rather than 900 USD. Confirmation establishes whether this service's delta settled; observation establishes the balance at a particular point. Neither result implies the other.

Thus “superposition” denotes uncertainty of the observed value relative to an earlier read and the service's own delta. It does not mean that settlement itself can remain ambiguous after a confirmed outcome.

## Commutativity: A Conditional Result Property

For fixed deltas `d1` and `d2` on the same property, arithmetic addition commutes:

```text
(x + d1) + d2 = (x + d2) + d1
```

If both changes are admitted and settle under equivalent constraints, their *joint final value* is order-independent. This does **not** prove that every proposed execution order is admissible. For example, with balance 100, lower bound 0 and deltas −150 and +80, a sequential debit-first plan fails at −50 while the combined net change yields 30. Per-command net-bound checks and atomic decision boundaries therefore matter; Chapter 20 specifies the applicable runtime semantics.

Commutativity also does not allow arbitrary reordering of reads, validations, ordinary saves or failure-sensitive business decisions. Appendix B sets out the required independence and conflict conditions.

## Entanglement: Conservation Couples Effects

A transfer's debit and credit are coupled by a conservation requirement:

```text
Δsource + Δdestination = 0
```

Both parts must share the settlement outcome. This is the borrowed meaning of “entanglement.” It is a business invariant, not a physical quantum state. In inventory reservation, available decreases while reserved increases by the same quantity of the same item; dollars and items are separate conserved dimensions.

## Combining Quantum Commands

Two fixed transfers from A, one of 100 to B and one of 200 to C, may be represented by aggregate deltas:

```text
A: −300, B: +100, C: +200
```

Aggregation can reduce requests and allow an executor to make a coordinated decision, provided identity, bounds, conservation, atomic groups and failure semantics are retained. A mathematical equality of final sums alone does not authorize merging transactions with different contracts or independently significant results. Appendix D develops the execution mechanisms.


---

<a id="section-07"></a>

# Chapter 7 — Queries, Calculations, Validations and Ordinary Updates

Non-quantum atomic services retrieve, derive, judge and persist business facts. Their separation prevents hidden side effects and makes a scenario's dependencies inspectable.

## Query: Confirm Existing Facts

A built-in query completes required participant facts through APP/PHY mappings. An absent participant is not the same as an unavailable source. Queries may overlap only when their inputs are ready and their in-memory completion ranges do not conflict; the scheduling rules appear in Part II and Appendix B.

## Calculation: Derive Prepared Results

A calculation uses facts already present and writes derived results, such as `quantity × agreedUnitPrice` or an order subtotal. It does not access repositories, perform validation, save facts or start a scenario. The explicit exception to the atomic no-call rule is calculation-to-calculation reuse.

Calculation call graphs must be acyclic, including indirect calls. Loops over lines are permitted, but an iterative formula must still have a termination rule. A scenario obtains missing facts and validates business preconditions before invoking calculations that require them.

## Validation: Control Execution

A validation judges eligibility or consistency without changing participant facts. A failed validation stops its enclosing execution scope: directly in a transaction block it causes rollback; inside a nested serial block it ends that block. `breakTransaction` explicitly rolls back from any depth. The caller's scenario structure therefore matters to the meaning of rejection.

Validations do not call other validations or scenarios. Calculations derive amounts; validations decide whether the prepared conditions permit continuation.

## Ordinary Update: Save Complete Facts

Ordinary updates are built-in; application authors do not supply their implementations. They persist descriptive properties or status using facts prepared by earlier queries, calculations and quantum results. They do not conceal additional business queries or calculations.

Within a transaction boundary, the generated plan places quantum transactions before ordinary saves. When further preparation is needed after settlement, a serial phase completes it before the relevant save. Independent, fully prepared saves can then run concurrently. This intra-transaction freedom must not be confused with conflict protection between separate requests updating the same record.

## Scenario: The Only General Composition Layer

Atomic services keep one responsibility; scenarios combine them and express dependencies, serial groups, transactional boundaries and completion. An order-payment scenario can query roles, validate terms, calculate the due amount, perform quantum settlement and then save the order and receipt. The ordinary save cannot start before its inputs exist.

These constraints let readers locate business decisions and side effects. Language-level forms are specified in Chapters 15–17; dependency analysis, concurrency and deployment are developed in Part II.


---

<a id="section-08"></a>

# Chapter 8 — Reusing Services and Scenarios Through Role Polymorphism

Role polymorphism allows different entities to participate in an existing business behavior through the same role contract. It reuses responsibilities *without treating different natural entity types as identical*.

## Substitution Through a Business Contract

An individual and a company can both play Buyer if they provide the required identity, facts and qualifications. A purchasing scenario then consumes Buyer, not a branch for each underlying entity type. Role bindings and query mappings supply the relevant data.

Substitution is valid only when the role's semantics are satisfied. Mapping a company name into a buyer-name field is not sufficient if credit terms, eligibility, address or ownership rules differ. The role contract, not mere structural resemblance, establishes compatibility.

## Reuse at Three Levels

- **Calculation:** `priceLine` multiplies an OrderLine's agreed unit price by quantity regardless of whether its Goods player is food or toys.
- **Validation:** a quantity or payment-eligibility check evaluates role facts, not the runtime class of the buyer.
- **Scenario:** quotation and purchasing organize existing role-based services and can accept new players without duplicating the workflow.

The reuse boundary is the business contract. A company using the same purchasing rules mainly needs a correct Buyer relationship and fact mapping. A company requiring approval limits, credit settlement or a different discount policy changes behavior, so the relevant roles, calculations, validations or scenario steps must change explicitly.

## What Polymorphism Does Not Guarantee

Role substitution does not automatically make two storage schemas, transaction protocols or deployment configurations equivalent. APP and PHY must still provide required facts and runtime guarantees. Nor does it eliminate domain-specific rules: adding a new kind of buyer is simpler when the contract remains stable, but a new purchasing policy is a real change in the model.

The principle is therefore precise: **entities may vary while services and scenarios remain reusable to the extent that their required role contracts and behavior stay unchanged.** Part II next examines how those fine-grained responsibilities can execute efficiently.


---

<a id="section-09"></a>

# Part II — Service Cooperation and Execution

Explain each wait in ordering before deciding which queries and calculations can overlap. These three chapters discuss cooperation, call costs and deployment boundaries. Formal proofs and performance derivations appear in Appendices B and C.


---

<a id="section-10"></a>

# Chapter 9 — Service Cooperation and Execution Order

Ordering requires buyer facts and goods prices before quotation. It does not require the buyer query to finish before the goods query starts. The execution order should follow the dependencies of the business, not the order in which its source happens to be written.

## Three Sources of Waiting

| Source | Example | Consequence |
|---|---|---|
| Business agreement | Verify returned goods before refunding | Preserve the policy |
| Data dependency | Calculate subtotal before a discount that uses it | Preserve the producer–consumer relationship |
| Code arrangement | Query buyer and goods successively despite independent inputs | Remove unnecessary waiting |

The first two impose genuine constraints. The third is an execution choice, provided the operations do not interfere.

## Dependencies and Join Points

A scenario can be understood as a dependency graph. Each operation consumes prepared inputs and produces facts, decisions or effects. An edge represents a required precedence, not necessarily a remote call.

```text
                  ┌─ Query buyer ─┐
Prepare inputs ───┤               ├─ Eligibility ─ Quote ─ Prepare inventory ─ Settle
                  └─ Query goods ─┘
```

At the join, both queries must have completed with usable results. An absent participant or technical failure prevents normal quotation. A parallel plan must also define what happens to outstanding branches and effects when execution fails.

Independence requires more than distinct service names. Queries fill in-memory facts and may conflict if they write the same property. Line calculations may run independently, but their subtotal must await the required results; concurrent writes to one accumulator require a safe reduction.

## Settlement and Shared Writes

Two requests each reading a wallet of 100 and attempting to debit 80 may prepare concurrently. With a zero lower bound and no other changes, at most one debit can settle. Scheduling alone cannot enforce that invariant. Likewise, debit and credit must share a settlement outcome.

Under the quantum-first plan in Chapter 7, independent ordinary saves may overlap once settlement results and all required facts are ready. Conflicting writes still require protection, and completion must honor the transaction boundary.

The method is to identify inputs and outputs, preserve business and data dependencies, check interference, and specify join and failure semantics. Appendix B develops the formal conditions and counterexamples.


---

<a id="section-11"></a>

# Chapter 10 — Parallel Execution and Service Call Costs

Fine-grained business services improve the precision of modeling, but treating each service as a remote endpoint can multiply communication, encoding, queueing and coordination costs. SPP separates the business decomposition from the execution plan so that independent waits can overlap and unnecessary calls can be avoided.

## Latency and the Critical Path

Suppose buyer and goods queries take 40 and 70 milliseconds respectively, followed by a 10-millisecond quotation. With independent queries and sufficient execution resources:

```text
Serial:     40 + 70 + 10 = 120 ms
Concurrent: max(40, 70) + 10 + overhead = 80 ms + overhead
```

These are illustrative durations, not benchmark results. The ideal saving is 40 milliseconds before scheduling and join overhead. The total work is not reduced merely by overlapping it.

More generally, for a dependency graph with operation durations tᵢ, serial execution takes their sum; the longest dependency path gives a lower bound on parallel completion time. Actual latency also depends on resource contention, communication and coordination. Parallel execution is beneficial only when the avoided waiting exceeds its added costs.

## Three Complementary Mechanisms

| Mechanism | Effect |
|---|---|
| Concurrent independent services | Overlap database or network waits |
| Merged quantum requests | Reduce repeated transport and protocol overhead while retaining settlement semantics |
| Local calculations and validations | Avoid remote calls for prepared-data rules |

Independent ordinary saves can also overlap after the quantum phase and required preparation. The dependencies and admission conditions of Chapters 6, 7 and 9 remain binding; neither merging nor concurrency permits arbitrary reordering.

## Performance Is Not Availability

Traditional microservices may justify separate deployment through isolation, independent scaling or ownership. However, more required remote dependencies can increase the opportunities for a scenario to fail. Overlapping calls reduces waiting, not the number of required successful dependencies.

A saturated database, limited connection pool or shared executor can eliminate parallel gains or increase tail latency. Evaluate equivalent business rules and commit guarantees using response-time distributions, throughput and resource consumption. Appendix C develops the performance models and experimental conditions. Chapter 11 addresses the deployment choices that determine these costs.


---

<a id="section-12"></a>

# Chapter 11 — Minimum Service Granularity and Deployment Principles

The minimum business service is a modeling boundary, not a process boundary. SPP defines that minimum before choosing where services execute.

## Minimum Business Granularity

| Service | Minimum responsibility |
|---|---|
| Quantum | A conserved change between a pair of quantum properties |
| Query, calculation, validation, ordinary update | A defined operation on a role |

A debit alone is not a complete quantum transfer; its counterpart is indispensable (Chapter 5). A role operation, such as querying Buyer or calculating an OrderLine amount, may use only some properties. A field accessor, multiplication or comparison is an expression inside that operation, not a smaller independent business service.

Calculation reuse and scenarios compose these units. Merging quantum requests does not change their underlying minimum responsibilities.

## Role Granularity Does Not Determine Data Volume

A role query need not retrieve every property in its role-playing chain. Property usage in scenarios, calculations and validations can be collected at compilation to identify required facts. Quotation may need membership tier, eligibility may need status, and delivery may need address; unused customer data need not be loaded.

Request-level caches can avoid repeated reads within a scenario, and shared caches can reuse sufficiently stable facts across requests. APP/PHY mappings and freshness policies determine when such reuse is valid. Cached observations do not replace authoritative money or inventory settlement.

On-demand loading reduces data per read; caching reduces the number of reads. Neither requires splitting roles into property-level services. Appendix C13 and Part V develop these optimizations.

## Deployment Granularity Is an Independent Choice

A process can host many independently defined services. Calculations and validations over prepared facts generally suit local execution. Queries may execute locally or remotely according to fact ownership, and independent queries can overlap. Quantum requests may be combined when their contracts permit it; independent ordinary saves follow the required settlement and preparation phases.

Separate deployment can be justified by scaling, resource isolation or team ownership. Co-location reduces communication and may simplify coordination without changing the logical service responsibilities.

## Deployment Must Honor Transaction Boundaries

Petstore's develop environment hosts four domains in one process using LOCAL; testing separates customer, product and shop applications. The business model remains the same, but execution costs and commit capabilities differ.

Co-located services sharing a suitable transactional resource can coordinate quantum and ordinary changes in a local transaction. Separate resources or processes require supported coordination or explicitly modeled phased settlement and recovery. Co-location alone does not guarantee atomicity, and distribution alone does not provide a joint commit protocol.

Model at the defined minimum; deploy according to dependencies, capacity, communication cost and transaction guarantees. Fine-grained business expression need not entail fine-grained remote deployment.


---

<a id="section-13"></a>

# Part III — Expressing Roles and Services in S++

SPP, APP and PHY separate business from technology and logic from physical implementation, clarifying the work of requirements specialists, technical developers, operators and AI. We then express the model in source. Goods, carts and funding examples introduce role playing, atomic services and scenarios as checkable declarations.


---

<a id="section-14"></a>

# Chapter 12 — Responsibilities of SPP, APP and PHY

S++ separates business from technology, and technical logic from physical implementation. SPP defines the business; APP declares the technical contracts needed to execute it; PHY supplies environment-specific resources.

## Business and Technical Responsibilities

SPP defines participants, roles, contracts, calculations, validations, scenarios and required transaction boundaries. A membership discount belongs in SPP; SQL, transport and external-system integration do not. Requirements specialists familiar with the language can express compilable business models, while technical developers connect their roles and contracts to actual systems.

APP organizes repository mappings, bindings, interfaces, duplicate protection, numbering, logical resources and environment deployment. PHY selects databases, protocols, numeric representations, endpoints and runtime resources. Developers implement or adapt capabilities; operators configure them. A new protocol or representation may first require an adapter before PHY can select it.

A repository where-term in APP may compare a column with a named `const` of the column's type, in place of a parameter field. This fixes part of the selection in the declaration, for example `repository rows where (groupCode == HOME and sequence >= FIRST) homeFrom;` with `const String HOME = "H";` and `const int FIRST = 2;` in the SPP source. The constant may be a string, a number or a boolean; it is not combined with `in`, and there is no inline literal.

## How Three Layers Complete Payment

|Layer|Content|Primary Responsibility|
|---|---|---|
|SPP|Buyer, merchant, agreement, qualifications, amount and transaction boundary|Business developers or requirements specialists familiar with the language|
|APP|Storage mappings, bindings, interfaces and technical contracts|Technical developers and integrators|
|PHY|Databases, endpoints, resources and physical representations|Operators, with adapters supplied by technical developers|

SPP expresses buyer −100 and merchant +100 and the order-receipt result. APP organizes storage and integration, selecting execution that honors the boundary. PHY supplies actual resources.

Order numbers with direct business use can belong to SPP. Internal storage keys are supplied by compiler and system, without an extra business ID. Rounding is business; machine representation and storage capacity are physical. These distinctions preserve meaning while separating maintenance.

## Deterministic Generation and Review

Compilers, generators and runtimes derive repeated model, mapping, query/save integration, interface and storage code from declarations. Given the same source, configuration and tool version, deterministic transformations reduce the amount of implementation code that humans or AI must independently maintain.

Business specialists can review the roles, formulas, conditions and settlement results against requirements. Technical developers review mappings and adapter guarantees; operators review resources and configuration. AI can focus changes on the relevant layer rather than regenerate mixed business and infrastructure logic.

Generation does not prove business correctness or adapter guarantees. Requirements, exceptions, expected results and actual execution still require validation; toolchain changes need their own targeted review.

## Locate a Change in Its Layer

Membership discounts change SPP calculations; new customer systems change APP adaptation; production endpoints and connections change PHY.

The following chapters introduce source expressions. Part V, Chapters 23–27, extends the benefits and technical services for performance, security, reliability and governance.


---

<a id="section-15"></a>

# Chapter 13 — Entity, Reference, Role and Contract

Types answer different questions. Entity is a natural entity owned by the current domain; Reference points to an external-domain concept; Role is participating identity; Contract records an agreement formed by a scenario. Together they explain meaning and lifecycle ownership.

## Natural Entities and External References

The customer domain owns Person and the product domain Product. The shop uses their facts, but the original domains own their lifecycles. Reference makes origin explicit; APP and PHY determine integration.

References can target provider entities, roles or contracts. They identify fact sources without taking lifecycle maintenance away from providers.

## Roles and Scenario Contracts

Buyer expresses shopping identity and Goods sales identity. ShopOrder records ordering terms; PaymentAgreement payment terms. Later payment, shipping and return scenarios can reference an order without repeating ordering.

A short Petstore contract is:

```spp
Contract WalletFundingAgreement {
    Buyer buyer;
    SettlementAccount source;
    decimal(19, 2) amount;
}
```

Participants and amount describe one funding activity. The contract records terms; services implement changes.

## Constituent Facts and Independent Participants

Order lines retain goods, quantity and agreed unit price. Total is a constituent fact of the agreement, not necessarily a separate amount role. Independent roles require real participation and lifecycle meaning.

Aggregating lines in a contract does not mean the contract plays each line. Composition and role playing are separate relationships.

## Internal Keys and Business IDs

S++ provides a business-invisible internal entity key for technical identity. Database uniqueness alone does not justify declaring a business `id`.

Habitual fields such as `id` or `customerId` can imply nonexistent business credentials. The compiler checks suspicious habitual IDs (`id`, `version`, `rowKey`, `rowId`, `requestId`, `recordId` and any name ending in `Id`) and warns with `SPP_TECHNICAL_FIELD_NAME`. It is a warning, not an error: the build continues, and a blank `business("")` is still an error.

Where an ID truly serves business, `business` explains its purpose and removes the warning. A receipt identifier used by customers to query results is one example:

```spp
Entity Receipt {
    business("Business receipt number used by customers to look up and verify the outcome") String receiptId;
}
```

Review asks who uses the number, in which activity and how it supports processing or verification. The `business` annotation explains that purpose rather than merely asserting uniqueness.

## Names and Keywords

Keywords are contextual. A word that starts a declaration or a statement (`transaction`, `check`, `query`, `update`, `default`, `domain`, `quantum`, `other` and the type names) is also a legal name for a field, a local variable, a member (`order.update`), an enum value or an argument, so a business term never has to be bent to avoid the language:

```spp
Contract Ticket { String check; String default; Mode mode; }
Enum Mode { transaction, update, other }
atomic calculate relabel(Ticket) { String delete = ticket.check; ticket.default = delete; }
```

Only the literals `null`, `true` and `false` stay reserved, plus a field named `class` (its Java accessor would override `getClass()`). A type, entity or service still cannot be named after a keyword. Generated code escapes the name for the target language and quotes it for SQL, so a column called `limit`, `order`, `group` or `user` is created and queried as a quoted identifier on H2 and PostgreSQL.

Models are organized by membership, goods, cart, orders and other functions. See the [Petstore source guide](../../demos/petstore/docs/language-tour.md).


---

<a id="section-16"></a>

# Chapter 14 — Role Composition and take Relationships

A role is both a business identity and the structure consumed by services. It does not depend on a particular player, but its members must be explicit. Participant members declare intrinsic composition; ordinary properties describe facts belonging to that composition.

## Intrinsic composition needs no repeated take

```spp
Role CartLine {
    Buyer;
    Goods;
    int quantity;
}
```

Buyer and Goods are already intrinsic participants. Repeating `take Buyer, Goods as CartLine` and assigning the same players to the same members adds no information. Services read `cartLine.buyer`, `cartLine.goods` and `cartLine.quantity`. Generated Java/JSON keeps ordinary bean property names.

Declaring only quantity and silently adding members through an empty take would leave the service contract incomplete. Explicit member names remain valid. Two Buyer members must be distinguished by name; a type alone cannot select between them.

## take adds players rather than replacing intrinsic roles

```spp
take ReservationSource as CartLine;
```

Assuming ReservationSource is declared, this branch jointly combines Buyer, Goods and ReservationSource. Quantity remains a role fact. Commas within one take mean joint participation; separate take clauses are alternatives. Intrinsic participants join every alternative.

```spp
Role R;
take A as R;
take B as R;
take C, D as R;
```

With A, B, C and D declared, the valid combinations are `{A}`, `{B}` or `{C, D}`. Each R row selects one complete combination. Separate A and B clauses do not make them joint; C and D must both be present.

```spp
Role R { R1; R2; }
take A as R;
take B as R;
take A, B as R;
```

With the referenced types declared, the valid combinations are `{R1, R2, A}`, `{R1, R2, B}` or `{R1, R2, A, B}`. R1 and R2 are mandatory. Intrinsic composition alone is the default only when no explicit take exists. Persistence requires one complete declared combination.

At run time, takes whose participants a request supplies together are joint; supplying only one take's participants selects that take. A role never found or filled remains blank and unidentified: shared performers do not materialize it, and a sibling lookup retains its own key. Inactive player identities are null in inline storage or absent in separate association storage.

If Person plays Buyer and Product plays Goods, the composition can be traced to those sources. Buyer and Goods remain distinct intermediate business identities.

An identity-only role is also valid:

```spp
Role Goods;
take Product, Package as Goods;
```

The players are explicitly composed, but their entire property sets are not automatically flattened into Goods. Declare the facts needed by services and map their sources. A role with no properties can still express an identity.

## Participant binding and scalar mapping

A unique match between an existing member and its player produces an automatic whole-participant mapping. Explicit mappings remain available, but must target declared members and must not silently add fields.

```spp
Role OrderLine {
    Goods;
    String name;
    decimal(19, 2) unitPrice;
    int quantity;
}

take Goods as OrderLine {
    String name = name;
    decimal unitPrice = price;
}
```

The Goods relationship is intrinsic. The scalar mappings select goods name and price as the sources of order-line facts. Explicitly resolve competing sources.

`mapsame;` enables compatible same-name mappings; it is not implied by an empty take block. Retrieving Product.name does not by itself select it as Goods.name. The existing `takeall;` keyword is a compatible explicit property-import form; new models should prefer complete Role declarations so service dependencies remain visible.

Participant collections retain their element identities. They are not converted into one scalar player. Explicit member names remain necessary when several members share a type.

## Binding a player in APP

An SPP `take` joins roles in the business model. APP can also bind a role to a player from another domain with `play`. The Petstore application binds its buyer to the customer domain's person:

```app
play Buyer by customer.Person {
    customerNumber = customerNumber;
    name = name;
    email = email;
    address = address;
}
```

The mapping lists the role facts that the player supplies. A role carries all facts of its player: the APP `play` when there is one, otherwise the first `take` in declaration order. Further takes of the same role only map their own sources onto those facts and add none. Two roles played by one entity, such as a giving and a receiving position, therefore address the same stored facts under different business names. A role passed where its player is expected books the player's quantum position, so a transfer between two roles of one player moves one conserved attribute between two positions.

## Stable independent identity and APP storage

Extending composition must not change an existing role identity. A role table without an explicit key receives an APP-only String roleId. A named independent key can be declared as follows:

```app
tables roles {
    table SHOP_CART_LINES(CartLine) {
        primarykey notnull String cartLineId;
        identity independent;
        performers in SHOP_CART_LINE_PLAYERS;
    }
}
```

Insertion generates the technical identity; later CRUD uses it. SPP neither declares nor modifies cartLineId. Player keys are relationship facts, not the default role primary key. Explicit historical business/composite keys remain supported. Business uniqueness and physical identity are separate concerns.

`performers inline;` stores player identity records in the role table. `performers in TABLE;` uses a separate association table joined through the stable role identity. The current JDBC realization uses technical per-player identity columns for the inline layout, and role_type, role_id, performer_type and performer_key for the separate layout. These contain identities, not copies of all source-domain facts.

Role and association writes use the same local transaction resource and roll back together. Nested participants carry technical identity through private persistence metadata rather than business properties. The current/snapshot policy for ordinary facts is independent of this layout; agreed order prices still belong to the role's snapshot storage.

New relationships do not backfill historical business facts. Business rules determine whether they are required. Adding inline columns requires a schema migration; separate tables can receive new association rows, but cannot invent real relationships. APP selects layout; PHY selects the database and deployment. Neither changes business cardinality or obligations.

See the [composition and storage specification](../references/role-composition-and-storage.md).


---

<a id="section-17"></a>

# Chapter 15 — Four Categories of Atomic Service

Ordinary business atomic services are query, check, calculate and update. They retrieve facts, judge conditions, form candidate results and apply changes. Scenarios combine them into complete activities.

## Queries Complete Facts

Ordinary query is built-in. Scenarios call `findBuyer` and similar services directly; APP/PHY retrieve facts and complete input participants without redeclaring standard queries. There is no business return value such as `buyer = findBuyer()`. Identity confirmation is execution state, not inferred from nonempty fields. Completion need not load the whole role chain; property analysis and caching can optimize it as described in Part II, Chapter 11.

A service signature lists participant types only, as in `(Buyer, Goods, StockLine[])`. Its body refers to each participant by a short name: the type name in lower camel case, so `buyer`, `goods` and, for an array, `stockLines`. A type can declare its own, for example `Entity ExternalLoss short loss, losses`; the second name is the array form. Writing an explicit parameter name is a compile error, as is a short name used twice in one signature. A type appears once per shape, so a selector and its result collection can share a type, but two scalar records of one entity need two roles. Omitted call arguments still require unique matching by complete type and collection dimension; ambiguity requires explicit selection.

When other participants supply the lookup values, the read lists them with `by`. The target's key fields are taken from the listed participants through their take mappings, or from a field set to a constant:

```spp
Role Book { String code; int edition; }
Role Selection { String requestedCode; }
take Selection as Book { String code = requestedCode; }

readonly Scenario readSelectedBook(Book, Selection) {
    findBook by selection, book.edition = 3;
}
```

With APP declaring `Book.code` and `Book.edition` as the primary key, the code comes from `selection.requestedCode` and the edition from the constant. Each key field needs exactly one source, and the compiler checks the take relation and the field types.

## Validation Checks Eligibility

check reads facts and uses require for requirements without changing participants. A failing check ends its enclosing bare block, at any depth of `if`/`else` nesting. A bare block is an explicit `serial { }` or `parallel { }`, a `transaction { }` or a failure handler; the bodies of `if`/`else` and of a guarded check are transparent. When that block is the transaction itself, the failure rolls the whole transaction back. To leave only part of the logic, wrap it in an extra `serial { }`: a failing check there exits only that block and the transaction continues. Outside a transaction a failing check only ends its block. `checkXXX,breakTransaction` rolls back the whole transaction from any depth.

Visible checks clarify admission. Actual quantum bounds must be enforced at settlement, not substituted by earlier balance reads.

## Calculations Prepare Results

calculate changes candidate facts through formulas. It may call pure calculations, not query, check, update or scenarios to hide side effects.

```spp
atomic calculate priceLine(OrderLine) {
    orderLine.amount = (orderLine.unitPrice * orderLine.quantity).roundHalfUp(2);
}
```

This definition is from [pricing source](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp), with line wrapping for presentation.

## Updates Apply Changes

Ordinary update is also built-in. After preparing complete facts, scenarios call standard insert, update or delete services suffixed by participant type. Current participants are passed; the framework retains technical baselines without a business before snapshot. Business calculations and checks stay outside the built-in update. Quantum updates describe special-property deltas and settlement requirements.

Preparation and checks may precede settlement where dependencies permit; earlier checks do not replace protected execution.


---

<a id="section-18"></a>

# Chapter 16 — Calculation Rules and Collection Participants

Calculations derive candidate facts using formulas, conditions and loops. SPP expresses business arithmetic; PHY supplies physical representation.

## Make Rounding a Business Rule

Line amount uses unit price times quantity, rounded to two decimals as agreed. `roundHalfUp` states the rule. Without a business rounding requirement, storage capacity or default precision must not silently change values.

BigDecimal is one physical option. Some operations still require explicit rounding or another representation; exact decimal does not finitely represent all mathematical results.

A result can also declare its precision, scale and rounding mode, such as `decimal(15,0,DOWN) qualifiedUnits;`, and the calculation then uses ordinary division: the repeating quotient of 0.29 by 0.03 is computed at high precision and the assignment rounds it toward zero to 9. A calculation local can declare the mode the same way, for example `decimal(18,6,HALF_UP) rate`. If a calculation may lose fractional digits at a target that has a scale but no rounding mode, the compiler warns and uses `DOWN`. Choosing the mode in SPP keeps the business rule the same across PHY representations.

## Rules Execute in Defined Order

Petstore calculates lines and subtotal, then membership discount, shipping and total. These depend on facts at the current execution point.

if, switch, while and for provide deterministic flow, not a repeatedly firing rule agenda or arbitrary Java calls. Formulas remain within supported expressions and call contracts.

## Collections and Internal Lines

Participants can be one-dimensional collections such as Goods[]. Queries complete them, calculations traverse goods and cart lines and form new internal order lines. Scalar input instances cannot be replaced; collection inputs retain their container while contents change.

Syntax accepts `Goods[][]`, but current query, update and calculation implementations do not support multidimensional participant collections. Examples use one dimension; implementation will expand if practical demand emerges.

A schematic subtotal service, omitting domain and other definitions:

```spp
atomic calculate sumOrderLines(ShopOrder) {
    shopOrder.subtotal = 0;
    for (OrderLine line : shopOrder.lines) {
        shopOrder.subtotal += line.amount;
    }
}
```

The loop is sequential. Parallel line processing requires explicit branch results, aggregation and execution support.

## Arrays as Built-in Collections

A participant field can itself be an array with declared order and identity, so structures such as an order book need no hidden containers. From the S++ Exchange (rebuilt from the open-source OPEX exchange) case (Chapter 38):

```spp
Entity MarketAccount short market {
    String(16) symbol;
    quantum decimal(32,14) cash;
    BookQueue[] bids ordered by price unique;
    BookQueue[] asks ordered by price unique;
    QueueItem[] fresh;
}

Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
    retire when items.length == 0;
}
```

|Form|Meaning|
|---|---|
|`xs += x`, `xs -= x`|Append (an ordered array inserts by key; `unique` rejects a duplicate key); remove by element identity|
|`xs += {amount: fee}`|Append a new element with the listed fields set; unlisted fields keep their defaults and quantum fields start at zero; field names and types are checked at compile time|
|`xs.first`, `xs.last`, `xs.length`|End elements (null when empty) and length|
|`xs[price <= limit]`|Filtered sub-array in the original order; elements are references (see "Set Membership, Filters and Aggregates" below)|
|`for (X x : xs)`, `for (X x : -xs)`|Forward and reverse traversal|
|`retire when ...`|Elements that satisfy the condition at the end of the service are removed; their quantum fields must be zero|

Sums, minima and maxima are operators on a filtered projection (next section); other aggregation is an explicit loop. A new element's quantum fields start at zero and change only through transfers in the same service, and an array being traversed cannot be appended to or removed from. Iteration order is deterministic, so replicas that execute the same command reach the same result. APP may bind an array to a physical structure (Chapter 24) without changing these semantics.

## Set Membership, Filters and Aggregates

`x in {A, B, C}` and `x not in {A, B, C}` test a scalar against constants. The elements are enum values, literals or named constants of the type of `x`; a mixed set or a non-constant element is a compile error. The compiler emits the equality chain a person would write by hand, on every target, so there is no run-time set object:

```spp
if (order.phase in {Phase.SAVED, Phase.DELETED}) { reset; }
order.known = order.kind not in {"retail", "wholesale"};
```

`a[cond]` filters an array of participants. Inside the brackets a bare name is a field of the element, `==` is the only equality, and the condition must be boolean (`a[i]` positional access is not supported). A local variable that has the same name as an element field is a compile error; rename the local. A chain of `a[cond]` and the members below compiles to one loop with no intermediate array:

|Form|Result|
|---|---|
|`lines[status == OPEN]`|The matching elements, in order|
|`lines[status == OPEN].first`, `.last`|One element, or no value (null) when nothing matches|
|`lines[status == OPEN].first.code`|The field of the first match, or no value|
|`lines[status == OPEN].exists`, `.empty`|Boolean|
|`lines[status == OPEN].length`|The number of matches|
|`lines.amount`, `lines[status == OPEN].amount`|Projection: the field values as an array|
|`lines[status == OPEN].amount.sum`|Exact decimal sum; 0 when nothing matches; a null field counts as 0|
|`.min`, `.max` on a numeric projection|Smallest or largest value; no value when nothing matches|

An array member (`length`, `first`, `last`, `exists`, `empty`, `sum`, `min`, `max`) wins over an element field of the same name. Assigning no value to a number is a business rejection, so guard `.min`, `.max` and `.first.field` with `.exists`:

```spp
if (lines[status == Status.OPEN].exists) { order.biggest = lines[status == Status.OPEN].amount.max; }
order.openTotal = lines[status == Status.OPEN].amount.sum;
```

These replace the `||` chains and search loops that a membership test or a total used to need.

## Absent Values and Nested Lists

A bare name inside a filter may be compared with `null`, so a filter can ask which elements have no text, no date or no enum value. A numeric field is never null (an unset number reads `0`), so `xs[amount != null]` is always true.

```spp
atomic calculate markGaps(Cart) {
    cart.unnoted = cart.items[note == null].length;
    cart.hasGap = cart.items[due == null].exists;
}
```

A list that a request leaves out is an empty list, not null, and so is a list inside a list element. `for`, filters, `.length` and `.sum` simply see no elements.

A calculate called from a loop takes the loop element as an explicit argument. A call without an argument list binds only the caller's own parameters, by type, and a loop variable is not a parameter:

```spp
atomic calculate priceItem(Item) { item.amount = item.qty * 2.00; }
atomic calculate priceAll(Cart) {
    for (Item i : cart.items) { priceItem(i); }
}
```

A total over two list levels is a loop over the outer list with a filter over the inner one. A chain does not run through an array-valued field (`cart.items.details[...]` is not supported), because a projection reads a scalar field of a one-level array:

```spp
atomic calculate feesByLoop(Cart) {
    for (Item i : cart.items) {
        cart.fees += i.details[kind == Kind.FEE].total.sum;
    }
}
```

## Appending an Object Literal

An element can be built where it is appended, listing only the facts that matter:

```spp
atomic calculate addFee(Statement) {
    statement.lines += {amount: statement.fee, code: "FEE"};
}
```

The fields not listed keep their defaults, and quantum fields of the new element start at zero; they move only through `a -> b : x`. The compiler checks every listed field name and type against the element type of the collection, rejects a field listed twice, and rejects a quantum field in the literal. The literal works on collections of participants; for numbers and strings write `xs += value`.

## Negative Numbers

A constant or an expression can be negative: `const int NOT_FOUND = -1;`, `x = -amount;`, `balance > -100`. The unary minus applies to any number, including a constant, a field or a parenthesised expression. A sign before a text or boolean is a compile error. A constant takes one optional sign followed by a numeric literal.

## Numeric Operators and Properties

Powers, roots and logarithms are operators, not library calls:

```spp
atomic calculate monthlyRate(Offer) {
    offer.monthly = (1 + offer.annual) ^ (1 / 12) - 1;
    offer.spread = (offer.bid - offer.ask).abs;
    offer.growth = (1 + offer.monthly).ln * offer.months;
    offer.shown = offer.growth.roundHalfEven(2).clamp(0, 100);
}
```

|Form|Meaning|
|---|---|
|`x ^ n`|Power. It binds tighter than `*`, `/`, `%` and unary minus and associates to the right: `2 ^ 3 ^ 2` is 512 and `-2 ^ 2` is -4. A literal fraction such as `x ^ (1/12)` is a direct twelfth root; `x ^ 0.5` is a square root|
|`e`, `x.ln`|Euler's number and the natural logarithm of a positive number|
|`x.abs`, `x.sign`|Absolute value (`(a - b).abs` for a difference), and -1, 0 or 1|
|`x.roundDown(n)`, `x.roundUp(n)`, `x.roundHalfUp(n)`, `x.roundHalfEven(n)`|Rounding at a decimal scale of `n` places; `x.floor` and `x.ceil` give whole numbers|
|`x.clamp(lo, hi)`|Bounding to an inclusive interval with `lo <= hi`|

The properties also apply to literals and parenthesised expressions (`3.ln`, `(1 + r).ln * n`). A single `|` is not available in business expressions; `||` is logical OR. Arithmetic uses a decimal context of 34 significant digits with half-even rounding, so results do not depend on the platform. A zero to a negative power, a negative base with a fractional exponent and the logarithm of a non-positive number are business rejections.

## Dates by Operators

`Date` is a calendar day without a time zone. It maps to `java.time.LocalDate` and to a DATE column. Dates are handled with operators, not functions:

```spp
atomic calculate schedule(Loan) {
    loan.dueDate = loan.startDate + 30 days;
    loan.reviewDate = loan.startDate + 2 months;
    loan.maturity = loan.startDate + 1 year;
    loan.elapsedDays = (loan.asOfDate - loan.startDate) / 1 day;
    loan.overdue = loan.dueDate < loan.asOfDate;
    loan.inGrace = loan.asOfDate in [loan.dueDate, loan.dueDate + 5 days];
    loan.lastDayOfMonth = loan.dueDate.monthEnd;
}
```

|Form|Meaning|
|---|---|
|`d + n days`, `d - n months`, `d + n years`|A date moved by a whole number of calendar units; the unit may be singular or plural (`1 day`, `2 days`)|
|`b - a`|The distance between two dates; it is only meaningful divided by a quantity|
|`(b - a) / 1 day`|The whole number of units between the dates, divided by the number and truncated toward zero; days, months and years are accepted|
|`a == b`, `a != b`, `a < b`, `a <= b`, `a > b`, `a >= b`|Comparison; only `==` and `!=` accept null|
|`d in [a, b]`|True when `a <= d <= b`; both ends are inclusive and an empty range holds no date|
|`d.year`, `d.month`, `d.day`|The parts of the date as numbers|
|`d.dayOfWeek`, `d.dayOfYear`|ISO day of week (Monday is 1, Sunday is 7) and the day number within the year|
|`d.isLeapYear`, `d.daysInMonth`|Calendar facts about the date|
|`d.monthStart`, `d.monthEnd`, `d.yearStart`, `d.yearEnd`|The first and last day of the month and of the year, as dates|

Adding months or years keeps the day number when the target month has it and otherwise clamps to the last day of the month: January 31 plus 1 month is February 28, or February 29 in a leap year. Properties are read-only. A quantity is a whole number (`1.5 days` is a compile error); an expression that is not a whole number at run time, a null date in an operator other than `==` and `!=`, and a result outside the supported calendar reject the scenario with `SPP_DATE_AMOUNT`, `SPP_DATE_NULL` and `SPP_DATE_RANGE`. Date operators are compile errors in quantum transfer amounts, quantum services and APP expressions.

## Date Literals, Enum Values and Blank Text

A date constant is written `Date("2026-12-10")` or `Date(2026, 12, 10)`. A constant that is not a calendar day is a compile error, a computed one rejects with `SPP_DATE_INVALID`, and `isDate(y, m, d)` tests the parts without rejecting. A date is never an eight-digit integer: keep the field a `Date` and use `d.year`, `d.month`, `d.day` and `d + n months`. The old integer helpers (`isGregorianDate`, `dateYear`, `dateMonth`, `dateDay`, `dateEpochDay`, `addUtcMonths`) and the text helpers `isAsciiDigits` and `parseUnsignedInteger` are reported as `SPP_LEGACY_SYNTAX`; write `s.isDigital` and `#s` for the text ones.

```spp
atomic calculate open(Clock) {
    clock.day = Date("2026-12-10");
    clock.end = Date(2026, 12, 31);
    clock.valid = isDate(clock.y, clock.m, clock.d);
}
```

An enum can carry values. They are declared once on the enum, every member gives every value as a literal, and reading one compiles to a table lookup with no runtime object. `BLANK` is the abstract empty text: `s.isBlank` means `s == BLANK`, and the application's read settings decide what BLANK matches (empty, spaces or NUL).

```spp
Enum Period(int months, int days) { MONTHLY(1, 0), WEEKLY(0, 7) }
Role Plan { Period period; int months; String note; boolean blank; }
atomic calculate c(Plan) {
    plan.months = plan.period.months;
    plan.blank = plan.note.isBlank;
}
```

## Collection Bounds per Member

A call on a collection participant states one interval for every member. The endpoints may read a field of the member being checked, so each member uses its own value:

```spp
transfer(source, accounts) bounds { accounts.balance: [accounts.floor, null]; };
```

The compiler checks that the field exists in the element type and is numeric. At run time each account is held to its own floor, and a single member outside its interval rejects the whole transfer, with nothing booked for any member.

## Reading a Number Before It Is Assigned

A numeric local that is declared without a value, or a numeric field of an object just made with `new T()`, holds its default until it is assigned. Reading it first usually means a statement is missing. The compiler warns `SPP_NUMERIC_UNASSIGNED` and changes nothing else; any earlier assignment, even inside a branch, silences it.

## Candidate and Settled Facts

A calculation may mark an in-memory candidate paid, but only protected updates make it an actual result. Technical failure cannot publish a candidate as settled.

Separation allows independent formula verification and shorter transactions. Version or settlement guarantees must still prevent competition after preparation from causing stale overwrite.


---

<a id="section-19"></a>

# Chapter 17 — Serial and Parallel Scenarios and Contract Formation

A Scenario expresses one defined business activity through explicit participants, qualifications, dependencies and commit boundaries.

## Reading a Funding Scenario

From [wallet funding source](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-fundShopWallet.spp):

```spp
Scenario fundShopWallet(
    Buyer, SettlementAccount, WalletFundingAgreement) {
    checkBuyerCredential; checkFundingAmount; prepareWalletFunding;
    parallel { findBuyer; findSettlementAccount; }
    identify(buyer); identify(settlementAccount);
    transaction {
        transferWalletFunds bounds {
            settlementAccount.balance: [null, null];
            buyer.wallet: [0, null];
        };
    }
}
```

Inputs identify buyer, source account and agreement; the body names them `buyer`, `settlementAccount` and `walletFundingAgreement`. Credentials and amount are checked, relationships prepared, then both sides queried concurrently. After identity confirmation, the explicit transaction executes fund transfer with the bounds declared at the call: the wallet's lower bound, and an explicit `[null, null]` for the settlement account, because every position a call can debit needs a bound and an unlimited one says so. A scenario that only reads is declared `readonly Scenario`, and the compiler rejects any update in it.

## Contracts in Scenarios

WalletFundingAgreement expresses parties and amount; ShopOrder ordering; ReturnRequestAgreement a return request. A contract corresponds to a defined activity, not an arbitrary wrapper for a list or return object.

Later activities reference existing contracts. Payment uses an order; returns use the original order and reason. This preserves relationships without invoking the original scenario again.

## Explicit Orchestration and Automatic Binding

Argument-free calls reduce repeated names without removing participants. The compiler finds unique type bindings; multiple instances need explicit arguments. Readability cannot depend on guessing ambiguity.

Serial groups express order and parallel groups overlap execution. Inputs and effects must be established first; plans also check deployment support and recovery capabilities.

## Naming an Entry: the Scenario Alias

A calculation, check or query that already states a whole business activity does not need a scenario written around it. One line gives it an entry name:

```spp
readonly Scenario summary = summarize;
Scenario sortOut = classify;
```

`summarize` and `classify` are atomic calculations. The alias exposes each as a front-end entry with its own name; `readonly` keeps its meaning, so the compiler still rejects any update behind it. An alias targets an atomic service (a check works as well); it cannot target another scenario, because scenarios are only called from the front end (`Scenario again cannot call Scenario summary; compose shared atomic services instead`). An alias adds no body, so there is nothing to review twice. Add a scenario body only when the entry orchestrates more than one service.

## A Reviewable Business Entry

A scenario should correspond to a named activity. Packing many actions into a generic command string hides eligibility and participant scope inside branches. Separate payment, shipping and return entries state their facts more clearly.

Scenarios turn combinations into readable business narratives. The next part explains identity, storage, transactions and resources that honor them.


---

<a id="section-20"></a>

# Part IV — Consistency and Execution Guarantees

Correct payment formulas are insufficient: participants must be located correctly, competing updates protected, and failures explained. Fact ownership, transactions, quantum settlement, recovery and generation show how those requirements receive real guarantees.


---

<a id="section-21"></a>

# Chapter 18 — Business Facts, Participant Identity and Storage Ownership

Participant identity, fact ownership and storage location are distinct. A Buyer can contain facts maintained by several owners.

## Borrowed and Owned Facts

Customer name is borrowed through role playing and maintained by the customer domain. Tier belongs to Buyer; wallet settlement belongs to quantum storage. Ordinary role insert, update and delete write only their own table, without cascading to players.

This prevents goods updates altering products and cart saves implicitly modifying buyers. Entity maintenance is explicit through the original domain's services.

## Contracts Retain Settlement Facts

An order for “Kitten Food 1kg” must retain that name after the merchant renames it “Kitten Formula Food 1kg.” Current product pages show the new name; the old order describes what was purchased.

Current names and agreed contract names have different duties. Order queries must not overwrite historical names from today's products. APP storage and mapping configuration implements this requirement; ordinary role relationships alone do not imply it.

For example, a bank's failure-disposition record must preserve the deposit or reversal contract at the time of failure, including the system-provided cause, service, phase and recovery status. Saving only an association and later querying current facts can change the record's meaning as balances or contracts change.

APP `snapshot` now preserves explicitly declared associated participants and collections as historical snapshots. Queries do not continue filling those snapshot subtrees through role or association chains, and current quantum balances do not overwrite historical balances inside them. Ordinary live associations still follow their normal completion rules. APP configuration distinguishes these uses; see the [bank snapshot verification](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md).

## Identity and Query Baselines

APP locates participants through keys, business credentials or combinations. The compiler supplies business-invisible entity keys; actual order and membership numbers remain business facts (Chapter 13).

Built-in queries retain internal baselines for subsequent saves. Version comparison uses the originally queried revision, not a fresh revision read just before writing. A missing baseline, changed identity or competing modification requires explicit conflict handling. Chapter 19 describes the execution policy.

## Master-Detail

An order is Master; each line is Detail, recording quantity and agreed unit price. Cart and cart lines use the same structure.

The example preserves detail identities and completes members and related participants via query metadata. Saving Master does not replace explicit insertion, modification or deletion of Details.

Ordering explicitly deletes old cart lines, inserts agreed order lines and saves order and cart. Visible operations identify ownership rather than treating the whole aggregate snapshot as freely overwritable.

## The Lifecycle of Zero Facts

Establishing zero quantum facts differs from crediting nonzero funds. Account opening prepares storage for future transfers; funding requires conserved quantum settlement.

With role and quantum facts in one database, a common local transaction establishes them. With split storage, the built-in runtime commits role records and a durable technical recovery task locally, then creates remote zero records after confirmation. Local rollback removes both. Remote unavailability or lost responses retain the task for retry. Retry creates only missing zero records, never overwrites settled values, and produces no quantum transaction journal entry.

Scenarios still call role insertion without manually splitting opening or writing business compensation. Opening is not fully successful before remote zero records exist. The current mechanism covers built-in JDBC ordinary and quantum repositories; see [split zero-record recovery](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/quantum-opening-recovery.md).

Every fact should have an owner, locator and maintenance entry. See the [transaction and storage specification](../references/transaction-storage-v1.md).


---

<a id="section-22"></a>

# Chapter 19 — Transaction Boundaries, Execution Plans and Deployment Capabilities

“These changes must hold together” is a business requirement; resources and protocols are implementation. SPP expresses boundaries with transaction, APP selects strategy, PHY supplies real resources, and generated plans connect them.

## Ordinary Updates Default to Optimistic Locking

The system retains query baselines. After scenario calculation and validation, built-in updates conditionally write against those baselines. If another request changed ordinary facts, the update reports conflict rather than overwriting them. APP defines retry or recovery.

Two requests read one profile. The first changes address; the second changes phone using stale facts. Its save must detect the changed baseline instead of restoring the old address with the whole old profile. Optimistic locking avoids holding a record lock throughout query and calculation while checking competition at write time.

Finds that load the participants of an updating service are plain snapshot reads, inside or outside a transaction. They take no row locks. Locking happens afterwards, once per transaction, so two scenarios that find the same positions in opposite order cannot deadlock in the database before they reach the quantum step.

|Queried Facts|What Protects Them|
|---|---|
|Ordinary participant|The write locks the row and compares the revision token read at the find. A fact changed by another transaction since then is rejected with `PERSISTENCE_VERSION_CONFLICT`; the caller re-reads and retries the scenario|
|Quantum facts|No ordinary read lock. The transaction locks every position it moves in one sorted order, by attribute and then position key, and checks bounds at settlement|
|Participant with ordinary and quantum facts|Ordinary facts are protected by the revision compare at the write; quantum facts by the sorted settlement lock|
|Query the APP declares `locked`|Keeps its row lock, because the application asked for it; declare it only on one scalar key|

SPP does not write select for update. The runtime locks at the write and at settlement, not at the find. Locking an ordinary record does not mean locking wallet quantum facts. The [transaction reads reference](../references/spp-transaction-reads.md) describes the earlier read-locking design; this chapter reflects the current rule.

## Local Joint Commit

Petstore develop uses LOCAL. Domains share a JVM and the required database, schema and connection resources, so quantum and ordinary changes enter one local transaction. Recovery applies within that resource scope. A LOCAL transaction whose calls make no quantum transfer commits as a plain JDBC transaction on its one shared resource; a quantum transfer in LOCAL still requires that shared resource.

The same database name does not prove a common transaction connection. Separate processes do not gain LOCAL merely by accessing one database. Compilation and startup validate actual identities.

## Phased Execution

Outside LOCAL, a concentrated quantum group may settle first, followed by ordinary groups according to mode. Saga restores committed phases. A later ordinary rollback cannot undo an already committed quantum change.

Plans require explicit recovery capabilities. Unsupported combinations should be rejected rather than inventing compensation. Joint success across phases differs from single-resource atomic commit.

## Conservation Execution Modes

The same quantum services can be executed in three mutually exclusive ways, selected by the PHY profile:

|Mode|Who applies the transfers|Idempotency and reversal|
|---|---|---|
|Central quantum store|One store shared by all domains of the application; cross-domain transfers are local by design|Framework idempotency store|
|QService|A separate conservation executor receives each transaction's transfers as one command|Inside the service: request identity, audit evidence and reversal by negated deltas|
|TCC (S++ Enterprise)|Try/confirm/cancel branches on each domain's own tables: APP names the reserved columns, the compiler generates the three phases and the open-source DTM server coordinates|DTM sub-transaction barrier in each domain database; reversal as the saga's compensating branch|

Switching mode replaces the PHY profile only (TCC also names its reserved columns in the APP tables); SPP models and APP conservation declarations stay unchanged, and the same tests must agree on every mode. A distributed transaction coordinator, open source where possible, is likewise a PHY choice. S++ Community, the open-source edition, runs an application in one process with the standard central quantum store in the application database; QService, the high-performance central quantum store, multi-process deployment and the distributed transaction engines are S++ Enterprise modules.

QService executes each command in several spaces (replicas) and accepts the result by majority. Quantum durability comes from this in-memory replication, not from forcing every transaction to disk; a read answers only when a majority of spaces hold the same value. A single-node deployment without replicas needs a local durable store. Spaces keep no journal of their own, and a space in the minority corrects itself per transaction: it rolls back its own execution and re-applies the authoritative result, rather than copying a whole space. The public exchange demo currently uses an interim memory-mapped request log replayed at start (Chapter 38).

### Arbitration modes

The coordinator sends every command to all spaces of a set and collects their results. Only the arbitration step differs between the two modes, which are selected per service or group in the PHY profile (vote mode is the default).

|Mode|Which result wins|Divergence between spaces|Needs|
|---|---|---|---|
|Vote mode|The majority|A fault; the minority space is corrected per transaction (roll back its own execution, apply the authoritative result)|Nothing beyond the spaces|
|Primary-space mode (design; implementation pending)|The result of the primary space; there is no vote|Expected, not a fault; the other spaces are synced to the primary's result per transaction|A liveness backend (below)|

In primary-space mode the primary is chosen from a successor order configured in advance (for example S1, then S2, then S3) that is identical in every coordinator, so coordinators never disagree about who is primary. Primacy only moves forward: when the primary dies, the next space in the order takes over with a higher generation, and a recovered former primary rejoins at the end of the order. The coordinator logs the primary's result before it answers the caller, so a new primary is synced from that log and nothing is matched twice. The mode suits conflict-heavy work, such as matching a market or settling a hot account, because one space decides the outcome and the uncertainty of concurrent execution is removed.

The cost of primary-space mode is resources, not throughput. Whether a space is dead is decided by a pluggable liveness service outside the transaction path (keepalives are asynchronous and the generation check is a single comparison):

|Liveness backend|Use|
|---|---|
|etcd lease (default)|Production; a three-node etcd cluster. A space that loses its lease fences itself.|
|ZooKeeper (Curator) or Kubernetes Lease|Optional, for sites that already run one|
|In-process timeout|Single-host tests and S++ Community|

### Joining a space and the coordinator log

A new or recovered space joins by a block-by-block rolling snapshot. The coordinator assigns a source space, which freezes one block at a time, forwards the operations it holds for that block, sends the block and unfreezes it; all other blocks keep working. The joining space overwrites the block, applies the forwarded operations and answers for that block from then on, so it comes online partly before it is complete. Until all its blocks are synced it returns results only for synced blocks, and the coordinator corrects any early result per transaction. If the source dies, the join resumes from another normal space.

The coordinator keeps the only flow: a log of every command, written before the command is sent and completed when the results return, and shipped to a hot-standby coordinator. With no standby, the coordinator writes the log itself. There is no coordinator election and no lease between coordinators; a deployment gives the application one address by ordinary hot-standby means. Spaces hold no log and no file of their own.

## Nested Boundaries

REQUIRED joins the current boundary; ending it does not commit separately. Payment uses it for a logical scope, not independently committing payment before order.

REQUIRES_NEW is independent and does not automatically enter the outer recovery chain. Independent account opening may remain completed after outer failure and needs its own handling. Appendix E describes example-backend propagation support.

## Automatic Quantum-First Planning

Ordinary updates are built-in and contain no business query, calculation or validation. Scenarios supply complete facts through preparation and quantum results.

Ordinary saves do not affect quantum inputs or outcomes; fixed quantum deltas can be aggregated or reordered only under the applicable command and settlement constraints. The compiler therefore schedules quantum transactions before ordinary updates within a boundary, allowing unordered or merged execution. Serial groups arrange post-settlement calculations and validations before ready saves run concurrently. Runtime supplies context, resources, joining and failure handling. “After quantum services” describes phases; LOCAL can still commit them together at the end.

## Business Rejection and Technical Failure

SPP omits `try/catch/throw`: business conditions are explicit checks, while APP defines technical-failure policy and runtime/PHY execute it. A failing check exits its enclosing bare block; at transaction scope it rolls back the transaction. `breakTransaction` rolls back from any depth (Chapter 15).

A database failure is not evidence that an order is absent; a payment timeout is not evidence that settlement failed. APP must confirm uncertain outcomes before retry or business disposition. Generated Java and runtime may use exceptions internally. See [participant execution](../references/spp-participant-execution.md).

## Business Failure Compensation

SPP handles business failures: once conditions are known not to hold, what should happen to established results? Different businesses may choose different responses.

Insufficient inventory may lead to waiting for restocking or cancellation and refund. The framework confirms reservations and payment, but cannot choose for parties. `transaction { ... } fail { ... }` expresses post-failure business operations. Technical execution and recovery occur first; the adjacent fail receives failure facts. Its saves use a new explicit transaction.

|Failure|Decision Required from Business Developers|
|---|---|
|Admission rejects before changes|Reject with reason; do not refund a debit that never happened|
|Inventory held but later business validation rejects|Whether to cancel, releasing the actual reservation if canceled|
|Payment settled but fulfillment impossible|Keep payment for later handling, or cancel, refund and release holds|
|Application independently accepted but approval rejected|Keep for retry or mark rejected/canceled, and decide fee treatment|
|Goods delivered but later business cannot finish|Return, refund or another remedy; state changes do not return physical goods|

These are decisions, not a universal instruction to reverse all steps. Uncommitted changes can roll back; quantum services automatically reverse original transactions without a separately written business inverse. Business still decides cancellation, release or continued fulfillment. Later partial refunds or fees are new activities, not erasing original payment history.

Compensation respects layering. Refund eligibility is SPP; timeout executing the refund is APP. SPP defines qualifications, amounts and result; APP confirms, retries and recovers. Timeout is not business rejection.

## Example: Retain an Accepted Reservation and Record Rejection

Petstore saves acceptance before reserving inventory. With ten available and eleven requested, acceptance exists but reservation cannot settle. The scenario retains the original number and records rejection for insufficient stock. From the [actual scenario](../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp), omitting initial checks:

```spp
transaction { insertPetReservationAgreement; }
prepareReservationInventory; findStockLine; identify(stockLines);
transaction {
    reserveRequestedInventory bounds {
        stockLines.available: [0, null]; stockLines.reserved: [0, null]; };
    confirmPetReservation; updatePetReservationAgreement;
} fail {
    if (ResultInfo.failure.recoveryStatus == "ROLLED_BACK" || ResultInfo.failure.recoveryStatus == "REVERSED") {
        findStockLine; identify(stockLines);
        rejectPetReservation;
        transaction { updatePetReservationAgreement; }
    }
}
```

The first transaction independently saves acceptance; failure of the later one does not delete it. Success marks RESERVED. Failure first rolls back uncommitted effects or automatically reverses the settled quantum phase, then enters fail.

`ResultInfo` is a built-in scenario participant, not an input declaration. The example acts only for ROLLED_BACK or REVERSED: confirmed rollback or recovery of committed phases. It re-queries stock, calculates rejection and saves state in a fresh transaction, outside the failed boundary.

[Rejection calculation](../../demos/petstore/src/main/spp/petshop/reservation/petshop-35-reservation.spp) marks REJECTED and distinguishes INSUFFICIENT_STOCK from RESERVATION_NOT_COMPLETED using recovered stock and requested quantity. Ten available against eleven yields the same reservation number, insufficient-stock reason and unchanged 10 available/0 reserved. A later ordinary-save fault despite sufficient stock instead records reservation not completed.

fail does not manually add inventory back. System rollback or automatic reversal handles that; fail expresses the business choice to preserve acceptance and record final rejection.

Unknown outcomes give RECOVERY_REQUIRED, so this example does not declare safe rejection. fail may record pending verification facts, but technical failure continues to APP and is not considered recovered merely because fail ran. After successful handling, status remains FAILED with handled true, rather than converting the original transaction to success. Current support is outer transaction fail in serial scenarios; multiple input contracts use `fail(targetContract)`. See [failure and system results](../references/spp-transaction-failure-handling.md).

## Technical Recovery Policy

APP defines original-request confirmation, permitted retries, durable recovery tasks and escalation. A timeout alone does not trigger cancellation or refund. The same policy applies to compensation execution: confirm actual effects and prevent duplicates before reporting completion.

## Report Actual Results

Request failure may mean no commit, partially committed phases or an unknown outcome. Settlement and recovery evidence determine actual state; an HTTP error alone does not prove rollback everywhere.

Explicit transaction semantics and deployment capabilities turn boundaries into reliable promises. Appendices D and F state detailed support.


---

<a id="section-23"></a>

# Chapter 20 — Quantum Properties, Call Bounds and Conserved Settlement

Balances and inventory frequently face concurrent changes. “Enough when queried” is insufficient; actual settlement requires bounds and consistency. Quantum properties and services make that need explicit.

## Properties and Deltas

Petstore declares wallet quantum and defines bilateral funding:

```spp
quantum update transferWalletFunds(
    Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

The arrow moves one amount from the first position to the second. The amount is evaluated once, a negative or null amount is rejected, and zero has no effect. The compiler rejects a direct assignment or increment of a quantum field, so a transfer is the only way to change one. Two roles of one entity can move the same attribute between different keys, and writing the same endpoint on both sides is an error. Several transfers in one service are several movements, each with its own amount. The service states the relationship; bounds specify this call's range. Limits generally belong to wallet-role properties, so scenarios query them before passing them. One transfer service can serve wallets with different limits.

## Transfers over a Collection

A slip with several lines moves each line's units between two holders. The quantum update loops over participant collections and each iteration is one conserved transfer; the whole slip is all or none:

```spp
quantum update moveSlip(Slip, Giving[], Receiving[]) {
    for (SlipLine line : slip.lines) {
        for (Giving source : givings) {
            for (Receiving target : receivings) {
                if (source.kind == line.kind && target.kind == line.kind) {
                    source.pieces -> target.pieces : line.units;
                }
            }
        }
    }
}
```

The two collections can be roles of one player, or one collection of the player. Each element is a distinct position of the player's conserved attribute. A transfer endpoint must be a participant parameter or an element of a loop over a participant collection parameter, otherwise compilation fails with `SPP_QUANTUM_LOOP_ENDPOINT`. A position is one object: key it once in its collection however many lines move it, because a key that occurs twice is rejected with `QUANTUM_COLLECTION_IDENTITY_REQUIRED_OR_DUPLICATED`.

Instead of the nested loops and `if`, the transfer can name its two positions with a filter and `.one`:

```spp
quantum update moveSlip(Slip, Giving[], Receiving[]) {
    for (SlipLine line : slip.lines) {
        Giving source = givings[owner == slip.giver && kind == line.kind].one;
        Receiving target = receivings[owner == slip.taker && kind == line.kind].one;
        source.pieces -> target.pieces : line.units;
    }
}
```

Each `.one` yields exactly one element of the collection parameter, and the local is that element, usable as a transfer endpoint. A line with no matching position is `QUANTUM_MATCH_MISSING`, and one matching two is `QUANTUM_MATCH_AMBIGUOUS`; either rolls back the whole slip, where the nested loops would silently do nothing or transfer twice. The key must cover the whole position identity, otherwise the compiler reports `PICK_KEY_INCOMPLETE`; fields that the find hydrating the collection already fixes may be left out. `.first` and `.last` state which of several matches to take. The same expression reads one element in a calculate or check.

The transaction locks positions in a consistent order, by attribute and then position key, to avoid cyclic lock acquisition. Bounds are checked once per command for each constrained position, against its authoritative starting value plus the net delta of all legs in that command. Intermediate leg balances are not separate admission conditions. If any bound fails, the entire command is rejected without applying any leg. Every position a call can debit, including the elements of a loop, needs an explicit entry in the call's `bounds` block, named by the scenario argument; an unlimited debit is written `[null, null]`, and a missing entry is the compile error `SPP_QUANTUM_BOUND_REQUIRED`. The limit is a fact of the business transaction, usually read from the contract, so it is not declared on the account. Credit-only positions need no entry. An empty slip applies no transfer and is rejected. A boolean fact that nothing set is `false` in generated models.

With S++ Enterprise, several domains can be composed in one application on one QService: the application binds every domain's quantum store to the same endpoint and namespace, and a consumer domain whose quantum roles are all played by other domains declares no store of its own. One transaction then reaches the service as one command covering every store it touches; stores bound to a different service are still reported as a distributed transfer that is not yet supported. Each domain contributes its own quantum definitions to the shared store; an attribute declared by several domains must be declared identically, or deployment fails with `QUANTUM_DEFINITION_CONFLICT` naming both domains. A play that moves no quantum needs no coordinator in any transaction mode, because the consumer only reads the provider's record. The service also enforces call bounds itself, inside the command, so no leg is applied when a bound is violated; the committed value of one quantum can also be read from the service without taking part in a transaction. The client reads the quantum facts of repository objects through that committed read, so a scenario sees its own settled commands, and a position is opened, idempotently, once the owner object has committed.

## One Update Is One Command

A `quantum update` is one command. An amount that reads a quantum field reads the value the position held when the command started, whatever the order of the statements. An earlier transfer of the same update does not change what a later statement reads:

```spp
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.cash -> origin.hold : dest.cash;
}
```

With `dest.cash` equal to 30 and `transfer.amount` equal to 10, the second transfer moves 30, the old value, not 40. The legs of the command net as one group and the bounds are checked once on the net result. To use the result of a transfer, read it after the update, in the scenario or in a later update.

## Transfers Stay in Quantum Services

The arrow appears only in a `quantum update`. A calculate computes amounts and a check decides admission; neither moves value, and the compiler rejects a transfer inside a calculate with `QUANTUM_TRANSFER_IN_CALCULATE`. Scenarios only orchestrate.

A quantum update may use locals, `if`, bounded `for`-each loops, `break` and `continue`; `while` is not allowed, so every service terminates. Control flow may depend on quantum values read at execution time, which lets an amount that depends on a current balance be evaluated where the balance is held instead of read first and transferred later. A service may create array elements with `new`, add them to a participant array and transfer into them in the same command. Non-quantum outputs such as a match report are ordinary participants. The S++ Exchange (rebuilt from the open-source OPEX exchange) order book in Chapter 38 uses these forms; one reconcile round is one quantum update containing many transfers.

## Query Wallet Limits First

A normal wallet may range from zero to 10,000 US dollars, while overdraft permits −500. Such facts belong to particular wallets rather than a hard-coded universal nonnegative transfer rule.

Payment queries the source lower bound; funding queries the destination upper bound; transfers obtain both sides' relevant limits. Adding 300 to 9,800 with a 10,000 maximum violates the range.

Limit queries retrieve settlement rules; balance queries support display or preliminary judgment. The scenario passes the limits, and execution checks them against actual settlement values. An earlier balance cannot guarantee success.

## Bounds Apply at Settlement

Two requests see 100 and each pays 80. Both preliminary checks can pass, but at most one settles without overdraft. The quantum implementation processes current values and checks constraints before commit.

Limits are evaluated before the call; null disables that direction's check. It does not mean unknown amount or replace a legitimate funding source. Eligibility remains explicit validation.

For each constrained position q, let x(q) be its authoritative value and Δ(q) the sum of incoming amounts minus outgoing amounts in the command. Admission requires L(q) ≤ x(q) + Δ(q) ≤ U(q), omitting an unbounded side. For example, a position at 100 with lower bound 0 can send 150 and receive 80 within one command: its net delta is −70 and its final value is 30. The intermediate −50 is not a rejection condition. Separate commands do not share this netting permission; concurrent commands still require correct admission and atomic settlement. Conservation and all other constraints remain mandatory.

## Conserve Actual Relationships

Payment source decrease and destination increase match. Reservation moves available to reserved; shipping reserved to sold. Each goods identity conserves separately; another product's increase cannot hide this one's loss.

Money and inventory use different dimensions, not one numerical conservation equation. They can cooperate under a scenario with separate conservation groups and an overall transaction or recovery plan.

## Settlement Results and Participant Completion

The framework fills participants with settlement results. These describe the transaction's facts, not a global simultaneous snapshot across sources. Later transactions can continue changing values.

Ordinary prepared inputs remain stable as agreed; dynamic quantum facts belong to quantum execution. Business must not bypass it to save nonzero balance changes.

## Automatic Inverse Transactions

Recovery applies opposite deltas to the original settlement participants, preserving later changes rather than restoring old balances. The system owns identity, deduplication and technical recovery. Chapter 21 distinguishes this automatic inverse from business reversal and compensation.

## Coordinator Log and Restart Recovery (S++ Enterprise)

The QService coordinator answers a retried request with the result of the first attempt. It keeps recent results in memory and appends every result to a log that a background thread writes to disk, never once per request. Seven runtime keys shape this, each documented with its default in the QService runtime-keys reference that ships with S++ Enterprise:

|Key|Default|Effect|
|---|---|---|
|`qservice.log.dir`|empty (memory only)|Directory of the coordinator's persisted log. One coordinator per directory; files older than the idempotency validity are deleted.|
|`qservice.log.flushMillis`|20|How often the log thread writes what accumulated. A crash loses at most this interval from the file; no request waits for it.|
|`qservice.log.payloadCapBytes`|67108864|Size bound of the stored response payloads of order requests, so a retry returns the same fills. The oldest payloads age out; a retry of one of them is answered as in doubt and never executed again.|
|`qservice.seq.ring`|4096|Records in the coordinator's in-memory ring of recent results; older ones are answered from the log. Needs its own CPU core for the log copier thread.|
|`qservice.seq.serial`|off|Layout of the requester serial (`sep:<c>` or `fixed:<n>`) that lets the coordinator number requests instead of hashing keys. Change it only with the log empty or retained.|
|`qservice.space.seqRing`|16384|Records a space keeps per coordinator of the sequence numbers it applied, used to rebuild the tail a restarting coordinator did not flush.|
|`qservice.lane.groups`|true|Lets the typed transfer lane run groups of three or more plain legs; `false` sends every group through the generic path.|

After a restart the coordinator reads its log files, so retries are answered from them and numbering continues above the earlier incarnation. It also asks a majority of the spaces for the highest sequence number they applied and for the records its log did not flush, and numbers above them. Exactly-once across the crash of one coordinator rests on its hot standby holding the entry markers.

There is one documented window. If both coordinators die together within the last `qservice.log.flushMillis`, the guarantee is best effort. A retry from a sender the log knows, whose number lies just above its last flushed number, is answered `IDEMPOTENCY_IN_DOUBT` and is not executed; the guard answers at most as often as the unflushed tail is long, so a genuinely new request in that range can be refused the same way, but never executed. A sender the log has never seen, whose first requests fell inside the unflushed tail, is not guarded, and its retry can be executed again. The window is at most `qservice.log.flushMillis` of traffic.


---

<a id="section-24"></a>

# Chapter 21 — Rollback, Inverse Transactions, Reversals and Compensation

“Undo” hides distinct duties: uncommitted rollback, settled-fund reversal, new business reversal and external compensation. Distinguishing them explains failure outcomes and recovery scope.

## Rollback Undoes an Unfinished Transaction

Technical rollback removes the current transaction's effects, retaining evidence and other independent committed results. Resources and protocols determine scope.

Committed Saga nodes are outside their original local transactions. The failed node can roll back its uncommitted effects; prior successful nodes need separate recovery.

## Ordinary Updates Can Also Be Automatically Reversed

Built-in ordinary updates contain no calculation or query for completion. They save already prepared facts. Systems can retain before facts and resulting versions to undo writes without a reverse service recalculating old values.

An address changes from A at v8 to B at v9. Recovery can restore A only if current version still equals this write's v9, and must produce a new version. Reverting the marker to v8 could wrongly accept formerly stale requests.

If another request produced C at v10, recovery cannot overwrite it. Even if values happen to return to B, the new version still matters. Version check and restore must be one atomic conditional operation, not a check followed by unconditional write.

Quantum reversal negates a delta while retaining later deltas; ordinary recovery restores facts only while the version qualifies, without later writes. Conflict requires APP confirmation and handling, not overwriting subsequent results.

## Recovering Mixed Cross-Domain Transactions

One SPP boundary may update different domains, processes and databases. It expresses joint business requirements, not a shared local database transaction. APP plans and PHY capabilities determine restoration.

Consider four updates:

|Update|Effect|Domain|
|---|---|---|
|Q1|Buyer wallet −100, merchant funds +100|Payment roles' domains|
|Q2|Available stock −1, order hold +1|Inventory|
|U1|Save order and agreed lines|Order|
|U2|Save processing receipt|Receipt owner|

Q1 and Q2 conserve different dimensions. Roles can belong to separate domains while configured unified quantum execution handles deltas. Ordinary repositories may be called remotely. Current non-LOCAL plans complete the quantum group, execute ordinary phases and retain commit records. Multiple quantum requests can settle together; ordinary updates follow configured coordination.

**If the quantum group does not settle, ordinary execution stops.** A balance or stock bound can reject the whole group. Its resource removes uncommitted effects and U1/U2 do not proceed. A purchase cannot debit without stock or save a success receipt for no settlement. Unknown quantum commit requires confirmation, not definite rejection.

**If quantum settlement succeeds but ordinary commit fails, restore both appropriately.** Suppose Q1/Q2 settle, U1 executes and U2 reports a definite conflict. If U1/U2 belong to a supported XA or Seata AT ordinary scope, that coordinator first restores its writes, then the mixed plan automatically reverses the quantum group. Executing U1 is not proof it committed independently; status follows its phase.

```text
Q1 + Q2 settled
  → Execute U1 and U2
  → U2 definitely fails
  → Undo unfinished ordinary transaction
  → Automatically reverse settled quantum group
  → Confirm every recovery result
```

**Independently committed ordinary phases need their own recovery.** Under Saga, U1 may commit before U2 fails. Roll back U2's unfinished transaction, restore U1 in reverse committed-phase order, then reverse quantum changes. U2's rollback cannot remove U1. Version-protected restoration uses U1 before facts and written version; if no later version exists it can restore without business recalculation. Otherwise retain a recovery conflict under APP policy.

**Unknown phase outcomes require confirmation first.** A remote U2 timeout may mean the receipt committed or never ran. Current mixed plans retain pending recovery instead of immediately reversing earlier commits. APP queries the original request, then completes or restores according to actual records. Otherwise funds and stock could be undone despite successfully saved order and receipt.

**Recovery failure means recovery remains incomplete.** Failed U1 restoration or lost quantum-reversal response retains original and recovery evidence. Current implementation records a failed recovery phase and still attempts others, potentially producing partial recovery. Every result must be checked; “recovery started” is not “fully undone.” APP defines later confirmation, retry and handling. Quantum inverse deduplication prevents duplicate refunds, and permitted business during recovery follows explicit policy.

Rollback concerns the uncommitted phase; quantum inverse restores committed deltas; ordinary reversal restores qualifying versions. A later bank reversal is new business, not this automatic failure recovery.

These capabilities need before facts, versions, records and backend protocols. Shared databases do not imply shared connections, and naming XA, Seata AT or Saga does not prove deployment guarantees. Multi-process deployment and the distributed transaction engines (DTM, TCC, Seata) are S++ Enterprise modules; S++ Community runs in one process. See [environments](../references/deployment-environments-and-physical-defaults.md) and [storage contracts](../references/transaction-storage-v1.md).

## Local Rollback and Split-Storage Recovery in the Bank Case

The bank case in Part VII, Chapter 33 provides a concrete comparison: cash reversal has already applied reverse fund movements when saving reversal postings fails.

|Deployment and Failure Point|Actual Funds and Ordinary Facts|System Outcome|
|---|---|---|
|Shared local transaction resource; reversal postings fail to save|Funds, the original-transaction flag and reversal contract roll back together; the original remains unreversed|`ROLLED_BACK`|
|Separate quantum and ordinary storage; posting save fails after some ordinary stages commit|Quantum inverse transactions restore funds; ordinary flags or reversal contracts may remain|`RECOVERY_REQUIRED`, `handled=false`|
|Saving the failure-disposition record also fails|Preserve the original failure, actual recovery state and secondary disposition failure|Entering `fail` does not establish successful disposition|

The case's split-storage repository has not yet implemented automatic recovery for committed ordinary stages. This does not change the principle of version-guarded automatic reversal, but shows that the backend protocol must actually be implemented and verified. Recording reconciliation facts is failure disposition; restoring funds and ordinary records is transaction recovery.

Tests also change an original contract's version after it has been queried, verifying that reversal cannot overwrite a later change. Even when split-storage funds have been restored, earlier ordinary stages may remain. The system preserves the pending-recovery result rather than allowing a direct retry to hide it. The [case verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) documents the persisted outcomes.

## Automatic Inverse Transactions Retain Later Results

Starting at 100, +50 then +20 gives 170. Reversing the first subtracts 50, leaving 120. Restoring a snapshot of 100 would erase the second activity.

The system inverses original settlement components and maintains participant identity, duplicate protection and confirmation. APP handles technical confirmation and recovery. Failure of the inverse request does not prove the inverse did not settle.

## Technical Compensation Is Declared in APP

Restoring committed ordinary phases is technical work, so the scenario does not orchestrate it and the front end does not drive it. APP names the compensating service for each phase. A compensated service and its compensation both declare the resource they run in and the argument snapshots that serve as recovery evidence (the call-time image before, the image after):

```app
at resource(shopRecords) snapshot(before, wallet.credit) snapshot(after, wallet.credit) compensate(releaseCredit) reserveCredit;
at resource(shopRecords) snapshot(after, wallet.credit) releaseCredit;
at resource(shopRecords) snapshot(before, stock.available) snapshot(after, stock.available) compensate(restoreInventory) deductInventory;
at resource(shopRecords) snapshot(after, stock.available) restoreInventory;
at resource(shopRecords) snapshot(before, salesOrder.total) snapshot(after, salesOrder.total) compensate(cancelSalesOrder) openSalesOrder;
at resource(shopRecords) snapshot(after, salesOrder.total) cancelSalesOrder;
```

The compiler checks that each target is a registered local update with recovery evidence (an after-image snapshot of its arguments), and that compensation targets do not chain further compensation. With `sagaImplementation = SEATA_SAGA` in PHY, the scenario's transaction group is compiled to an Apache Seata state machine, which runs the steps and, on failure, calls the declared compensations in reverse order; a missing coordinator or state store fails at startup instead of falling back silently. Pure quantum services take no object compensation: their reversal is the negated-delta request handled inside the quantum service.

## Business Reversal Is a New Activity

A bank reverses a completed transaction for business reasons by querying the original, checking eligibility and forming a new result. Original principal and interest components must be restored, not recalculated under today's policy.

It has its own transaction and failure handling. Cross-day rules, later dependencies, disbursed funds and external effects may constrain eligibility. This differs from technical rollback before original commit.

## Compensation Requires Business Decisions

Consumed goods or irreversible external effects may require another remedy. Content, triggers and completion criteria must be agreed; systems execute, record and retry the defined rules.

Automatic quantum inverses and version-qualified ordinary restoration do not decide physical returns or substitute fulfillment. Database restoration cannot erase external effects, and later ordinary versions prohibit forced old-value restoration.

## APP Converts Definite Technical Failures into Business Failures

Conversion requires a known outcome and agreed business meaning. A definitely rejected unique-key write may become “number already taken”; optimistic conflict may become “information changed; reconfirm.” SPP handles the result without database error types. APP defines these mappings explicitly, rather than classifying every error as one rejection.

Timeout, disconnection or lost commit confirmation can occur after commit. They indicate absence of a definite response, not business failure. APP confirms before returning success or rejection; until then, retain uncertainty and technical recovery, without triggering business compensation.

Separation therefore permits cross-layer failure information: definite, meaningful failures become business failures; uncertain ones require confirmation first.

## Evidence and Coverage

Stable request identity and result lookup are essential when confirmation is lost. Appendix F distinguishes implemented recovery paths from unresolved coordination and compensation coverage.


---

<a id="section-25"></a>

# Chapter 22 — Generation, Physical Resources and Runtime Configuration

Declarative models must become executable code, interfaces, repositories and resource access. Generation performs this conversion and checks model-implementation contracts. Reading output reveals declarations' effects.

## From Models to Runtime Artifacts

The compiler combines models, calls, role relationships and transaction boundaries with APP/PHY to generate Java models, services, mappings, OpenAPI, DDL and runtime catalogs. Chapter 12 explains the review benefits of deterministic generation.

Maintain rules in source directories and configuration, not generated Java in target: direct edits may be overwritten by the next build.

## Generation and Startup Checks

Generation detects undefined facts, ambiguous binding, illegal calls, unsupported propagation and contradictory resources. Startup checks actual override parameters, environments, identities, provider contracts and readiness.

Resolution does not depend on file names. All domains are validated before any is generated, and APP files are compiled in two passes (tables first), so a provider may sort before or after its consumers, two domains may play each other's roles, and one domain's tables and scope may be split over several APP files. A table or service declared twice is reported with both declaring files.

Static checks do not prove current remote settlement capability, and startup does not replace concurrency or fault tests. Each supplies different evidence.

## Build and Local Demonstration

Run at repository root with the documented JDK 25, Maven and dependencies:

```bash
mvn -pl :petstore-demo -am package -DskipTests -Dspp.environment=develop
SPP_PETSTORE_JDBC_URL='jdbc:h2:file:/tmp/spp-book-petstore' \
  ./demos/petstore/run-demo.sh web
```

The web demo defaults to 8086. This uses an independent experimental database; reusing the path retains old data. Appendix E provides variables and multiprocess commands.

## Interface Declarations in APP and PHY

Interface technology never appears in SPP. A scenario is business behavior; its HTTP method, path, query parameters, wire names and the HTTP status of a business rejection are deployment choices declared in APP:

```app
@parameter(path="{id}/Deposit/Initiate", method="POST")
@payload(request  = "order.facilityId=path.id, order.amount=body.Deposit.Amount",
         response = "Reference=deposit.depositId, Deposit.Amount=deposit.amount")
{ initiateDeposit; }

@rejectionStatus(FACILITY_NOT_FOUND="404", FACILITY_NOT_ACTIVE="409", fallback="400") { }
```

`@parameter` selects the method (GET, POST, PUT, PATCH or DELETE; PUT without it), `@payload` maps path, query and body names to participant fields and back, and `@rejectionStatus` maps the rejection codes of a domain to statuses, with technical failures always 500. Names are checked at compile time. The generated OpenAPI carries the declared methods, query parameters and statuses, and a runtime dispatcher serves them. For the other direction, a PHY `remote` declaration with `adapter openApiClient` calls another REST service while the remote atomic stays unchanged in SPP and APP; business outcomes such as an absent party are mapped from status codes. Money travels as a plain decimal with its scale preserved (120.00 stays 120.00) in requests, responses and path or query values.

## Hosted Pushdown into QService

Some quantum services read and change a structure that lives with the balances, such as an order book. APP can declare them a push group so that they execute inside QService (an S++ Enterprise module) next to the data. From the S++ Exchange (rebuilt from the open-source OPEX exchange) case:

```app
push group OrderBook services recordBuy, recordSell, reconcile, cancelOrder;
check pushdown strict;
group value OrderBook Market on MarketAccount.symbol;
schedule reconcile(config, market, report) after recordBuy, recordSell;
```

Services that share a non-quantum structure move together; the compiler warns when a group is incomplete and `check pushdown strict` makes that an error. The scenario sends parameters in one command and receives the report or ticket in the reply; configuration, logs and history stay in the application. `schedule` declares that a reconcile round follows each entry; S++ source itself contains no endless loop.

The publish build reads the checked S++ bodies and generates the group's Java methods. The hosted loader verifies the signed archive, links the group and runs signed smoke vectors before registering it. No server code is written by hand for the group, and without QService the same services run through S++ Community's general translation with the same semantics, though without the same efficiency. Chapter 38 reports the parity checks and measurements.

## One Source, Several Runtimes

The business source stays the same when the runtime changes. The compiler takes the same SPP, APP and PHY and emits one of three things.

|Target|Command|Emitted project|
|---|---|---|
|Native S++ Community runtime|The Maven build above|The generated Java application of this book's demos|
|Spring Boot and MyBatis|`spp build --target spring-mybatis`|A standalone Spring Boot 3.5, MyBatis, Java 21 project: controllers, services, mapper XML, schema, OpenAPI and JUnit tests translated from the `.spptest` files|
|TypeScript on NestJS and Kysely|`spp build --target ts-nest`|A standalone Node 22 project: Nest controllers and services, typed Kysely repositories, PostgreSQL schema and Vitest tests|

**Choosing a target.** Take the native runtime when the application needs several domains in one process, role performers, hosted services or the native test runner. Take `spring-mybatis` when the maintainers will own a plain Spring Boot and MyBatis project, and `ts-nest` when they will own a Node 22 and PostgreSQL project; both emit ordinary code that needs no S++ runtime library. Anything distributed is S++ Enterprise whatever the target. Technical settings that are not business rules, such as implementation bindings, 64-bit decimal storage, hosted keys and the concurrency mode of a table, are APP declarations and never compiler switches; [Appendix H](#section-54) lists them with the commands.

The message is that **S++ is the source and Spring or Nest is a target**. The emitted project is ordinary code in a widely used stack, and it needs no S++ runtime library. Leaving S++ is therefore always possible; that is a statement of trust, not a recommendation. Rules still change in the S++ source, never in generated files.

Every `check`, `calculate`, `query`, `update`, quantum update, role projection, enum, date and decimal operation is lowered independently for each target, so the target never reinterprets the business meaning. A construct a target cannot yet express is a build error that names it; the build never publishes a half-translated project. A quantum update becomes one local database transaction: rows are locked in a fixed table and key order, the legs are staged, each position's final balance is checked against its declared bounds, and only then are the writes and the transfer journal committed. A bound violation rolls back and returns the same business rejection as the native runtime.

### Community runs in one process; Enterprise distributes

S++ Community emits and runs a single process with LOCAL transactions on one database. Distribution is S++ Enterprise. Asking a target for a distributed deployment without it fails with a diagnostic (`SPRING_TARGET_ENTERPRISE_REQUIRED` or `TS_TARGET_ENTERPRISE_REQUIRED`) and never falls back silently. The compiler reads the unchanged business source; PHY chooses the technology, and an Enterprise module emits the deployment, wiring and migrations.

Two decisions are kept apart, and the book's two coordinators map onto them.

- The **transaction coordinator** decides whether a source transaction completes or compensates across its participants. Enterprise uses established open-source engines (Seata, DTM) rather than a home-made one, and the generated code carries the fences and the compensation that such engines require: reserved columns and Try, Confirm and Cancel for TCC, undo images for ordinary rows with Seata AT, saga steps with their inverses.
- The **space coordinator** decides the outcome of one quantum group across the replicated spaces of QService. It stays in Java. The generated TypeScript client contains no voting or correction logic: it encodes a command, sends it with a stable idempotency key, receives the receipt and subscribes to pushes.

|Deployment|Spring Boot + MyBatis|NestJS + Kysely|
|---|---|---|
|LOCAL (S++ Community)|Supported source shapes|Supported source shapes|
|Seata TCC and AT; DTM TCC (S++ Enterprise)|Implemented for the Petstore slice; reverse-transfer TCC planned|Seata has no Node client and is not offered; DTM is in development|
|QService, topology T2 (S++ Enterprise)|Planned generated wiring|Planned generated wiring: a Java space-coordinator sidecar on the application host plus the thin TypeScript client|
|Central quantum store, SAGA, Temporal|Planned|Planned|

Topology T2 has three process roles: the application, the Java space-coordinator sidecar and the independent space servers. The two hops are mutually authenticated TLS 1.3. Durability comes from replicated in-memory spaces, not from a disk write per transaction, so the spaces belong in independent failure domains. A focused proof ran the Petstore payment and refund through a Java client and through a generated-style TypeScript client against the same sidecar and two space servers. Both clients, each with an identically seeded wallet, saw the same steps:

|Step|Receipt|Wallet (cents)|Merchant (cents)|
|---|---|---:|---:|
|Pay 3.75 from a 10.00 wallet|SUCCESS|625|1375|
|Resend the identical payment|SUCCESS, original receipt|625|1375|
|Try to pay 99.00|BUSINESS_FAILED (bound rejected)|625|1375|
|Refund with a new reversal key|SUCCESS|1000|1000|

This proof covers one journey over the existing Java boundary. It is not generated wiring, a full application or a physical-host failure test, and it carries no performance claim.

### Parity

Each target runs the same business cases as the native runtime. The cases translate the `.spptest` assertions and the Java acceptance cases, compare HTTP status, reply, business rejection and the stored database state after each case, and run on H2 and on PostgreSQL 16.14. Counts from the Basic main at `816d0569` (release 26.12 "Altair"):

|Demo|Cases|Native (H2)|Spring (H2)|Spring (PostgreSQL 16.14)|
|---|---:|---:|---:|---:|
|Petstore (several domains)|68|68|68|68|
|Bank Deposit|90|90|90|90|
|Invoicing|12|not listed|12|12|
|Wallet ledger|11|not listed|11|11|
|Booking|9|not listed|9|9|

The NestJS target is newer: the acceptance gate defined for it is the same Invoicing and Wallet ledger cases on PostgreSQL 16, and the book gives no TypeScript count for those cases until that run is published; the credit card case below is the only TypeScript count reported. The Spring parity run covers one database per application; multiple databases, network failures and the distributed modes above are outside it.

> **Case: an open credit card platform.** [`spp-credit-card`](https://github.com/lidonge/spp-credit-card) is an issuer-side credit card platform written in S++ under the Apache-2.0 licence and mapped to the BIAN 14.0 service landscape. Its sixteen domain packages hold 111 scenarios, and the S++ sources are the requirements: no separate rule catalogue exists. It has 269 native S++ tests, built and run in CI against the public S++ Community SDK. It runs on the native S++ Community runtime, and the same 269 tests pass on the TypeScript target (Node 22 with PostgreSQL 16) and on the Spring Boot with MyBatis target (H2 and PostgreSQL 16, none skipped). A cross-domain call that has neither a fake nor a locally deployed provider fails loudly instead of passing. The S++ Enterprise deployment is planned, not yet available.


## Numbers and Resources

PHY selects representation and capacity; APP organizes technical mappings. SPP specifies rounding; inexact unsupported conversion must fail rather than silently alter meaning. An application may also declare the in-memory decimal representation in APP, for example `decimal default (32,14) as long128;` (Chapter 24).

develop and testing can use different deployments and plans for one scenario. Compare selected environment, generated catalog and startup arguments rather than using artifacts from one to prove another.

## Verify That Declarations Are Honored

A successful build establishes source-generation checks, not actual business completion. Execute scenarios and verify results. The later Petstore practice follows requirements through fund and stock movement to show the architecture as a complete system.


---

<a id="section-26"></a>

# Part V — Separating Business and Technology

Business scenarios describe participants, calculations, settlement and failure handling. We now examine the technical capabilities surrounding them: performance, security, reliability, observability, governance and evolution.

Using different needs of one order, this part introduces caches, on-demand data, protection, idempotency, duplicate guards and governance. APP selects strategies and interception scope; PHY binds Java technical services, resources and protocols. New technical implementations can extend capabilities without technical calls in SPP. Chapter 23 shows how APP binds a collection to a library implementation and describes the planned interceptor for changing service inputs or outputs. Chapter 27 builds a custom service hook.


---

<a id="section-27"></a>

# Chapter 23 — Benefits of Separating Business and Technology

Technical capabilities should be reusable without changing business contracts. Chapter 12 defines the layer boundaries; this chapter shows how APP interception and PHY bindings implement that separation. It ends with the two mechanisms behind it: the interceptor, a wrapper above a service, and the implementer, a wrapper below a declaration.

## Review, Adaptation and Reuse

A discount change belongs to SPP; a new customer endpoint belongs to APP/PHY. A replacement provider must preserve facts, effects and failure semantics, not merely types: timeout cannot become “not found.”

Shared request identification, encryption, tracing and throttling reduce duplicated technical implementations across orders, reservations and funding. Configuration selects the scope; implementation and verification establish the guarantees.

## Bind Java Technical Services Through APP Interception

Capabilities need not all be built into the compiler. Technical developers can implement Java services and bind them around scenario or atomic calls. SPP remains business; APP chooses targets and stages; PHY chooses classes and parameters.

To record all shop-service durations without modifying each payment, order or query, Petstore's [technical APP](../../demos/petstore/src/main/spp/petshop/technical-services.app) declares:

```app
technical services { invocationTrace; }
intercept services {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}
```

`invocationTrace` names a capability. `intercept services` matches all generated services in this domain, including scenarios, ordinary CRUD and quantum services. `intercept scenarios` limits it to scenarios; `intercept findBuyer, reserveShopPet` selects named services. This is a technical binding, not a business call to a logging atomic service.

Its [PHY](../../demos/petstore/src/main/spp/petshop/technical-services.phy) specifies:

```phy
phy {
    technical service invocationTrace {
        implementation: "com.servpp.service.technical.InvocationTraceService";
        config logger = "spp.petstore.invocations";
    }
}
```

The basic CLI accepts this declaration and reports when the optional trace implementation is unavailable. Custom hooks implement `TechnicalService` and must be on the runtime classpath. APP declares name and scope; PHY binds class and configuration. Chapter 27 builds a slow-call observer.

|Stage|When|Typical Use|
|---|---|---|
|before|Before business invocation|Technical access control and start recording|
|after|After normal return|Duration, validation result and completion recording|
|failure|When technical error propagates|Diagnostics and alerts|

`after` means normal method return, not validation acceptance or outer transaction commit. A reservation rejected and handled by fail can return normally and trigger after. Recording after alone cannot certify successful payment.

The interface exposes read-only service identity, kind, trusted headers, duration, validation result and technical error, not mutable participants. It directly supports observation and identity-based control. Data rewriting, query replacement or response changes need suitable adapters. Java capability can evolve while business ownership stays explicit. See the [interception protocol](../references/app-technical-services.md).

## Two Ways to Separate Business from Technology

A service hook wraps a business call from above. APP selects the call and the stage, and PHY names the technical class. A collection implementer works below a declaration. APP selects the data structure that will hold the collection.

### Interceptor: A Wrapper Above

An interceptor leaves the service's internals unchanged and adds technical behaviour at its input and output boundary. The design covers four uses:

- **Transform input or output**: encrypt a field, mask a card number.
- **Route**: send reads to a replica and writes to the primary, or choose a shard.
- **Short-circuit**: answer from a cache, or refuse a call that exceeds a rate limit.
- **Observe**: record metrics, audit trails and traces.

Why any business service can be intercepted follows from the S++ theory: all business decomposes into b*p, a behaviour applied to a participant. The behaviour of a technical concern is itself a b*p. Composing a technical b*p onto a business b*p yields a new, independent technical b*p, and the business b*p is not edited. Sharding, read/write splitting, caching and metrics are therefore compositions, not special language features.

The wrapper must preserve the business result. With the service hooks shown above, a read-cache handler can check for a hit in `before`. On a hit it can call `event.call().complete(cachedResponse)` to return the saved response. On a miss it lets the read run.

**Planned (A-400).** A general wrapper that can rewrite service inputs or outputs is planned, with explicit opt-in for the quantum path.

### Implementer: A Wrapper Below

An implementer is the opposite shape. The S++ declaration is the outward interface and its appearance is fixed; only the inner implementation is swapped. The declaration states the semantics, and whatever sits inside must honour them.

In this order book, each bid price has one queue. Orders within a queue are sorted by acceptance number.

```spp
domain orderbook;

Entity MarketAccount {
    String symbol;
    BookQueue[] bids ordered by price unique;
}

Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
}

Role QueueItem {
    long acceptNo;
}
```

The default collection is a ring. To change the storage, keep the S++ file and add these bindings to APP.

```app
domain orderbook;

bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" {
    step: "0.01";
    low: "50.00";
    slots: "10000";
};

bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" {
    capacity: "64";
};
```

`SteppedOrderedMap` stores prices on a grid. Here, 50.00 uses slot 0 and 50.01 uses slot 1. Prices outside the 10,000 slots or between ticks go into a sorted fallback. `MonotonicFifoRing` starts with room for 64 orders and grows as needed. Use it when acceptance numbers arrive in nondecreasing order. It rejects an insert whose key is lower than the last one.

A collection binding can be used on the quantum path. Run the same business tests with and without the APP bindings. To compare the library implementations with the default ring, run this test from the `spp-basic` checkout.

```sh
mvn -pl appframe -am -Dtest=SppLibCollectionsTest -Dsurefire.failIfNoSpecifiedTests=false test
```

### Choosing Between Them

| | Interceptor | Implementer |
|---|---|---|
| Position | Above the service, at its boundary | Below the declaration, inside |
| Changes | What goes in or out, where it runs, whether it runs | Only how the declared semantics are realised |
| Adds behaviour | Yes, a technical b*p | No |
| Quantum path | Explicit opt-in planned for the general wrapper | Allowed |
| Correctness shown by | The technical b*p leaves the business result unchanged | Same business tests pass on default and bound implementation |

Use an interceptor when a technical concern must be added around a service; use an implementer when the declared semantics are right but the default representation is not the fastest for your workload.

With full separation, the contract between business and technology is the S++ declarations together with the business tests. Whether a swapped technical implementation is still correct, whether an implementer or an interceptor that must not change results, is decided by those tests. Test sufficiency therefore matters more than a quality metric: when every mutant of the business logic is caught by the tests, a technical swap that passes them cannot have altered the business, and that is the guarantee of decoupling.

## Optimization Must Honor Business Agreements

Display names may tolerate caching; payment cannot overwrite balances based on caches. Lists may return summaries, while returns need eligibility facts.

Business defines fact purposes and results; technology chooses strategies. It cannot omit checks or relax quantum bounds for speed or success rate. Freshness, recovery and outputs must honor agreements.

The next chapters discuss performance, security, reliable execution and governance. Facilities may reside in runtime, integration or adapters, without each becoming a remote microservice.


---

<a id="section-28"></a>

# Chapter 24 — Performance Through Caching and On-Demand Data

Optimize repeated access, read sets and output sets independently of business service granularity (Chapter 11).

## Observe Performance Before Choosing an Optimization

APP after/failure can collect query and scenario names, durations and faults, identifying whether product access or saving dominates. No timing code enters SPP. A Java collector can integrate metrics through PHY.

Current interceptors only expose invocation metadata. They cannot modify participants or return a cached answer while skipping a query. Observation fits directly; caches, field selection and response projection belong in query, repository or output adapters.

## Caches Reduce Repeated Access

Ten cart lines may reuse product information. Request caches reuse facts within a call; process caches share across requests; shared caches reduce source-domain reads across application instances.

Remote product names and categories can be cached locally. Business still calls role queries; technical cache hits complete facts without explicit “cache first, database next” in scenarios.

Keys must distinguish participant identity, loaded fields and version. Having a name does not imply having price and status. Freshness follows purpose: name display may tolerate age, while settlement needs authoritative mechanisms. Cached balances can support display or preparation, not settlement.

## On-Demand Queries Reduce Read Sets

A role chain may expose many properties while quotation needs only tier, price and quantity. Compile-time use analysis can form a required set, with queries retrieving its sources.

Buyer may include name, avatar, address and tier. Discount only needs tier; ordering adds address. Role granularity remains Buyer while loaded volume decreases.

Retain identity, internal baselines and loaded-property markers. An unloaded address must not become an empty saved address. Partial loading and saving need a protocol, not merely shorter SQL.

## On-Demand Responses Reduce Output Sets

Calculation input and display needs differ. Quotation may use addresses and complete pricing facts while showing only names, quantity, unit price and total.

APP can define output sets per entry: order summaries, detailed lines, or payment receipt and system result. Roles and contracts retain meaning; output adapters select allowed needed fields.

Queries determine retrieval; response selection determines disclosure. Internal sensitive facts need not reach the page. Selection must cooperate with permissions, masking and replay.

Current generated web interfaces mainly return completed input objects and result information. General projection, role-use query pruning and multilevel caches need further implementation and scope verification. These are optimization methods, not universally completed capabilities. Appendix C13 specifies conditions.

## Batching and Execution Paths

Independent goods can use batch or parallel queries. Quantum services can merge requests. Ready ordinary updates can save concurrently.

Calculations and validations normally run in the scenario process, avoiding network calls for small work. Compressing large payloads saves bandwidth but adds encoding cost and should follow measurement.

Measure full latency, read/output volume, cache hits and source calls. Faster lists that cause many later detail reads may need adjusted data sets. Appendix C gives experiments.

## Optimisation Layers

Performance work never edits business source. It happens in three places:

|Layer|What it may do|Example|
|---|---|---|
|Compiler, general|Lowerings that S++ semantics already grant to every program|Decimals by declared precision: up to 18 digits as a scaled `long`, up to 38 as an exact 128-bit value, wider as BigDecimal; overflow is an error, never a wrap|
|APP selection|Representation and structure choices for one application|`decimal default (32,14) as long128;`, `bind BookQueue.items : ring;`, a push group (Chapter 22)|
|Platform library referenced from APP|A general structure supplied by the platform (QService platform libraries are S++ Enterprise components), loaded by a versioned identifier|`sink orderPool using "qservice.order-book/1" { ... }`, an order-book index for an ordered row pool|

The compiler applies only what the language grants. A field that is too wide for a fast path is reported, not narrowed: precision is a business or APP decision. A structure the language does not imply, such as a columnar layout, is not introduced by the compiler; it must be selected in APP or supplied by a platform library. A platform library is general: the order-book sink serves any pool whose named queries read an ordered collection by partition, side, status and price, and the same checked queries run on the general index when the library is absent.

Hand-written versions are useful as lower bounds for estimating what remains, not as published results. Chapter 38 reports generated-code measurements together with the hardware they ran on.


---

<a id="section-29"></a>

# Chapter 25 — Encryption, Fingerprints and Security Services

Security protects requests, facts and results. Technical authentication and integrity do not replace business eligibility.

## Protect Transfer and Storage

Customer addresses may travel across domains and be stored. Integration can protect transport and select field encryption without business handling ciphertext, key choice or decryption calls.

Transport and at-rest encryption have distinct scopes and do not replace each other. Specialized facilities manage keys; PHY supplies endpoints and configuration. Rotation and upgrades affect adaptation while meaning stays stable.

Authentication and decryption may precede business; output encryption follows. Technical ordering has its own dependencies and is not arbitrarily exchangeable because business atomics can be concurrent.

## Fingerprints Identify Content; Integrity Protection Verifies It

A content fingerprint is a normalized digest for detecting change. A request number first transferring 100 and later 200 is not a retry; comparing facts or fingerprints detects the conflict.

Cover relevant content, including parties, not just amount. Consistent normalization avoids treating reordered fields as changed business. Identity identifies the call; fingerprint checks its content against the original.

A plain digest does not authenticate a sender or stop an attacker replacing both content and digest. Use authenticated message checks or signatures when protection requires origin and integrity. SPP receives verified facts; integration establishes trust.

Biometric fingerprints also belong to authentication. If business explicitly requires verified identity, that qualification and result enter business rules. Means and eligibility have separate places.

## Authentication, Permissions and Business Eligibility

Authentication establishes who calls, access control what entries and data they may access, and business validation whether this activity is eligible.

A logged-in buyer may query only authorized orders. Refunds additionally check ownership, delivery and deadlines. APP supplies trusted identity and protection; SPP expresses relationships and qualifications.

A submitted Buyer object is not proof of its identity, and a browser duplicate marker is not authentication. Integration verifies origin and binds trusted identity to participants before business processing.

## Technical Access Control with before

An internal entry may accept only specified verified callers. A Java technical service reads trusted headers in before and rejects unauthorized calls before business starts. APP selects entries, PHY selects implementation, and SPP needs no technical identity code.

before failure prevents invocation and enters failure with the original technical error. Trusted headers must already be established by authentication; arbitrary user values cannot become credentials. Ownership and payment eligibility remain SPP checks.

Current metadata excludes addresses, amounts and message contents. Field encryption, content fingerprinting and masking need data or communication adapters. Interception can audit calls, but committed-transaction evidence must also use transaction/storage records.

## Output Control and Audit

Order details may show a telephone number while lists show a masked one. APP can combine permissions, selected fields and masking, including logs and replay rather than only normal responses.

Technical audit records callers, entries, verification and traces. Business contracts record parties, amounts and processing results. Correlated identities support distinct safety and business inquiries without exposing keys or unnecessary sensitive facts.

Facilities can serve many scenarios, but algorithms, key management, authentication and permissions require implementations and scope verification. This chapter does not assume all security infrastructure is built in.


---

<a id="section-30"></a>

# Chapter 26 — Idempotency, Duplicate Guards and Reliable Execution

A repeated request must not duplicate business effects. Distinguish request identity, business duplicate rules, concurrent writes and uncertain outcomes.

## Idempotency Identifies the Same Request

A 100-dollar payment may settle without its response reaching the page. Retrying the same identity and content should restore the result, not debit again.

Current remote-update protocols identify caller, caller serial and target service. Identical content replays original participant facts and result; changed amount or payee under the same serial conflicts. Registration tracks running, completed and recovery-needed requests, not just a seen flag.

An order number and technical request serial differ. One order has many processing activities; a retry must retain the original call identity. New serials on every retry prevent recognizing the same payment.

## Duplicate Guards Identify Repeated Operations

Transport idempotency concerns one request; UI guards also catch similar clicks with different serials. Repeated “add to cart” may be one accidental action.

APP declares identity keys, facts and a window, such as buyer, goods and quantity. After expiration, another addition can be legitimate; rejection must not be permanent.

Whether an order can be paid again is SPP business eligibility. Expired technical windows do not make it payable or imply no previous settlement. Both protections cooperate.

Current remote idempotency and UI guards are separate. Local calls do not repeat transport registration; quantum deduplication belongs to its backend. Queries do not replay through the update protocol; query caches are distinct. See [call idempotency](../references/app-call-idempotency-and-duplicate-guard.md).

## Optimistic Locking Protects Competition Between Different Requests

Two legitimate profile edits may share stale facts without being duplicates. Conditional updates compare query baselines and reject overwrites after new versions. Quantum services apply deltas and actual bounds.

Deduplication, versions and quantum settlement protect repeated calls, competing replacement and quantitative change respectively. One duplicate key cannot replace all three.

## Confirm Outcomes Before Retrying

Timeout may mean uncommitted work or lost confirmation of committed work. APP queries original execution or retains recovery status. Repeating an entire uncertain scenario can duplicate debit or acceptance.

Confirmed full restoration with no independent stage committed may permit retry. Partial or unknown completion needs continued original recovery. Quantum inverses are automatic; ordinary restoration follows version contracts; business handling follows rules. Part IV, Chapter 21, distinguishes them.

Retries need deadlines, limits and backoff. Exhaustion does not create a compensation policy; preserve evidence and enter defined technical handling.

## Interceptors Observe; Execution Protocols Confirm

Java services can correlate request identity, target and failures. Scenario entry events may include idempotent replay; if replay does not execute atomics, it produces no repeated atomic execution events.

Two entry events do not prove two debits; atomic after does not prove outer commit. Registration, journals and receipts establish actual duplication.

Current after/failure are observation stages, and failures do not replace original results/errors. There is no arbitrary retry, result mutation or independent commit callback. failure must not simply rerun payment. Execution protocols retain confirmation and reversal responsibility; interception supplies diagnostics.

## Durable Records Survive Restart

Memory-only registration can forget requests after restart. Required update recovery uses durable identities and results coordinated with actual settlement.

The framework supports memory and JDBC stores with different capabilities. Unknown or partially committed records cannot expire into brand-new requests. Split zero creation also uses durable technical tasks rather than new business compensation. Central strategies keep scenarios focused on results rather than rewritten retry protocols.


---

<a id="section-31"></a>

# Chapter 27 — Runtime Governance and Technical Evolution

Runtime governance protects capacity and makes failures observable without changing business meaning.

## Traces and Metrics Locate Problems

Slow ordering may reflect product queries, stock settlement waiting or ordinary-save conflicts. “Order failed” alone identifies none.

Trace scenarios, domain calls, phases and recovery. Measure duration, errors, cache hits, version conflicts and pending requests. Distinguish settled quantum work, failed ordinary work and unconfirmed inverses.

Contracts answer what was bought, paid and processed; traces answer paths, failures and recovery progress. Correlation avoids exposing connections or threads as page business state.

## Add a Slow-Call Observer in Java

Suppose calls over 200 ms need a separate record. Add a technical service without changing scenarios. This example uses current TechnicalService (maintainer reference: `../../appframe/src/main/java/com/servpp/service/technical/TechnicalService.java`) and TechnicalInvocation (maintainer reference: `../../appframe/src/main/java/com/servpp/service/technical/TechnicalInvocation.java`):

```java
package example.technical;

import java.util.Map;
import java.util.logging.Logger;
import com.servpp.service.technical.TechnicalInvocation;
import com.servpp.service.technical.TechnicalService;

public final class SlowCallObserver implements TechnicalService {
    private long thresholdNanos;
    private Logger logger;

    public SlowCallObserver() {}

    @Override
    public void configure(Map<String, String> config) {
        long millis = Long.parseLong(config.getOrDefault("thresholdMillis", "200"));
        if (millis < 0) throw new IllegalArgumentException("Negative threshold");
        thresholdNanos = Math.multiplyExact(millis, 1_000_000L);
        logger = Logger.getLogger(config.getOrDefault("logger", "spp.slow"));
    }

    @Override
    public void handle(TechnicalInvocation event) {
        if (event.elapsedNanos() > thresholdNanos) {
            logger.warning("service=" + event.serviceName()
                + " phase=" + event.phase()
                + " elapsedMicros=" + event.elapsedNanos() / 1_000);
        }
    }
}
```

A public no-argument constructor is required. Registration calls configure; execution calls handle. Instances can receive concurrent calls, so do not store a request's start time or identity in shared fields. This example initializes threshold and logger once, and uses each event's data.

Put the class on the runtime classpath, then observe scenarios in APP:

```app
technical services { slowCall; }
intercept scenarios {
    after: slowCall;
    failure: slowCall;
}
```

Bind implementation and parameters in PHY:

```phy
phy {
    technical service slowCall {
        implementation: "example.technical.SlowCallObserver";
        config thresholdMillis = "200";
        config logger = "spp.slow";
    }
}
```

The same structure integrates metrics, traces and alerts; identity-based controls or throttling can choose before. Thread-pool isolation, cancellation and message transformation still need runtime or communication adapters, not observation alone.

## Interception Scope and Failure Meaning

All-service matching applies only to its declaring domain. A shop proxy and product provider are separate calls; observing provider internals requires product configuration. Declaration and phase-list order determines execution. Duplicate service-stage-technical-service matches fail compilation.

before may block invocation. after faults become diagnostics while later observers continue. failure faults attach to the original error while others continue, without replacing it. Logging failure cannot rewrite an already normally returned business result.

Method return also differs from commit. Quantum return may precede outer settlement; one scenario after cannot represent several sequential commits. Current interfaces have no independent commit callback. Execution records determine settlement and recovery.

Technical services are not registered as SPP atomics, avoiding recursion under all-service matching. Business completes activities; technical services surround calls with facilities.

## Throttling and Isolation Protect Resources

A slow external catalog can occupy connections and threads until other business suffers. Limits, deadlines and isolated pools reduce propagation.

Throttling limits admission rate, isolation separates resources, and circuit breaking pauses access to persistently failing dependencies. These improve handling but cannot interpret unavailable dependencies as missing goods or guarantee whole-business success.

Timeout ending page waiting does not stop background updates. Confirmation and execution status must cooperate with response-time policy.

## Degradation Must Preserve Meaning

Unavailable recommendations can be omitted and failed images replaced. Display adaptation can handle these.

Unavailable price sources cannot silently cause old-price settlement, nor payment faults mark orders paid. Agreements define optional output, acceptable cached facts and mandatory suspension. Technical methods honor business-approved outcomes.

Async notification is similar. Queues may carry notices, but an order-success promise cannot silently precede confirmed stock and funds. If business accepts now and processes later, SPP explicitly defines phases and contract states.

## Conversion and Environment Adaptation

Adapters normalize external field names, formats and number representations into agreed facts. Dates, serialization and compression can be shared.

A protocol change still supplies goods-role facts. Localization can use constants and resources. Currency conversion and rounding alter business amounts and are not mere formatting.

PHY supplies environment endpoints, storage, caches and keys. Operators configure existing capabilities; naming an unimplemented option does not make it work.

## Verify Evolution

Each change needs objectives and coverage. Caches require freshness/invalidation; durable guards concurrency/restart; transaction deployments commits/inverses/unknown results; security trusted identity and output protection.

Technical tests honor capability contracts while business tests retain calculations, qualifications and agreements. Separate reviews meet at shared requirements. Petstore next connects roles, services, scenarios and integration into complete practice.


---

<a id="section-32"></a>

# Part VI — Complete Petstore Practice

The first five parts introduced the models, how services cooperate, the language, consistency and the separation of business from technology. This part applies all of them to one buyer's complete journey in the Petstore demo, through its models, scenarios, APP and PHY. The journey covers opening accounts at zero, funding a wallet, receiving stock, quotation, ordering, payment and shipping, and then cancellations, returns and failures.

The amounts and quantities are illustrative, so you can check every step by hand. Each snippet links to the real file. The text says clearly what the demo implements and has evidence for, and what is only proposed, such as caching, on-demand data loading and a full security and governance setup. Experiments and detailed arguments are in the appendices.

## A Code-Size Comparison with Java

The comparison below uses the recorded source baseline described in Appendix F7. Later expanded formatting and English/USD presentation change physical line counts; these historical figures are not counts of the current downloadable files.

The four-domain, 34-scenario example covers membership, goods, cart, orders, payment, fulfillment, returns and reservations. Its source generated the following Java:

|Content|Files|Code Lines|
|---|---:|---:|
|SPP business models, services and scenarios|63|999|
|Business enums|2|18|
|APP and PHY configuration|8|331|
|Maintained S++ source total|73|1,348|
|Tool-generated Java|962|100,151|

Counts exclude blank lines and comments but include brace-only lines. About one thousand business lines plus three hundred configuration lines expand into about one hundred thousand Java lines, including models, request/response types, interfaces, implementations and integration. Business specialists mainly maintain SPP; tools deterministically produce expanded models, calls and persistence.

A rough Spring Boot + MyBatis + Lombok estimate is:

|Java Scope|Maintained Code and Configuration|
|---|---:|
|Conventional monolith for 34 scenarios using local transactions|About 6,000–10,000 lines|
|Including this example's domain calls, conserved transactions, durable idempotency and recovery responsibilities|About 10,000–20,000 lines|

Java, SQL/Mapper and necessary configuration are counted together, as with S++ source plus configuration. Dependencies, tests, pages and generated accessors are excluded. Existing frameworks and components are assumed to handle repetition; developers need not rewrite generated output line by line.

The rough comparison is thus about 1,350 maintained S++ lines versus ten to twenty thousand conventional Java-project lines. Java ranges are responsibility-based estimates, not independently measured implementations. One hundred thousand is actual generated volume, a different quantity. [Appendix F7](#section-52) gives methods and assumptions.

## Connecting to the First Five Parts

|Practice|Principles Applied|
|---|---|
|Identify roles, contracts and responsibilities|Part I completeness and polymorphism; Part III models and services|
|Arrange queries, calculations, validations and saves|Part II dependencies and concurrency; Part III scenarios|
|Settle money/inventory and handle failure|Part I quantum services; Part IV transactions, conservation and recovery|
|Configure storage, requests, security, performance and deployment|Part III layers; Part IV guarantees; Part V technical capabilities|

For each chapter, ask four questions. Is the activity complete? Are the inputs of each step ready when it runs? Do settlement and storage agree? Do the technical choices honor the business rules?


---

<a id="section-33"></a>

# Chapter 28 — Identifying Roles, Behavior and Services from Requirements

Part VI follows one illustrative Petstore journey from start to finish. A VIP buyer adds 500 USD to a shop wallet, buys two units of one product at 60 USD each, pays, and receives the shipment. These amounts are chosen for the book so that every step can be checked by hand. They are not fixed seed data in the demo.

This chapter does the modeling work before any code runs. It turns the requirement into activities, then into entities, roles and contracts, and finally into the services that a scenario calls.

## Describe Complete Activities First

“The buyer purchases goods” is too broad to model. It hides several activities, and each one has its own participants and its own definition of “done”. Split it first:

|Activity|Participants|Completion Result|
|---|---|---|
|Funding|Buyer, settlement source, funding contract|The wallet increases; the source decreases by the same amount|
|Ordering|Buyer, cart, goods, stock, order|Terms are saved, stock is reserved, the cart is updated|
|Payment|Buyer, merchant, order, payment contract|Funds are transferred, the order is marked paid, a receipt is created|
|Shipping|Buyer, order, inventory, shipment contract|Reserved stock becomes sold; the shipment is recorded|
|Return request|Buyer, order, request contract|The reason and the processing state are recorded|
|Return approval|Buyer, merchant, order, inventory, refund contract|Funds are returned, stock is put back, the result is saved|

Take payment as an example. A Java design often starts with a `Buyer` class and adds a `pay()` method to it. But taking money out of the wallet is only one part of payment. Payment is complete only when the payee is known, the buyer is allowed to pay this order, the amount is the agreed amount, the order status changes and a receipt exists. If you start from the methods of one class, these duties end up spread over several classes. If you start from the activity “pay an order”, you list all of them in one place. This is the main idea of Part I, Chapters 1–2.

## Separate Entities, Roles and Contracts

Three kinds of model appear in the Petstore (Part III, Chapter 13):

- An **entity** is a thing with its own identity and storage, owned by one domain. `Person` belongs to the customer domain. `Product` belongs to the product domain. `StockLine` and `StockSupply` belong to the inventory domain.
- A **role** is the identity that a thing takes on in an activity. In the shop, a person acts as a `Buyer` or a `Merchant`, and a product acts as `Goods`.
- A **contract** records the facts of one agreement or request, such as an order (`ShopOrder`) or a payment request.

The shop does not take ownership of customer or product data. It declares a role and states which entity plays it. For example, the shop's `Buyer` role lists the facts the shop needs, including its own wallet:

```spp
Role Buyer {
    business("Membership account number used to identify the buyer and verify order ownership") String membershipNumber;
    business("Registration number of the linked customer-domain subject") String customerNumber;
    String name;
    String email;
    String address;
    MemberTier tier;
    quantum decimal(19, 2) wallet;
}
```

The `Person` of the customer domain plays this role. Name, email and address come from `Person`; tier and wallet are the shop's own facts. The APP file binds the role to its player with `play Buyer by customer.Person { ... }`. In the same way, `Product` plays `Goods`.

Some roles are played by two participants together. A buyer and a goods item jointly form a `CartLine`, and only the cart line owns the quantity:

```spp
Role CartLine {
    Buyer;
    Goods;
    int quantity;
}
```

When an order is placed, each goods item becomes an `OrderLine`. The order line copies the name and price at that moment:

```spp
take Goods as OrderLine {
    String name = name;
    decimal unitPrice = price;
}
```

This copy matters. Suppose the shop later renames “Pet Food A” to “Pet Food A — New Packaging” and raises the price. An old order must still show the name and price the buyer agreed to. So the current name and the agreed name are two different facts. The APP file states this with `current(Goods.name)` for the live product and `snapshot(OrderLine.name, OrderLine.unitPrice)` for the order line. Chapter 32 shows the APP lines and how to test them.

Membership numbers and order numbers are business facts: customers see them and use them. The `business("...")` text in the model says why such a field exists. Technical keys, row versions and generated identifiers that no customer ever sees belong in APP, not in SPP (Part III, Chapters 13–14).

## Classify Scenario Responsibilities

A scenario is the entry point for one activity. It calls small services, each with one job. The payment scenario uses five kinds:

|Responsibility|Petstore Example|Work|
|---|---|---|
|Query|findBuyer, findMerchant, findShopOrder|Load existing facts|
|Validation (check)|checkOrderOwner, checkPaymentEligibility|Confirm ownership and that payment is allowed|
|Calculation|preparePayment, preparePaymentAgreementReceipt|Work out the amount, the new status and the receipt|
|Quantum update|payOrderFunds|Move funds from the wallet to the merchant|
|Ordinary update|updateShopOrder, insertReceipt|Save the prepared facts|

Developers write the calculations, checks and scenarios. Queries such as `findBuyer` and ordinary saves such as `updateShopOrder` come with every entity; you do not write them. The quantum update is one line:

```spp
quantum update payOrderFunds(Buyer, Merchant, PaymentAgreement) {
    buyer.wallet -> merchant.cash : paymentAgreement.paymentAmount;
}
```

Notice what this update does not do. It does not look up the order total and it does not compute a discount. A calculation has already put the amount into `paymentAgreement.paymentAmount`. All rules sit in visible calculations and checks, in the order the scenario lists them. The updates only store or move what was prepared, so they can be implemented and tuned separately.

## Role-Based Reuse

Because services take roles, not concrete classes, one service can serve several players. The quotation calculation reads three things: the buyer's tier, the goods price and the cart-line quantity. It does not care whether the buyer is a person, a company account or a test fixture.

Suppose the shop later sells to business customers, stored in a different domain as `Company`. If `Company` can play `Buyer`, with a tier and an address that mean the same thing, the existing quotation works unchanged. If the tier of a company means something else, for example a contract price list instead of a VIP discount, it must not simply be mapped onto `tier`. In that case it needs its own role or its own calculation. Reuse is safe only when the meaning matches, not just the field names (Chapter 8).

## Follow Both Business and Technical Source

To read the real code, start with the [requirements](../../demos/petstore/docs/implementation-path.md). Then open the [payment scenario](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp) and look up each service it calls. For every step, ask three questions: what facts does it use, what does it produce, and what must finish before it can start?

Then read the [APP file](../../demos/petstore/src/main/spp/petshop/petshop.app) and the [PHY file](../../demos/petstore/src/main/spp/petshop/petshop.phy). They hold storage, duplicate guards, transactions and resources. The source is split into folders by function (order, payment, returns and so on). The folders only organize files. They do not change which domain a model belongs to, and they do not decide which machine runs it.

The next chapter creates the participants and their resource sources, then follows one set of amounts and quantities.


---

<a id="section-34"></a>

# Chapter 29 — Opening at Zero, Funding and Stock Receipt

Before anyone can buy, three things must happen. Accounts and stock records are **opened**: they get an identity and start at zero. The buyer's wallet is **funded**. The shop **receives stock**. Opening creates identities only. Funding and stock receipt move value from a named source to a named destination.

## Opening Creates Identities, Not Value

A quantum property is a balance that can change only by a transfer from one property to another (Part I, Chapter 5). In the Petstore these are the buyer's wallet, the merchant's cash, the settlement source, and four stock figures per goods item: available, reserved, sold and the supply source.

When a buyer registers or a goods item is listed, each of these properties starts at zero. Opening is not a transfer. It writes no non-zero entry to the transaction journal, because no value moved. There is one more rule: if the opening request is sent again, for example after a timeout, it must not reset a wallet that has been funded in the meantime. A retry of “open” must never act as “set to zero”.

The business source only says which identities exist. Technology prepares the records and the storage addresses of the quantum properties. When ordinary records and quantum balances live in different stores, the runtime confirms the zero creation with a durable task and recovers it if a step fails, so each scenario does not need its own database retry. Part IV, Chapter 18, and Part V, Chapter 26, explain this lifecycle.

After opening but before funding, the buyer exists with a zero balance. That is a valid state you can query and explain: “registered, nothing paid in yet”.

## Funding Moves a Conserved Pair

Funding 500 USD increases `buyer.wallet` by 500 and decreases `settlementAccount.balance` by 500. Both start at zero, so the results are 500 and −500. The sum is still zero. This is conservation: money moved, nothing was created.

Why may the settlement source go negative? Inside the demo, it stands for “money that came from outside the shop”, such as a card payment. A negative balance there means “the shop owes this amount to the outside world”, which is exactly what happened. In a real integration, the funding source, the incoming payment and the settlement must be confirmed before this transfer. The negative source does not allow anyone to create wallet money for free.

The [funding source](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-fundShopWallet.spp) contains the transfer:

```spp
quantum update transferWalletFunds(Buyer, SettlementAccount, WalletFundingAgreement) {
    settlementAccount.balance -> buyer.wallet : walletFundingAgreement.amount;
}
```

The arrow reads “from the source balance, to the wallet, this amount”. Both sides change in one step. Never split this pair into two unrelated remote calls, one that debits and one that credits. If the second call failed, the system would show a debit with no credit, and the single act of funding would be lost.

## Query Facts First, Check Real Bounds at Settlement

The scenario from the same file:

```spp
checkBuyerCredential; checkFundingAmount; prepareWalletFunding;
parallel { findBuyer; findSettlementAccount; }
identify(buyer); identify(settlementAccount);
transaction {
    transferWalletFunds bounds {
        settlementAccount.balance: [null, null];
        buyer.wallet: [0, null];
    };
}
```

Read it top to bottom:

1. `checkBuyerCredential` and `checkFundingAmount` check the input. The second one rejects an amount of zero or less.
2. `prepareWalletFunding` fills in the agreement: which buyer, which source.
3. `findBuyer` and `findSettlementAccount` load both parties. Each lookup has its inputs ready and neither needs the other's result, so they may run at the same time (`parallel`).
4. `identify(...)` stops the scenario with a rejection if either party was not found.
5. Inside the `transaction`, the transfer runs with **bounds**.

A bound is the allowed range of a balance after the transfer, written `[lowest, highest]`, with `null` meaning “no limit”. `buyer.wallet: [0, null]` means the wallet may never end below zero. `settlementAccount.balance: [null, null]` means the source has no limit. The compiler requires a bound on every balance that is debited, even an unlimited one, so that “no limit” is a written decision and not an omission.

Why check at settlement and not just after the query? Because time passes between the two. Another payment or refund can change the wallet after `findBuyer` read it. The bound is checked against the balance at the moment of the transfer, so a stale read cannot cause an overdraft. If a role has its own limit, such as a maximum wallet size, query the limit first and pass it to the quantum call as a bound.

## Stock Receipt Uses the Same Structure

Receiving ten units decreases `StockSupply.balance` by ten and increases `StockLine.available` by ten. Units are not money, but the shape is the same: a source, a destination, a quantity and bounds.

The [receipt scenario](../../demos/petstore/src/main/spp/petshop/catalogue/petshop-scene-receiveShopStock.spp) checks the goods and the quantity, prepares the stock line and supply, loads both in parallel and calls `receiveInventory`. The shop declares only the signature of `receiveInventory`; the transfer itself lives in the [inventory domain](../../demos/petstore/src/main/spp/inventory/inventory.spp), which owns stock:

```spp
quantum update receiveInventory(StockLine, StockSupply, StockReceiptAgreement) {
    stockSupply.balance -> stockLine.available : stockReceiptAgreement.quantity;
}
```

No database address or network protocol appears in the business call. APP and PHY decide where the inventory domain runs.

Funding and stock receipt look alike, but they are kept as two services with two names. They move different units and have different eligibility rules. A generic “move anything” service would hide that difference from reviewers.

## Record a Baseline You Can Check

|Fact|After Opening|After Funding and Receipt|
|---|---:|---:|
|Buyer wallet|0|500|
|Settlement source|0|−500|
|Available / reserved / sold|0 / 0 / 0|10 / 0 / 0|
|Supply source|0|−10|

Each pair sums to zero: wallet plus source, and the four stock figures together. Also test the edges. A negative or zero amount must be rejected. A request for an unknown buyer must not settle anything. Sending the same funding request twice must not credit the wallet twice. A button that blocks double clicks and duplicate filtering in the transport layer help, but they do not replace the business rule that the amount must be positive. Chapter 32 shows the duplicate-guard configuration.


---

<a id="section-35"></a>

# Chapter 30 — Quotation, Ordering, Payment and Shipping

The buyer now has 500 USD in the wallet, and ten units are available. As a VIP, the buyer orders two units at 60 USD each. This chapter follows four stages: quotation, ordering, payment and shipping. Each stage has its own condition for being complete.

## Quotation Produces Candidate Terms

The quotation for this order is:

- subtotal: 2 × 60 = 120;
- VIP discount of 10%: 12;
- after discount: 108, which reaches the free-shipping threshold of 100, so shipping is 0;
- total: 108.

The rule is in the [calculations file](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp). The discount and shipping part reads:

```spp
    shopOrder.discount = 0;
    if (buyer.tier == MemberTier.VIP) {
        shopOrder.discount = (shopOrder.subtotal * 0.1).roundHalfUp(2);
    }
    shopOrder.shipping = 8;
    if (shopOrder.subtotal - shopOrder.discount >= 100) {
        shopOrder.shipping = 0;
    }
    shopOrder.total = (shopOrder.subtotal - shopOrder.discount + shopOrder.shipping).roundHalfUp(2);
```

A quotation is a **candidate**. It is computed from the prices, quantities and tier that were just queried, and nothing is stored or settled yet. Each order line keeps the name, quantity, unit price and amount. The order keeps the discount, shipping and total. The price of a product is an ordinary descriptive fact, not a quantum property: it is never transferred, so it does not need conservation.

If the shop changes the price tomorrow, existing orders keep the old price. The business requires the agreed terms to be kept. The APP snapshot setting (Chapter 32) is how the system saves and reads them.

## Ordering Links the Terms to a Stock Reservation

The [order scenario](../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp) runs in four phases. Each phase needs the results of the one before:

1. Prepare the product selection. Load the buyer and the catalog at the same time.
2. Find the buyer's cart, check it and calculate the quotation.
3. Work out which stock lines the order needs, load them, and check that enough is available. Prepare the changes to the order and the cart.
4. Inside one transaction, save the order lines, the order, the cart and the receipt, and reserve the stock.

The two lookups in phase 1 do not depend on each other, so they run in parallel. The stock lookup in phase 3 cannot join them. It needs to know which goods are in the order, and that is only known after the quotation in phase 2.

The reservation moves two units from available to reserved. The stock figures become 8 / 2 / 0 (available / reserved / sold). The supply source stays at −10, and the four figures still sum to zero.

The check in phase 3 reads availability before the transaction. That check gives a clear rejection message, but it cannot stop a competing order that arrives a moment later. This is why the reservation also carries bounds: `stockLines.available: [0, null]` makes the transfer fail if available stock would fall below zero at the moment it runs.

Inside the transaction, the compiler orders the work by what each step needs. Quantum transfers can run first, because nothing they use is produced by the saves. `preparePurchaseReceipt` is a calculation inside the transaction. It runs before `insertReceipt`, which saves its result. So not every statement in a transaction runs at once: a save waits for the calculation that prepares its data. The built-in saves never compute anything themselves.

## Payment States the Amount and the Parties

Payment works from the saved order. It does not reread the cart and it does not recompute the discount. It checks that this buyer owns the order and that the order can be paid, prepares the amount of 108 and the receipt, then transfers and saves. The checks are:

```spp
atomic check checkPaymentEligibility(Buyer, ShopOrder) {
    require(shopOrder.status == OrderStatus.UNPAID, RejectionCode.ORDER_NOT_PAYABLE);
    require(buyer.wallet >= shopOrder.total, RejectionCode.INSUFFICIENT_FUNDS);
}
```

The second `require` gives the buyer a clear “insufficient funds” message. The bound on the wallet at settlement still protects against a payment that changed the wallet in between.

The settlement part of the [payment scenario](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp):

```spp
transaction {
    transaction REQUIRED {
        payOrderFunds bounds {
            buyer.wallet: [0, null]; merchant.cash: [0, null];
        };
    }
    updateShopOrder;
    insertReceipt(paymentAgreement.receipt);
}
```

The wallet goes from 500 to 392, and the merchant receives 108. The quantum update moves the money with conservation. The ordinary updates save the paid status and the receipt. All their inputs are ready before the transaction starts, so with a suitable configuration the two saves can run in parallel.

The inner `transaction REQUIRED` does not start a separate commit. `REQUIRED` means “join the transaction that is already open”. The funds and the saves therefore belong to one logical transaction. Whether that becomes one physical database commit, or a sequence of phases with recovery, is decided by APP and PHY. If wallets and orders are in two different databases, the SPP text alone does not make them share one database transaction. Chapter 32 shows both deployments.

## Shipping Moves Another Inventory Pair

The [shipping scenario](../../demos/petstore/src/main/spp/petshop/fulfillment/petshop-scene-shipShopOrder.spp) loads the buyer and the order, works out the stock lines, checks that the order is paid and that two units are reserved, then prepares the shipment agreement and receipt.

The transfer moves two units from reserved to sold. The stock figures become 8 / 0 / 2. Ordinary saves store the shipping status, the tracking number and the receipt.

Payment and shipping both use conservation, but for different things. Payment conserves money between wallet and merchant. Shipping conserves units between reserved and sold. Each has its own completion condition.

## Check Each Stage

|Stage|Wallet|Merchant Change|Available / Reserved / Sold|Ordinary Facts|
|---|---:|---:|---|---|
|Ordered|500|0|8 / 2 / 0|Lines, total 108, unpaid|
|Paid|392|+108|8 / 2 / 0|Paid status, receipt|
|Shipped|392|+108|8 / 0 / 2|Shipping status, tracking, receipt|

These are the expected results for the illustrative numbers. Running the demo and comparing is what proves them. One case needs care: if the payment request times out, the result is **unknown**. The page must not show it as failed or as successful. APP first confirms what really happened to the transfer and the saves. The next chapter separates this kind of technical recovery from new business activities such as refunds.


---

<a id="section-36"></a>

# Chapter 31 — Cancellation, Returns, Reservations and Failure Handling

This chapter covers what happens after, or instead of, a normal purchase. Two very different things can look alike here:

- **Cancellation and return are new business activities.** The buyer asks for something, the shop decides, and the result is recorded with its own contract and receipt.
- **Automatic recovery is technical.** It undoes an activity that failed while it was running, so that the failed attempt leaves no partial effect (Chapter 21).

Keeping these apart is the main lesson of the chapter.

## Start from the Facts Already Established

The rows below are alternatives. Each one starts from a different state of the same kind of order; they are not steps of one order.

|Starting Point|Activity|Money|Inventory|
|---|---|---|---|
|Ordered, unpaid|Cancel the unpaid order|None|Two reserved units become available|
|Paid, not shipped|Cancel the paid order|Refund 108|Two reserved units become available|
|Delivered, return allowed|Request a return|None|None; the request and reason are recorded|
|Request meets the approval rules|Approve the return|Refund the agreed amount|The returned sold units become available|

A [return request](../../demos/petstore/src/main/spp/petshop/returns/petshop-scene-requestShopReturn.spp) needs the buyer, the original order and the request. The [approval](../../demos/petstore/src/main/spp/petshop/returns/petshop-scene-approveShopReturn.spp) also moves funds and stock. Some shops refund only after the goods arrive back at the warehouse. Such a policy needs that fact (“goods received”) and its own eligibility check. The demo's rules are an example, not a universal policy.

Always use the confirmed amounts and quantities of the original order. Never restore an old snapshot of the wallet or the stock. Other business may have happened since, and a snapshot would erase it.

## Business Refund Versus Automatic Undo

Compare two situations with the same 108 USD payment.

**Situation 1: the payment succeeded, and the buyer cancels the next day.** This is a refund. It is new business. It needs its own eligibility rule (for example, “not yet shipped”), its own contract (`PaidCancellationAgreement`) and its own receipt. The refund amount is computed by a calculation, here the order total, and then moved back by a quantum update with the arrow reversed: `merchant.cash -> buyer.wallet`.

**Situation 2: the payment failed while it was running.** Say the wallet was debited, but saving the order then failed. Nothing was agreed, so nothing needs a business decision. The runtime reverses the transfers that had already run and the wallet returns to its previous value plus any later changes. The developer writes no reverse service for this; the system derives it from the recorded transfer.

For ordinary (non-quantum) saves, Part IV, Chapter 21, describes undo that protects later versions of a record. Be careful about what is implemented today. Simple save logic is not proof that every deployment can already undo ordinary saves automatically and safely. The compensation capability must exist in the configured backend.

Suppose the funds settle in the quantum store, but the order save in another database fails. APP then recovers the phases that had already committed. Only when recovery is fully confirmed may the result be reported as reversed. If recovery is only partial, the state remains “pending recovery”. SPP code never asks a remote system for results or retries database calls itself; that is the job of APP and the runtime.

## Reservation Deliberately Keeps the Request

The [reservation scenario](../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp) has two transactions on purpose:

1. The first saves the reservation request and its number. From now on the buyer can look it up.
2. The second reserves the stock and confirms the reservation.

The second transaction can fail when other buyers take the stock first. The saved request survives that failure, so the buyer can still see “your reservation number R-17 was rejected: insufficient stock” instead of an error page.

Example: ten units are available and the buyer asks for eleven. The quantum bound on `available` rejects the transfer. The runtime rolls back the second transaction. Once the rollback is confirmed, the scenario records the rejection and keeps the reservation number for later queries.

The second transaction and its failure handler:

```spp
transaction {
    reserveRequestedInventory bounds {
        stockLines.available: [0, null];
        stockLines.reserved: [0, null];
    };
    confirmPetReservation; updatePetReservationAgreement;
} fail {
    if (ResultInfo.failure.recoveryStatus == "ROLLED_BACK" ||
        ResultInfo.failure.recoveryStatus == "REVERSED") {
        findStockLine; identify(stockLines);
        rejectPetReservation;
        transaction { updatePetReservationAgreement; }
    }
}
```

`fail { ... }` runs when the transaction fails. `ResultInfo` is a participant the runtime fills in for every scenario run. It describes this execution, including `failure.recoveryStatus`, which says what the runtime did about the failure. The handler acts only when the status is `ROLLED_BACK` (nothing was committed) or `REVERSED` (committed transfers were reversed). In both cases it is certain that no stock is held.

The handler then reads the stock again and picks a reason. The [model and calculation](../../demos/petstore/src/main/spp/petshop/reservation/petshop-35-reservation.spp) define the choice:

```spp
atomic calculate rejectPetReservation(StockLine[], PetReservationAgreement) {
    petReservationAgreement.status = ReservationStatus.REJECTED;
    petReservationAgreement.rejectionReason = ReservationRejectionReason.RESERVATION_NOT_COMPLETED;
    for (StockLine item : stockLines) {
        if (item.goods.sku == petReservationAgreement.goods.sku
            && item.available < petReservationAgreement.quantity) {
            petReservationAgreement.rejectionReason = ReservationRejectionReason.INSUFFICIENT_STOCK;
        }
    }
}
```

If current stock is too low, the reason is “insufficient stock”. Otherwise the reservation failed for another reason, for example a competing reservation that is not finished yet, and the reason is the more general “reservation not completed”. The business code never catches a database exception. It handles an accepted request after the runtime has confirmed the recovery.

## Three Different Failure Paths

|Situation|Facts|Handling|
|---|---|---|
|Invalid quantity (for example, zero)|Nothing settled|A check rejects it before the stock transaction|
|Reservation fails; recovery confirmed|Request kept, reservation undone|`fail` saves the business rejection and the reason|
|Reservation or recovery outcome unknown|Resource changes not confirmed|APP confirms and recovers; no rejection is recorded yet|

Only failures with a definite, meaningful outcome reach business handling. A timeout is not the same as “insufficient stock”. It must not cause `fail` to reject the request, and it must never cause `fail` to reserve again. The `recoveryStatus` guard in the handler prevents both mistakes.

If saving the rejection also fails, do not pretend it was saved. Keep the evidence and let confirmation continue. Two different things are being recorded: `ResultInfo` describes this one execution, while the stored status and reason describe the reservation request itself.

## Test Completion by Injecting Faults

Test three faults on purpose:

- **Insufficient stock.** Check the stock figures, the request status and the reason.
- **An ordinary save fails after the quantum transfer.** Check the same three things, and that the transfer was reversed.
- **Unknown outcome.** Check that recovery records exist and that the reservation was not attempted a second time.

See the [failure evidence](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/reservation-failure-handling.md). Tests in a single local database (LOCAL mode) do not prove every recovery path across real domains and processes. The next chapter checks the resources and the evidence together.


---

<a id="section-37"></a>

# Chapter 32 — Technical Configuration, Deployment and Integrated Verification

Chapters 29–31 described the business. This chapter checks it against the technical side: the APP and PHY configuration, the two deployments of the demo, and the stored results. It also marks clearly which technical capabilities exist in the demo today and which are only proposed.

## Put the Layers Together

|Layer|Payment Content|Files|
|---|---|---|
|SPP|Eligibility, amount, transfer, order and receipt|Scenario, models, calculations and checks|
|APP|Storage mapping, duplicate guards, bindings, transactions and environments|petshop.app|
|PHY|Database, quantum storage, routing, timeouts and adapters|petshop.phy|

Each group of people reviews its own layer. Business experts review the parties, the amount, the eligibility rules and the failure handling. Developers review storage and calls. Operators review resources. AI tools can help each group. Nobody needs to read all the generated Java and drivers to understand payment. Runtime tests are still needed to prove that the configured guarantees hold.

The snippets below come from the [APP](../../demos/petstore/src/main/spp/petshop/petshop.app) and [PHY](../../demos/petstore/src/main/spp/petshop/petshop.phy) files.

## Keep Agreed Facts Through Mapping

Chapter 28 required an order line to keep the name and price the buyer agreed to. This is the APP table mapping for order lines:

```app
table SHOP_ORDER_LINES(OrderLine) {
    primarykey(OrderLine.lineNumber);
    auto OrderLine.lineNumber prefix "ORDER-LINE";
    foreignkey(OrderLine.goods) references Goods;
    snapshot(OrderLine.name, OrderLine.unitPrice);
}
```

Line by line: `primarykey` names the key column; `auto ... prefix` generates line numbers that start with `ORDER-LINE`; `foreignkey` links the line to its goods; `snapshot` stores the name and unit price in the line's own row. The goods table, by contrast, maps the name with `current(Goods.name)`, which always reads the live value.

To test it: save an order, then change the product's name and selling price, then read both the goods and the old order. The goods show the new values; the old order still shows the old name and price. This one test checks the mapping rules of Part III and the ownership rules of Part IV together.

## Protect Against Repeated Requests

A payment request can arrive twice. The buyer may click twice, or a network client may resend a request after a timeout even though the first one succeeded. Charging twice would be a serious error. The APP file guards against this at two levels.

The global rule keeps a record of every processed request:

```app
requests { idempotency retention 3 days; duplicateWindow 5 seconds; }
```

**Idempotency** means that sending the same request again has no further effect: the caller receives the original result. Here the record of each request is kept for three days. The `duplicateWindow` of five seconds catches the same request repeated quickly, such as a double click.

The payment entry adds a business identity for duplicates:

```app
duplicate key(Buyer.membershipNumber, ShopOrder.orderNumber)
    facts(ShopOrder.orderNumber) payShopOrder;
```

This says: two `payShopOrder` requests with the same membership number and order number are the same payment. PHY stores the records with `config requestIdempotencyAdapter = "jdbc";`, that is, in a database, so they survive a restart.

The guard does not replace the business rules. `checkPaymentEligibility` still rejects an order that is already paid.

What to verify:

- Repeated clicks produce one payment, not two.
- A remote client that resends the same request with the same content receives the original result.
- A request with the same identity but different content (for example another amount) is rejected as a conflict.

Calls inside one process (LOCAL calls) do not pass through remote request registration, so they cannot replace tests of the remote path. The [protocol reference](../references/app-call-idempotency-and-duplicate-guard.md) gives the details. Also check that the records are in a durable data source and survive a restart. When the three-day retention ends, an old request whose outcome is still unknown must not suddenly be treated as a new payment. Unresolved recovery needs its own explicit handling.

## Compare Single-Process and Split Deployment

The demo has two environments, both built from the same SPP.

The **develop** environment runs all four domains in one process:

```app
transactions {
    mode: LOCAL;
    resource: shopRecordsResource;
    ordinaryUpdates: PARALLEL;
}
```

`mode: LOCAL` means one local database transaction covers ordinary records and quantum balances. `ordinaryUpdates: PARALLEL` lets independent saves whose inputs are ready run at the same time. Steps whose inputs are not ready still wait, as the scenario's order requires.

The **testing** environment splits the system. Customer and product each run in their own process; inventory and shop share a third. Ordinary records and quantum balances are in separate databases. PHY supplies the network routes and timeouts. APP chooses one unified quantum store and the recovery method for ordinary records.

The domains are the same in both environments; only the paths and resources change. This has a consequence for failures. In develop, a failed save rolls back everything in the one database. In testing, a LOCAL rollback no longer covers both stores. If the quantum transfer commits first and an ordinary save then fails, the system must confirm each phase and recover. The answer is not to relax the consistency rules.

Appendix F holds the evidence for web flows, restarts with conservation checks and failures. These recorded runs cover specific paths. They are not a proof against every fault and they are not a performance benchmark.

## Query Performance: Proposed Methods, Not Yet in This Example

Part V, Chapter 24, describes two ways to make reads cheaper. Neither is implemented as a general feature in this example; this section shows how they would apply.

- **Caching.** Browsing goods could cache names, descriptions and other display facts, because they change rarely.
- **Reading only what is used.** The compiler knows which fields each step reads. A quotation needs only price and eligibility facts; a product list needs only display facts. Loading the complete object graph for each is waste.

Order pages are a concrete case. The order list needs the number, status and total of each order. The order detail page also needs the lines. Measure on-demand reads and the response sizes for each page separately. Never save a partly loaded object as if it were complete: the fields that were not loaded would be overwritten with defaults.

To build either method properly you need cache keys, invalidation, permission checks and a rule for saving objects with unloaded fields. Fewer queries in the scenario text is not enough.

Caches can also show wallet balances and stock levels on screen, but they never replace the bounds at payment or reservation time. A page that says “2 in stock” cannot promise that a purchase of two will succeed.

## Logging Through Technical Services

Logging is already implemented in the example, without a single logging call in SPP. The [technical APP file](../../demos/petstore/src/main/spp/petshop/technical-services.app) declares a technical service and attaches it to the shop's services:

```app
technical services {
    invocationTrace;
}

intercept services {
    before: invocationTrace;
    after: invocationTrace;
    failure: invocationTrace;
}
```

The [technical PHY file](../../demos/petstore/src/main/spp/petshop/technical-services.phy) supplies a generic Java logger for `invocationTrace`. It is called before each service, after it returns and when it fails.

Business reviewers look at payment, status and rejection reasons. Technical reviewers look at these events. Note one detail: a reservation whose `fail` handler recorded a rejection returns normally, so the log shows an `after` event even though the reservation failed as business. The logs record which service ran and how it ended, not the customer's or the order's contents.

Part V, Chapter 27, shows how to add custom Java metrics, alerts and controls through APP and PHY in the same way. Query caches and output masking need data adapters, not just interceptors. See the [technical example](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/technical-services.md).

## Security and Governance: Work Still Needed for Production

The testing environment protects calls between domains with a shared token. That is not a complete system for authentication, authorization and data protection. A production deployment would add:

|Capability|Where|What to Verify|
|---|---|---|
|Authentication and access control|Web pages and domain entry points|The caller is trusted; one buyer cannot act as another|
|Encryption and masking|Network transfer, addresses, logs and output|No sensitive data reaches unauthorized readers|
|Content fingerprints|Request registration|A changed request under the same identity is detected|
|Tracing and metrics|Queries, settlement, saves and recovery|Delays can be located; the result of each phase is known|
|Throttling, isolation and circuit breakers|Browse and update entry points; remote resources|Faults stay contained, while accepted updates are still confirmed|

These are design tasks, not a claim that they all exist. A content fingerprint and an ownership check do not authenticate the caller (Part V, Chapter 25).

Some features may degrade under load, such as recommendations or images. Payment may not: after a timeout it must never falsely report success or rejection. To find out what happened, correlate the original request, the transfer journal, the ordinary saves and the recovery records. SPP code does not catch network errors itself.

## Produce an Integrated Record

Bring everything together in one test record:

1. Check the number tables of Chapters 29 and 30.
2. Run the cancellation, return and reservation branches of Chapter 31.
3. Verify states, receipts, conservation sums, duplicate requests, stale versions, insufficient stock and unknown outcomes.

If you compare performance, keep the comparison narrow. For example, compare serial with parallel independent queries, with the same business and the same resources. Record time per request, how much the branches overlapped, throughput, errors and resource use. Compare caching or field selection separately, and only once they are implemented. Appendix C describes the method.

Record the source version, the APP strategy, the PHY resources and what the tests covered. The practice is complete when three things hold together: the business is correct, the configuration is honored, and the deployed results can be confirmed.


---

<a id="section-38"></a>

# Part VII — Advanced Cases and Architectural Methods

This part moves from the Petstore to harder material.

- Chapter 33 applies the method to bank deposits, where repayment allocation, interest and reversal make the rules complex.
- Chapter 34 explains how to migrate an existing system, first object-oriented code and then legacy languages such as COBOL.
- Chapter 35 separates three questions: what role-oriented modeling can express, what this service architecture is designed for, and what the current language implements. A hash table shows how simple concepts compose into a complex algorithm. The chapter ends with a review checklist.
- Chapters 36–38 report conversions of three public systems: AWS CardDemo, IBM GENAPP and, partially, S++ Exchange (rebuilt from the open-source OPEX exchange).
- Chapter 39 checks the project's claims against scenarios from those cases.

Together, the cases give reusable methods for identifying participants and behavior, assigning ownership and collecting execution evidence.


---

<a id="section-39"></a>

# Chapter 33 — Bank Deposits, Repayment Allocation and Reversal

The Petstore showed the method on a simple shop. The bank deposit case tests it on harder rules: who may deposit (admission), who must approve (authorization), how a deposit pays off debts (repayment allocation), interest, accounting entries and reversal.

This chapter uses the repository's [bank deposit case study](../../demos/bank-deposit/README.md). All business logic is written in SPP, APP and PHY; the tools generate the production Java code. The tests only prepare inputs, call the generated services, check the outcomes and inject technical faults. The business rules and the demo configuration come from different sources, and the case does not claim to cover every policy of the original bank system.

## Facts That Look Alike but Mean Different Things

Many facts take part in a deposit: accounts, debts, product policies, the business date, authorization evidence, funding sources, processing plans and original transactions. Several of them are amounts:

- the **account balance**: money the customer has;
- the **interest-bearing amount**: the part of the balance that earns interest;
- **interest owed** and **principal owed**: what the customer owes the bank on an overdraft;
- **overdraft exposure**: how much credit the bank has extended.

They are all numbers in the same currency, but they answer different questions. Putting them into one field would make the rules impossible to check.

Different layers of the bank can also have different rules for the same amount. The front office may refuse a cash deposit of zero. The core calculation may still need to handle a zero amount on its repayment path. A rule in one layer is not a reason to delete a path in another. Service contracts must keep these differences between callers.

The case is organized into capability folders: accounts, eligibility, calculations, fees, accruals, postings, deposits and reversals. Each scenario has its own file and calls its queries, checks, calculations and updates directly. No single umbrella scenario hides all the steps. The [source guide](../../demos/bank-deposit/docs/language-tour.md) lists the capabilities.

## Repayment Allocation and Where the Money Actually Goes

When a customer with an overdraft deposits cash, the deposit first pays off what the customer owes. Calculations split the deposit into explicit components: how much pays overdraft interest, how much pays collection interest (interest charged on overdue amounts), how much pays overdraft principal, and how much is left to add to the customer's interest-bearing balance. The scenario then applies the account changes and the accounting entries (postings). Eligibility and authorization checks are visible in the scenario; APP and PHY connect the queries and the storage.

The transfers are in one quantum update, `settleCashDeposit`:

```spp
quantum update settleCashDeposit(
    DepositAccount,
    CashSettlementAccount,
    InterestIncomeAccount,
    CollectionInterestIncomeAccount,
    CashDepositAgreement
) {
    if (cashDepositAgreement.interestBaseDelta >= 0) {
        cashSettlementAccount.balance -> depositAccount.interestBase : cashDepositAgreement.interestBaseDelta;
    } else {
        depositAccount.interestBase -> cashSettlementAccount.balance : -cashDepositAgreement.interestBaseDelta;
    }
    cashSettlementAccount.balance -> depositAccount.overdraftInterest : cashDepositAgreement.interestPaid;
    cashSettlementAccount.balance -> depositAccount.collectionInterest : cashDepositAgreement.collectionPaid;
    cashSettlementAccount.balance -> depositAccount.overdraftPrincipal : cashDepositAgreement.principalPaid;
}
```

The amounts owed are stored as negative quantum balances on the customer's account: an overdraft interest debt of 10 is `overdraftInterest = −10`. Paying it is a transfer from the cash settlement account into that position, which brings it back towards zero. The scenario's bounds make sure a payment never overshoots: `depositAccount.overdraftInterest: [null, 0]` means the debt position may never rise above zero, so the bank can never end up owing the customer through a debt field.

Take a cash deposit of 100 US dollars by a customer who owes 10 US dollars of overdraft interest. The calculation assigns 10 to interest and 90 to the interest-bearing balance. The transfers give:

```text
Cash settlement account          −100
Customer interest-bearing balance  +90
Customer overdraft interest owed   +10   (from −10 to 0: the debt is paid)
Total movement                       0
```

The cash arrived, and every unit of it went somewhere visible: 90 to the customer's balance and 10 to paying off the debt. Nothing was created or lost, and the debt is not counted twice, because paying the debt is the transfer itself.

Recognising the 10 as the bank's interest income is a separate accounting step. This transfer does not do it. The deposit contract records the amounts paid and the internal accounts involved, and the postings provide the accounting evidence for the income.

Components need enough precision. If interest is computed to three decimal places by the agreed business formula, the database columns must not silently cut it to two. Any rounding must be a written business rule. Demo parameters must also be kept apart from rules traced to original sources.

## Prepare with Queries and Calculations, Then Settle in the Transaction

The [cash-deposit scenario](../../demos/bank-deposit/src/main/spp/bankdeposit/deposit/bankdeposit-scene-depositCash.spp) first loads, in parallel, the customer account, its eligibility, the internal counterparty accounts and the accrual facts. It then checks ownership, eligibility and authorization, and calculates fees, repayment components, postings and accruals. Updates that must succeed or fail together are placed inside one explicit `transaction`.

Opening an account creates only zero balances; a cash deposit creates real movements. The cash settlement account and the bank's internal accounts that the contract refers to must also be opened before the first deposit.

Inside the transaction, quantum settlement comes first. Further calculations then prepare accrual and processing facts for the ordinary saves, which store the account details, the deposit contract and the postings. These calculations depend on each other, and the serial order of the scenario keeps those dependencies. Ordinary saves that may run in parallel still wait for the facts they need. The scenario states the complete business boundary; APP and PHY implement it on the real resources.

## Authorization Checks and Resuming After Approval

A large deposit may need a supervisor's approval. “Pending authorization” is a business outcome, not a technical error. The current case checks eligibility and decides whether authorization is required. It does not yet store pending requests, choose which domain handles authorization, or resume a request in another process.

A complete resumption flow would work like this: when the approval arrives, read the account again, check eligibility again (it may have changed while waiting), then run the deposit against the current facts. The existing checks are not yet that complete workflow. The case's [known issues](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/known-issues-latest.md) record this gap.

## Reversal Driven by the Original Transaction

A reversal cancels an earlier deposit, for example one entered by mistake. The [cash-reversal scenario](../../demos/bank-deposit/src/main/spp/bankdeposit/reversal/bankdeposit-scene-reverseCash.spp) loads the original contract, the postings it produced and the current account facts. It checks who owned the original, which internal accounts the original contract recorded, whether reversal is allowed, and the posting evidence. It then derives the reverse movements from the components that were actually settled. If policies or the loan status changed since, the original amount must not be allocated again under the new rules.

Example: 100 US dollars is deposited, and later another 5 US dollars arrives. Reversing the first deposit must keep the later 5. It must not reset the account to its old snapshot. In the same way, the original contract records the fee and the internal accounts. The reversal uses those, not today's rates or today's account routing.

The contract keeps a snapshot of the postings that were settled. Before reversing, the system compares the actual postings with that snapshot. If an account, an amount or a record has been damaged, the reversal is rejected with a clear reason. Totals that happen to balance are not enough to proceed. Reversals on a later business day, accruals and current eligibility have their own checks and calculations.

A separate [read-only reversal preview](../../demos/bank-deposit/src/main/spp/bankdeposit/reversal/bankdeposit-scene-previewCashReversal.spp) runs the same queries, checks and candidate calculations, but settles and stores nothing. It may show eight candidate posting lines; no accounting fact has changed. The real reversal checks the current facts again.

## The Same Failure Under Two Deployments

The case runs in two environments, as the Petstore does (Chapter 32).

In **develop**, all updates share one local database transaction. If saving the reversal postings fails, the quantum and ordinary changes roll back together. The original deposit stays unreversed, and the reversal can be retried once the outcome is confirmed.

In **testing**, quantum balances and ordinary records are in separate stores. The ordinary saves are run as a **Saga**: a sequence of separately committed steps, where a failure is handled by undoing the steps already done. After quantum settlement, some ordinary steps may already have committed. If a later posting save fails, the runtime can reverse the quantum funds, but ordinary facts that were already committed may remain. The case reports this honestly as `RECOVERY_REQUIRED` with `handled=false`. Getting the money back is not proof that the whole business activity was undone.

This is the implementation boundary discussed in Part IV, Chapter 21. The architecture allows automatic, version-guarded undo of ordinary updates, but not every repository and deployment supports it yet. The case's `fail` block saves a failure-disposition record. It records “this transaction moved no money” only after the system confirms `ROLLED_BACK` or `REVERSED`. A reconciliation record cannot replace real recovery.

The disposition record keeps the contract and the system failure information as they were at that moment. Later queries must still show the original cause, phase and recovery status, not current balances or links that changed since. If saving this record also fails, the original failure and the real recovery state must still be available.

## From Web Operations to Verification Evidence

The [Chinese-language deposit workbench](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/web-workbench.md) supports opening accounts, cash deposits, reversal previews, real reversals and accounting queries. The page only submits participants and shows results; it does not compute fees or repayment allocation itself. When the connection is lost, the page shows the outcome as unconfirmed. It does not resend the update automatically, and it does not present the entered balances or candidate postings as settled facts.

Verification covers real JDBC storage, rule test vectors, failures in both environments, concurrent contention, duplicate requests, restarts of independent processes and browser flows. See the [latest verification record](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/latest-refactoring-verification.md) and Appendix F for configurations, batches and limits. Three items remain open and are documented in the [completion audit](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/bank-deposit/docs/completion-audit.md): Saga recovery of ordinary saves, complete authorization resumption, and automatic resolution of unknown settlement outcomes.

Complex business becomes manageable when rules, facts, processing plans, settlement and recovery are each written down separately and then connected through scenarios. The existing evidence supports the paths it tested. Running the original COBOL program and results confirmed by a bank are stronger, separate levels of evidence. Test counts alone cannot prove business equivalence.


---

<a id="section-40"></a>

# Chapter 34 — Migrating an Existing System: Object-Oriented and Legacy Code

Do not migrate a whole system at once. Migrate one complete activity at a time, one you can verify, and start from the result it promises. The first half of this chapter applies this to an object-oriented system, such as a Java application. The second half applies it to legacy-language systems such as COBOL, which have no classes to start from.

## Choose a Business Line You Can Verify

Pick an activity with clear inputs, durable results and known failure rules, such as wallet funding or order payment. Collect the cases the old system already handles: the normal case, rejections, duplicate requests and two requests competing for the same balance. These cases become your acceptance tests. The existing databases and interfaces can stay in place as technical infrastructure.

Each migration unit needs a definition of “done”. If you move only the discount formula but the old system still settles the payment, you have migrated a calculation, not the payment. Say so in your progress reports.

## Find the Roles Hidden in the Classes

Read the requirements and follow the calls. A `User` class is usually several roles at once: the buyer of an order, the payer of a payment, the owner of an address, the recipient of a shipment. A `Product` class may be both catalog goods and an inventory item. For each scenario, list which role it needs, which entity plays it, which facts are borrowed from the player and which facts the role owns.

DTO fields are clues, not ready-made roles. A `PaymentDTO` may carry an order ID, a version number and a user ID. Ask of each field: what is it used for, who owns it, and how long does it live? Business facts go into roles and contracts. Technical keys and row versions go into APP.

## Make Hidden Cooperation Visible

In an object-oriented service, one method often does many things in an order that only the code shows. Here is a typical Java payment method:

```java
@Transactional
public Receipt pay(String userId, String orderId) {
    User user = userRepo.findById(userId).orElseThrow();
    Order order = orderRepo.findById(orderId).orElseThrow();
    if (!order.getUserId().equals(userId)) throw new NotFound();
    if (order.getStatus() != UNPAID) throw new NotPayable();
    if (user.getWallet().compareTo(order.getTotal()) < 0) throw new InsufficientFunds();
    user.setWallet(user.getWallet().subtract(order.getTotal()));
    merchant.setCash(merchant.getCash().add(order.getTotal()));
    order.setStatus(PAID);
    return receiptRepo.save(new Receipt(order));
}
```

It works, but every responsibility is mixed into one body: lookups, ownership, eligibility, the amount, the money movement and the saves. The wallet update is a read-then-write, so two concurrent payments could both pass the funds check.

To migrate it, separate these responsibilities into atomic services, then let a scenario state the order. The Petstore payment from Chapter 30 is the result:

```spp
atomic check checkPaymentEligibility(Buyer, ShopOrder) {
    require(shopOrder.status == OrderStatus.UNPAID, RejectionCode.ORDER_NOT_PAYABLE);
    require(buyer.wallet >= shopOrder.total, RejectionCode.INSUFFICIENT_FUNDS);
}
```

```spp
atomic calculate preparePayment(ShopOrder, PaymentAgreement) {
    paymentAgreement.paymentAmount = shopOrder.total;
    shopOrder.status = OrderStatus.PAID;
}
```

```spp
quantum update payOrderFunds(Buyer, Merchant, PaymentAgreement) {
    buyer.wallet -> merchant.cash : paymentAgreement.paymentAmount;
}
```

The lookups become `findBuyer` and `findShopOrder`, which every entity has. The ownership check becomes `checkOrderOwner`. The two `set` calls on balances become one transfer with a bound (`buyer.wallet: [0, null]`), which is checked when the transfer runs, so the race is gone. The scenario then lists these steps in order, and a reviewer can read the whole activity in one short file.

Migrate pure calculations first, such as pricing or interest. Compare old and new on the same inputs. Then migrate facts and identities, and finally settlement. Use expected results from an independent source or from history. If you copy the same formula into both systems, they will agree even when the formula is wrong, so agreement proves nothing.

## Control the Deployment

At first, run the new services next to adapters for the old system, in the same deployment. This limits how many things change at once: models, protocols and resources. Split the deployment later, when capacity or team ownership requires it.

Data migration needs its own design. Roles, detail records and snapshots may be shaped differently from the old tables. Decoding old records correctly does not prove that identity and ownership are correct. During the transition, decide for each fact which system is the one that writes it. Two systems writing the same fact at the same time will conflict.

## Legacy-Language Systems

COBOL, RPG and C systems have no class model to start from. The method above is applied per program instead, with the original system as the answer key. A few terms first: an **oracle** is a trusted way to compute the correct answer, here the original program itself; a **differential test (difftest)** runs the original and the new code on the same inputs and compares the outputs.

1. **Oracle.** Run the pinned original version. Our conversion toolkit converts COBOL/CICS programs into executable Java for this purpose. Where it cannot yet handle a program, the original is compiled with GnuCOBOL, with OCESQL and PostgreSQL for embedded SQL. A C program can be run natively. Stand-ins for missing runtime services, such as a date service or a subset of IMS calls, are called **shims** and are labelled as such in the evidence.
2. **Fragments.** Tools that read the program's syntax tree (AST) split each program into paragraphs and sections. For each, they produce a rule card (SPEC) and an S++ skeleton. The lead engineer designs the interface first: participants, roles and contracts.
3. **Drafting.** A specialised AI model drafts the S++ for each fragment. Whole programs are never drafted in one piece.
4. **Gates.** First the compiler must accept the draft. Then the difftest runs the original and the generated S++ service on the same inputs and compares, byte by byte: output records, file or table contents after the run, communication areas, exit status and abend class (the category of an abnormal end).
5. **Review.** The lead corrects drafts and classifies every remaining difference as intentional, converter defect, approved, or environment limit. Defects in the original source are kept unless a decision says otherwise, because the goal is the same behavior.
6. **Hand-over.** Accepted difftest cases are exported as `.spptest` suites. The delivered S++ can then be tested without the old system.

Migration adapters, such as record codecs and file and screen boundaries, are counted as scaffolding. They are counted separately from both the legacy source and the S++ business code. Chapters 36 and 37 apply this route to two public COBOL samples. At the time of writing, no RPG or C case is published.

## Advance with Evidence

Keep versions, examples, durable outcomes and fault tests for every step. Report progress at the right level. “It generates” is less than “it calculates correctly locally”, which is less than “it settles real balances”, which is less than “it recovers across processes”.

The migration of an activity is complete when its acceptance conditions hold: the model is clear, the behavior is correct, the resources are configured and recovery works in operation. Only then do the new boundaries become maintainable system structure.


---

<a id="section-41"></a>

# Chapter 35 — Architecture Review: Modeling Method, Scope and Limits

This chapter separates three questions that are often mixed up. What can role-oriented modeling express? What kind of systems is this service architecture designed for? What does the current S++ implementation actually guarantee? It ends with a checklist for reviewing a design.

## Modeling Method and Architectural Approach Are Two Levels

“Role-oriented service architecture” contains two levels: role orientation is a modeling method; service architecture is an approach to organizing a system. For comparison, a service architecture based on object modeling may be called “object-oriented service architecture.” These names let us discuss modeling expressiveness separately from architectural scope. Object orientation can also support other architectures.

The service architecture in this book targets commercial business services. Purchasing, payment, reservations and shipping have explicit participating identities, processing rules and completion criteria, making them suitable for roles, services and scenarios. S++ delegates common queries, updates, conserved settlement and technical integration to tools, allowing business developers to express an activity with few declarations. This brevity comes from recurring domain structures and tool support; complex rules still need to be specified.

Fluid simulation, celestial mechanics and numerical solvers may instead focus on equations, discretization and error. Organizing those problems entirely as commercial services is usually inconvenient. A few business declarations cannot be expected to replace numerical algorithms. Task submission, resource allocation and result delivery in a scientific-computing system can use service architecture, while its solvers use expressions appropriate to their own domain.

When asking whether the architecture can meet requirements of arbitrary complexity, first distinguish a modeling method, a domain architecture and the capabilities already supported by the current language and tools. These are three separate questions.

## Simple Concepts Can Also Build Complex Role Models

Object orientation starts with entities: many stateful objects receive actions, and their interactions describe a complete process. Role orientation starts with behavior: many activities identify their participating roles, and compositions of behavior describe a complete process. A scenario can be understood here as behavior in the broad sense, organizing several behaviors toward a larger objective.

Both approaches express state, change and composition; their starting points differ. Role orientation does not remove entities or data structures. It understands them through the behaviors in which they participate. A complex process can be decomposed into subbehaviors, and participants into simpler structures. Modeling can continue as long as each level has explicit state, rules and composition relationships.

A chess game, for example, can begin with board and piece objects that provide move methods. Alternatively, it can begin with moving behavior and identify the player, selected piece and board as participating roles, then organize alternating moves, position evaluation and game termination. The board still holds the position and pieces still have locations; behavior becomes the organizing thread.

Role-oriented modeling is therefore not inherently limited to commercial activities. For processes describable by state and computable rules, both approaches can extend through composition. Expressing a process, expressing it concisely and executing it efficiently are different questions. Appendix A8–A9 gives a constructive argument and its conditions.

## Comparing the Starting Points with a Hash Table

A hash table shows why simple foundational concepts can compose into complex structures and algorithms.

Object orientation typically begins with a hash-table object. It holds a sparse storage table and offers `put(key, value)` and `get(key)` methods. The methods calculate positions, handle collisions, save records and find them. We first see what a hash table is and what it can do.

Role orientation can begin with “hash storage” behavior and identify three participating roles: a key used for lookup, a value to store and a sparse table providing storage. A particular string or identifier can play the key, a record the value, and a concrete structure the sparse table. The behavior explains their cooperation:

```text
Hash storage (key, value, sparse table)
1. Calculate a candidate position from the key and table capacity.
2. Check whether that position already contains the same key.
3. If so, replace its associated value.
4. If another key occupies it, continue under the collision policy.
5. At an available position, save the key and value.
```

This is a modeling illustration, not executable current SPP syntax. Collision handling could use open addressing. Resizing can introduce behaviors for allocating a new table, migrating records and switching storage. Complexity remains, carried by explicit cooperating behaviors.

“Hash lookup” takes a key and sparse table, follows the same hashing and collision rules, and returns the found value or a not-found result. Storage and lookup must share these rules, or a successfully stored value might never be found.

For example, with capacity eight, let an integer key's initial position be its remainder on division by eight. Key 10 first checks position 2; key 18 also checks position 2. If key 10 occupies that position, a policy that searches forward for a free slot stores key 18 at position 3. Looking up 18 must likewise start at 2, compare the key and continue to 3. Object methods and role behaviors can both express this process.

Key and value are algorithmic participating roles here. They need not be declared as SPP business Roles, nor must every probe become a remote service. This example concerns role orientation as a foundational modeling method. Part III's business roles, atomic services and scenarios are its domain-specific constraints and applications in commercial service systems.

## Reusing Object Implementations for Complex Algorithms

If needed, a general-purpose language could be built around role orientation, providing further expressions for data structures, algorithm composition and execution. Current S++ focuses on commercial business services. Demonstrating the modeling method does not require reimplementing every general computing facility.

Object orientation has already produced extensive data structures and algorithms. Role modeling can reuse these achievements: the business layer states required capabilities and results, APP declares bindings or adapters, and PHY supplies Java implementations and runtime resources. A complex Java object can internally use hash tables, graphs or numerical algorithms while exposing a clear capability contract.

For example, a delivery quotation may calculate distance from prepared locations and a route network. The business layer explains how distance affects pricing; a technical adapter can reuse Java route-search code. Another search algorithm can replace it without changing quotation rules if input, distance meaning and accuracy remain satisfied. Membership discounts, delivery eligibility and who bears the fee remain in SPP.

This integration needs the appropriate calculation or data-adapter interface. The `before`, `after` and `failure` interceptors in Part V receive invocation metadata only. They cannot replace route calculations or rewrite business participants. This discussion identifies the architectural location of complex implementation bindings in APP; actual binding forms depend on the interfaces provided by the implementation.

Complex requirements can thus be divided between explicit business models and reusable technical implementations. Their complexity does not require algorithms, data structures and deployment details all to enter the business language. Review whether responsibilities are clear, composition complete and each layer fulfills its contract.

## A Review Checklist

The rest of this chapter turns the book into questions a reviewer can ask of any S++ design.

### Review Model Meaning

- Does each role say who plays it, which behavior it takes part in and which facts it owns?
- Does each contract name the activity, the parties and the agreed terms?
- Does each field have one owner and a stated purpose? Business identifiers (an order number a customer sees) belong in SPP; technical identity (row keys, versions) belongs in APP.

Two patterns usually signal a modeling mistake. A **list-wrapper role** is a role that exists only to hold a list, such as `Role OrderList { ShopOrder[] orders; }` with no meaning of its own; usually the scenario should take `ShopOrder[]` directly. A **generic-return contract** is one contract such as `Contract Result { String code; String message; String payload; }` shared by every service; it hides what each activity actually produces. Also look for the same fact stored twice and maintained independently, for example a customer address copied into the order and the invoice with no rule for which one wins. Give such a fact one owner, or state explicitly that the copy is a snapshot.

### Review Composition

- Does each service have one clear duty?
- Can you see, in each scenario, what each step waits for and when the activity is complete?
- Before a `parallel` block: are all inputs ready, do the branches write the same facts, and what happens when one branch fails?
- Before a `transaction`: which resources does it cover?
- After phased execution in separate stores: who recovers a phase that failed?

Reviewers should also be able to explain four rules with concrete effects:

1. A failing check ends the block it is in. It rolls back the transaction only when that block is the transaction block itself. For example, in `transaction { checkLimit; payOrderFunds; }` a failing `checkLimit` rolls the transaction back. Inside `transaction { serial { checkLimit; } payOrderFunds; }` the failure only leaves the `serial` block, and the payment still runs.
2. `transaction REQUIRED` joins the outer transaction; it is not a separate commit.
3. Running two domains in one process does not merge them into one domain.
4. A remote call that failed does not prove that nothing happened on the other side; the outcome may be unknown.

### Review Benefits and Costs

Roles and declarations take mixed-in technical logic out of the business code. The cost moves elsewhere: mapping, metadata and execution plans are now in tools and the runtime. The team must maintain them and understand the generated output.

A simple business function, such as a form that saves one record, may not justify the extra layers. Explicit contracts pay off when several parties cooperate, when rules are complex, when value must be conserved, and when the same business runs in several environments. Decide by the real needs of the team and the system.

### Review Evidence Levels

Each kind of evidence proves something different:

|Evidence|What It Shows|
|---|---|
|The source parses|The text is valid S++|
|It compiles|The generated artifacts passed the compiler's checks|
|Tests run|The tested paths behave as expected|
|Fault and restart tests pass|The specific recovery conditions tested work|
|A benchmark ran|Throughput for a stated workload on stated hardware|

Keep these levels apart. One successful build does not prove reliability. Record the known limits with each version, so that promises match what is actually delivered.

## Keep the Architecture Explainable

Trace each activity through its identities, behavior, contract, ownership and result. When something fails, you should be able to say which phase did not finish. When something changes, you should know who is responsible. When something is slow, you should be able to find the critical path.

This book connects participants and behavior through roles and services into scenarios, and then through APP and PHY into running systems. The same connection guides review and evolution over the life of the system.


---

<a id="section-42"></a>

# Chapter 36 — Case Study: AWS CardDemo (COBOL, CICS, VSAM, Db2)

AWS CardDemo is a public COBOL sample of credit-card processing (Apache-2.0). It applies the legacy-language route of Chapter 34 to batch jobs, CICS online flows and Db2 programs. The public material is in the repository's [CardDemo directory](../../demos/carddemo/README.md) and its [report](../../demos/carddemo/REPORT.md).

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

|Evidence|Result|
|---|---|
|Differential cases, 44 programs|3,558 cases, 0 differences|
|Native `.spptest` suites exported from the archived runs|146 files, 4,404 tests, all pass|
|Case IDs with a complete native projection|3,467 of 3,558 (13 partial, 78 none)|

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
        billPaymentPlan.amount = billPaymentAccount.balance % amountModulus;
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

<a id="section-43"></a>

# Chapter 37 — Case Study: IBM GENAPP (COBOL, CICS, Db2 Insurance)

GENAPP is IBM's public CICS sample of a general insurance application: customers and Motor, House, Endowment and Commercial policies, stored in Db2 with VSAM copies. It is licensed under EPL-2.0, so the converted S++ files carry IBM's notice and the same licence. This case uses our conversion toolkit as the oracle, where CardDemo (Chapter 36) mostly used GnuCOBOL. The mainframe terms are explained at the start of Chapter 36.

## Source System and Scale

The upstream [cics-genapp](https://github.com/cicsdev/cics-genapp) is pinned at commit `f6f3f4b2`. It has 31 COBOL programs with 8,982 physical lines, 500 `EXEC CICS` and 56 `EXEC SQL` statements, 13 copybooks (417 lines), 29 JCL members and one BMS map. The Db2 JCL defines 8 tables and 9 indexes. All 31 programs are covered: customer add, inquiry and update; policy add, inquiry, update and delete for Motor, House and Endowment; add, inquiry and delete for Commercial; five front-end transactions that run without a screen (headless); statistics, setup and diagnostic-queue programs.

## Approach

The route of Chapter 34 was applied per program: rule card, S++ skeleton, AI model draft, correction by the lead engineer, and the difftest gate. This case is a pilot with a narrower split than CardDemo: S++ holds the business decisions, such as which return code an operation gives and whether its changes are applied, and the storage stays outside S++. A Java adapter, generated APP services and an H2 database perform the COMMAREA encoding, Db2 access and VSAM record operations. The adapter and test harness (1,763 lines) are migration scaffolding, counted on neither side below.

## Verification

The oracle is the pinned COBOL converted to Java by our toolkit and run against its own H2 database. The oracle must follow COBOL rules, not the converter's, so its defects matter. Converter defects found on the way, such as a ten-digit number overflowing a nine-digit binary receiving field, were patched and recorded, so the oracle follows COBOL semantics rather than the converter's. Each operation compares the complete 32,500-byte COMMAREA, the abend code, seven business tables and two VSAM mirror tables; front-end transactions also compare response fields and the control queue.

|Evidence|Result|
|---|---|
|Independent cases across 20 entry programs|714, 0 differences|
|Lifecycles (Motor, House, Endowment, Commercial), 8 steps each (for example add, inquire, update, delete), each step using the keys generated by earlier steps|32 operations, 0 differences|
|Total|746 operations, 0 differences|

Compatibility behaviour is preserved and recorded. For example, when the House or Endowment add fails, the original writes its error text into the Motor field, so the House reply carries an empty message; and a Motor update with a stale revision (an out-of-date version number) keeps the Db2 row while the VSAM copy is still rewritten. Such behavior is kept on purpose, because callers of the original may depend on it. CICS screens, production Db2 concurrency and the external CICS named counters that generate keys are outside the pilot. Native `.spptest` suites have not yet been generated for this case.

## What the S++ Looks Like

The policy insert program LGAPDB01 has 595 COBOL lines, including the SQL for four policy types. Its S++ file has 27 lines; the decision is:

```spp
atomic calculate decideLGAPDB01(StoreFacts, StoreDecision) {
    storeDecision.returnCode = ReturnCode.OK;
    storeDecision.applyChanges = false;
    if (storeFacts.requestKind != RequestKind.MOTOR && storeFacts.requestKind != RequestKind.HOUSE &&
        storeFacts.requestKind != RequestKind.ENDOWMENT && storeFacts.requestKind != RequestKind.COMMERCIAL) {
        storeDecision.returnCode = ReturnCode.UNSUPPORTED;
    } else if ((storeFacts.requestKind == RequestKind.MOTOR && storeFacts.areaLength < MotorLength) ||
               /* the same length check for House, Endowment and Commercial */) {
        storeDecision.returnCode = ReturnCode.SHORT_AREA;
    } else if (storeFacts.sql == StoreResult.FOREIGN_KEY) {
        storeDecision.returnCode = ReturnCode.MISSING_CUSTOMER;
    } else if (storeFacts.sql != StoreResult.SUCCESS) {
        storeDecision.returnCode = ReturnCode.SQL_ERROR;
    } else {
        storeDecision.applyChanges = true;
    }
}
```

The scenario that exposes it is read-only: `readonly Scenario policyInsertResult(StoreFacts, StoreDecision) { decideLGAPDB01; }`. The adapter performs the SQL and passes its outcome in as the enum `StoreResult`. The rule therefore reads as insurance logic (“customer missing”, “request too short”) rather than as handling of numeric SQLCODE values.

## Size and Structure

|Side|Physical lines|
|---|---:|
|COBOL, 31 programs (whole files, including branches and terminal control outside the pilot)|8,982|
|S++ business code, one file per program|850|
|Shared S++|73|
|APP declarations, front-end locale resources, counter and statistics configuration, counted separately|7, 58, 77|

Because storage is still performed by the migration adapter, this ratio compares decision logic with whole programs; it is less like-for-like than CardDemo, where much of the persistence is declared in APP.


---

<a id="section-44"></a>

# Chapter 38 — Case Study: S++ Exchange, Rebuilt from the Open-Source OPEX Exchange (Kotlin, Partial Conversion)

S++ Exchange is rebuilt in S++ from the open-source OPEX exchange, a spot exchange written in Kotlin (MIT, (c) 2021 OPEX). Unlike the two COBOL cases, its conversion is **partial**: release 26.12 "Altair" (December 9, 2026) translates 373 of the 401 business REST endpoints. This chapter reports the verified part, the order-book model the conversion produced, and measurements of the generated matching service. The public demo is in the repository's [exchange directory](../../demos/opex-exchange/README.md).

## Source System and Scope

The upstream [OPEX core](https://github.com/opexdev/core) is pinned at commit `c246a3cf`. Its business modules (API, wallet, accountant, market, profile, chain gateway, price management, matching engine and matching gateway) contain about 59.4k non-test Kotlin lines. Technical modules (authentication gateway, user management, OTP, device management, event log) are replaced by open-source components and are not translated.

Coverage is counted per REST endpoint. The original has 476 REST endpoints; 75 are technical and replaced by open-source components, leaving 401 business endpoints. In release 26.12 (December 9, 2026), 373 of them (93.0%) are verified directly: their business logic was replayed against the pinned original at that endpoint. Counting the REST endpoints, the Kafka handlers and the jobs together, 396 of 424 (93.4%) are verified directly. (The previous status, on December 7, 2026, was 291 of 401, 72.6%.) The mapping from endpoint to checkpoint set is a judgement, not a machine proof.

The verified part is the money path: order placement and cancellation, matching, fees, holds and settlement, deposit, the withdrawal lifecycle and limits, internal transfers, vouchers, currency and gateway configuration, the chain deposit gateway, market data, order and trade history, and profile review; it also covers OTC and swap, wallet reads and statistics, the address book and bank accounts. Not translated: 28 REST endpoints (15 configuration, content and user-level endpoints, 11 support endpoints, 1 support attachment endpoint, and the landing external-rate endpoint). Their handlers proxy to opex-config, opex-support and opex-storage, which are absent from the pinned open-source tree, and the route `/v1/rate/{base}/EXTERNAL` has no backend there either, so there is no behaviour to translate or replay. Because the S++ covers only part of the Kotlin scope, no line ratio is given here.

## Verification

The work was cut into **slices**, each one a functional area such as trading or deposits. Each slice was **replayed** against the pinned OPEX: the same sequence of requests was sent to both systems, and the results were compared at **checkpoints** (a reply, a balance, a stored row). Every difference was either fixed or **classified**, that is, named and explained, for example as a reproduced defect of the original.

|Area (slices)|Comparison|Result|
|---|---|---|
|Trading (1–5)|32 scenarios, 129 commands; 17 stored OPEX traces|28 scenarios exact; 3 differ only in a rejected-order record; 1 reproduces a pinned defect (a zero-priced market buy settles one-sided). All 17 traces reproduced|
|Deposit, withdrawal, wallet configuration, transfers, vouchers (6–7)|126 checkpoints|All exact|
|Accountant (8)|31 checkpoints|27 exact, 4 classified|
|Public and user API (9)|121 checkpoints|All exact; four further live reads reproduce three source defects|
|Price management and wallet valuation (10)|8 comparisons|All exact|
|Profile review and risk boundary (11)|9 comparisons|All exact|
|Blockchain deposit gateway (12)|12 checkpoints|All exact|
|Recovery and full-stack acceptance (13)|Process-halt tests; compact Compose replay of 5 engine steps|Passed; the full Compose comparison against the pinned stack is open|

The table reports each slice at its acceptance. Release 26.12 re-ran every suite on one tree: 82 runs give 2,783 checkpoints, of which 2,728 are exact, 55 are classified departures and none differs unexplained (December 9, 2026; the December 7 run had 1,930 checkpoints in 45 suites). The classified departures are intentional and named, for example where the original crashes or loses information, or where a declared precision limit applies. The full-stack Docker Compose comparison was not part of this run and remains open. Slice acceptance is by feature and checkpoint, not by line coverage; the endpoint count above is the coverage measure.

## Two Books and Reconciliation

Matching was remodelled rather than transcribed line by line. The idea is to treat the market itself as an account. Every new order first completes a conserved transaction of two transfers (two **legs**) with this virtual market account:

- A buyer hands the money to the market, and the market lends the buyer a claim on the goods.
- A seller hands the goods to the market, and the market owes the seller the money.

The market therefore keeps two **books**, as arrays (Chapter 16): **bids** (waiting buy orders) and **asks** (waiting sell orders), each sorted by price. The service that records a buy order looks like this (excerpt):

```spp
quantum update recordBuy(OrderRequest, TraderContract, Position, Settlement, MarketAccount) {
    // find or create the price level, then append the new QueueItem to it and to market.fresh
    pay.balance -> market.cash : request.quantity * request.price;   // money to the market
    item.qty -> item.claim : request.quantity;                       // market lends the goods
}
```

In `recordBuy`, `pay` is the buyer's money position, `market` the market account, and `item` the new entry in the bid book; `item.qty` records the goods the market lent to the order (it falls below zero when the order is recorded), and `item.claim` is what the market owes the order.

Matching is then **reconciliation** of the two books. While the best bid price is at or above the best ask price, a buyer and a seller can trade, and one **round** offsets them. Each round is one uninterruptible transaction, and a new order is always a later transaction. The order that was in the book first sets the trade price. Each **fill** (one trade between one bid and one ask) inside the round is a set of transfers:

```spp
ask.qty -> bid.qty : q;
bid.claim -> bid.receive.balance : q - buyerFee;
bid.claim -> market.baseFee.balance : buyerFee;
ask.claim -> ask.receive.balance : askNotional - feeFromClaim;
ask.claim -> market.quoteFee.balance : feeFromClaim;
if (p < bl.price) { market.cash -> bid.improvement : q * (bl.price - p); }
```

Read the lines in order. The seller's `q` units repay the goods the market lent to the buyer's order. The buyer's claim pays out the goods, minus the buyer's fee, to the buyer's receiving account, and the fee to the market's fee account. The same happens on the seller's side with the money. If the buyer offered more than the trade price `p`, the difference (the **price improvement**) is returned from the market's cash. For every offset pair the net change of `market.cash` is zero.

A cancellation moves the two entry legs back. **Time-in-force** rules, which say how long an order may wait, are part of the same service. A **fill-or-kill** order must be filled completely at once or not at all; if it cannot be, it is reversed before any fill. An **immediate-or-cancel** order takes whatever can be filled now; its unfilled remainder is reversed at the end of the round. The trading core with these services, its checks and its scenarios is one 429-line S++ file.

The model is implemented in S++ Community (formerly Basic) and hosted in QService, the closed S++ Enterprise service that keeps quantum balances and runs quantum services next to them. Its **parity**, meaning that both runtimes give the same results, is checked between the hosted group and Community's local execution of the same S++: 32 cases and 129 checkpoints in four configurations (ring or default collections, binary or Protobuf encoding), and per-command conservation over a 23,266-command workload. The latest revision's replay against the pinned OPEX, with its classified differences, is still being closed.

## Generated Matching Service and Measurements

The order-book services form an APP **push group** (Chapter 22): APP declares that these services run inside QService, next to the balances, instead of in the application process. The APP also chooses how values and collections are stored, with no change to the S++. Decimals become 64-bit or 128-bit integers, and the books become ring buffers:

```app
decimal default (32,14) as long128;
decimal (18,10) as long;
bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
```

Inputs to every measurement below are the business S++ (read-only, not edited for speed), the APP configuration and the compiler, which generates the pushed-down QService services. There is no hand-written QService server code and no S++ Exchange-specific optimisation; the typed push engine is a general runtime used by every S++ program.

**Hardware:** AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU dedicated, one thread per core, JDK 25 (Temurin), Linux; cloud host, results vary by about ±20%. Fully generated code (S++ + APP + compiler), no hand-written server code.

**Workload:** one market, 1 million orders, in memory.

**Order matching (QService, S++ Enterprise).** An exchange order book generated from S++: each order is matched, and every fill and fee is settled as conserved transfers inside the same transaction.

|Order matching|Throughput|Basis|
|---|---|---|
|One market, one matcher thread, GC set as in the [GC deployment advice](https://servpp.com/data/gc-deployment-advice.md)|1.56 million orders/s|measured (median of 5 runs, spread 18%)|
|Same, JVM default G1|880,000 orders/s|measured|
|End to end: remote clients, intake, matching, receipt|about 1.2 million orders/s|measured; six remote clients on a second host, six intake threads in the matcher's L3 cache group|
|2 independent markets in parallel, one matcher thread each|3.2 million orders/s|measured (median of 3 runs); 32-vCPU host|
|4 independent markets in parallel|5.7 million orders/s|measured (median of 3 runs); 32-vCPU host|
|8 independent markets in parallel|11.8 million orders/s|measured (median of 3 runs); 32-vCPU host|

The multi-market rows were measured on AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated in four 8-core cache groups, JDK 25, each market in its own JVM with a 6 GB heap on two dedicated cores, GC as advised (one market on this host: 1.6 million orders/s). Throughput rises as more markets run in parallel.

**Balance transfers (S++ quantum transfers).** The basic conserved operation every S++ ledger is built on: one debit and one credit, applied together or not at all.

|Threads, each on its own accounts|Transfers per second|Basis|
|---|---|---|
|1 thread|about 68 million|measured (median of 3 runs, spread 5%)|
|2 threads|about 117 million|measured (median of 3 runs)|
|4 threads|about 235 million|measured (median of 3 runs)|
|8 threads|about 474 million|measured (median of 3 runs)|
|16 threads|about 908 million|measured (median of 3 runs)|
|32 threads|about 1.69 billion|measured (median of 3 runs, spread 14%)|

Hardware for the transfer table: AWS c8a.8xlarge, AMD EPYC 9R45 (Zen 5), 32 vCPU dedicated, one thread per core in four 8-core cache groups, JDK 25 (Temurin), one JVM. Throughput rises as more threads run in parallel; above 8 threads the run reaches into a second cache group and each added thread gains a little less. S++ Enterprise will add GPU-accelerated matching in the next release.

Known limits, a CPU ladder (estimated, not measured), correctness counts and data files are on the public page <https://servpp.com/performance/>.

## Demo

The public demo uses the official OPEX web client (MIT) as front end and S++ Exchange behind it, on one market between two demo assets. Since 2026-12-06 the public demo runs on the QService-hosted path (memory-mapped request log): it runs the trading core unchanged in an embedded QService host and adds a small S++ demo layer for credit custody: idempotent moves in and out by transfer id, a one-time grant and a net-out limit. After `kill -9` and restart, balances, open orders and order ids are identical. Fills shown in the page history are still kept in adapter memory and are lost on restart.


---

<a id="section-45"></a>

# Chapter 39 — Feature Scenarios: Claims Checked Against the Cases

The S++ project makes several claims about readability, conservation, performance and verifiable conversion. This chapter takes each claim to a concrete scenario in the cases of Chapters 36–38, shows the S++ pattern, and states what the evidence covers and what it does not.

## Scenario 1 — Several Legs, One Quantum Update

**Claim:** all conservation moves of a transaction are submitted as one atomic command; every leg conserves, with no two-phase commit and no cross-service locks.

The CardDemo posting job moves balance, cycle credit, cycle debit and category balance in one `quantum update` (Chapter 36). In S++ Exchange (rebuilt from the open-source OPEX exchange), a fill moves goods, buyer proceeds, buyer fee, seller proceeds, seller fee and possibly a price improvement in one reconcile round (Chapter 38). Neither contains rollback code. Bounds are checked once per command against the starting value plus the net delta of all legs; if any bound fails, no leg is applied (Chapter 20). Atomicity is a property of the command, not of code the developer writes.

Bounds are the allowed ranges written at the call (`bounds { balance: [0, null]; }`), checked when the command runs.

**Covers:** the 76 posting cases of CBTRN02C and the S++ Exchange trading replays. **Does not cover:** distributed transfers across separate QService deployments, which are reported as not yet supported.

## Scenario 2 — A Bound Instead of a Procedural Check

**Claim:** balance-dependent limits are enforced at transfer time, so a read-then-transfer race cannot overdraw; a retry with the same request key returns the first result instead of moving value twice.

The public exchange demo adds a small credit-custody layer (Chapter 38). Its rules have identifiers such as CR002, CR007 and CR009. Rule CR007 says a user may move out at most what that user has moved in, net. The limit is a quantum position, not a computed check:

```spp
Entity CreditLedger short ledger {
    String(64) trader;
    quantum decimal(32,14) allowance;
    TransferReceipt[] receipts ordered by transferId unique;
}
```

A move in transfers from the gateway's `mirror` into `allowance`; a move out transfers back (`ledger.allowance -> gateway.mirror : move.amount;`). The scenario runs a check `checkNetOut` for a named rejection, and the call declares `bounds { ledger.allowance: [0, null]; ... }`. If two moves out pass the check on the same stale value, the bound rejects the one that would make the allowance negative, with `QUANTUM_BOUND_REJECTED`. A receipt keyed by transfer id makes a replay answer "duplicate" (CR002) and a reused id with different content a conflict (CR009).

**Covers:** the rule set exercised through the generated scenarios and the hosted endpoint, on the QService-hosted public demo. **Does not cover:** a load test of concurrent moves out.

## Scenario 3 — A Matching Engine as a Generated Pushdown Service

**Claim:** rules such as matching and fees can execute inside QService next to the data; the published numbers come from generated code; deployment does not change semantics.

The order book is four quantum services in an APP push group. The compiler generates the hosted services from the checked S++; APP chooses decimal representation and ring-backed arrays (Chapters 22, 24). The same S++ executed by S++ Community locally and by the hosted group agrees on 32 cases and 129 checkpoints in four configurations. Generated order matching on one thread measured 1.56 million orders/s (JVM default G1: 880,000) on AWS c8a.2xlarge, AMD EPYC 9R45 (Zen 5), 8 vCPU, JDK 25, a cloud host with about ±20% variation, with no hand-written server code (Chapter 38 gives the table and its hardware line).

The tables, raw files and test counts behind this chapter are published at <https://servpp.com/performance/>.

## Scenario 4 — COBOL Paragraphs Collapse into One Calculate

**Claim:** business rules live in one place, concise enough for reviewers to read line by line; redundancy is a defect.

The CardDemo bill payment flow (572 COBOL lines) becomes 74 S++ lines; its decision chain is one calculate whose branch order is the original check order (Chapter 36). Field-by-field record moves, file-status handling and screen formatting leave the business code. Across the 44 published CardDemo programs, 30,175 COBOL lines and 10,467 copybook lines correspond to 2,527 lines of S++ logic and 1,128 lines of definitions; three listing programs share one 23-line file and two unload utilities one 12-line file. In GENAPP, 8,982 COBOL lines correspond to 850 lines of per-program S++, with storage still in a migration adapter.

**Does not cover:** effort or productivity. Physical lines measure what a reviewer must read, not how long the conversion took; APP/PHY configuration (268 lines in CardDemo) is counted separately.

## Scenario 5 — Reversal as Transfers Back

**Claim:** money is never created or lost; totals are checked at runtime and in every test.

An S++ Exchange cancellation moves the two entry legs back: the remaining goods claim returns to the order, the held money returns from the market to the buyer, and any accumulated price improvement is released. A fill-or-kill order that cannot be filled completely is reversed the same way inside the reconcile round, before any fill. Reversal is therefore ordinary transfers under the same conservation and bounds, not a separate restore path. Technical inverses of settled commands negate the original deltas and keep later changes (Chapter 21).

**Covers:** per-command conservation checks over the 23,266-command workload (both assets, holds and claims recomputed from snapshots), and the cancellation cases of the trading replay.

## Scenario 6 — Crash and Restart

**Claim:** QService's space coordinator writes a log of committed commands (the **flow**) in the background, ships it to a standby coordinator, and recovers from it after a crash. Quantum balances are made durable by replication, not by forcing each transaction to disk (fsync).

S++ Exchange slices 4 and 13 (Chapter 38) stop the writer JVM abruptly after committed trades. On reopening, the live book, order holds, wallet balances and retry markers are compared with the committed flow; a two-market test restores a common checkpoint and continues with cancellations. Slice 5 deletes the derived trade rows and rebuilds them from the reopened flow, comparing every field. In the hosted exchange demo, `kill -9` and restart leave balances, open orders and order ids identical.

**Does not cover:** multi-space replica failure in these cases; the demo runs one space with an interim memory-mapped request log (Chapter 19).

## Scenario 7 — The Old System as the Answer Key

**Claim:** legacy code is converted verifiably, every difference is classified, and the delivery includes an S++ test suite that no longer needs the old system.

CardDemo: 3,558 differential cases, 0 differences, then 4,404 native `.spptest` tests exported from those runs, all passing. GENAPP: 746 operations, 0 differences. Source defects are kept and documented, such as the double-counted last amount in the CardDemo daily report. S++ Exchange shows the classification at work: of 2,783 checkpoints in the 26.12 release, 55 are classified departures and none differs unexplained; rejected-row differences and reproduced source defects are listed, not hidden.

**Does not cover:** proof of equivalence. Fixtures are synthetic and finite, and IMS and real CICS behaviour are outside them.

## Scenario 8 — AI Drafts, Gates Decide, the Lead Reviews

**Claim:** AI-generated code stays short enough for line-by-line review; compiler, difftest and `.spptest` gate it; people review business meaning.

Each CardDemo program record states which parts of the model's draft were kept and what the lead corrected. Some drafts were usable in structure (guard order, branch outcomes); some were rejected, for example drafts that mixed in Java or sample data. No draft reached acceptance without passing the compiler and the difftest gate.

**Does not cover:** a measured share of work done by the model; no such figure is published here.

## Summary

|Scenario|Claim substantiated|Case evidence|
|---|---|---|
|1 Several legs, one quantum update|One atomic command per transaction; all legs conserve|CardDemo CBTRN02C (76 cases); S++ Exchange trading replay|
|2 Bound instead of check|No read-then-transfer race; no double debit on retry|S++ Exchange demo layer CR007, CR002, CR009 (public demo)|
|3 Generated pushdown matching|Rule push-down into QService; fully generated numbers; same semantics on each deployment|S++ Exchange parity 32 cases / 129 checkpoints × 4 configurations; measurements in Chapter 38|
|4 Paragraphs into one calculate|Rules in one reviewable place|CardDemo 2,527 + 1,128 S++ lines for 44 programs; GENAPP 850 lines for 31 programs|
|5 Reversal as transfers back|Money is never created or lost|Per-command conservation over 23,266 commands|
|6 Crash and restart|Asynchronous coordinator flow and recovery|S++ Exchange slices 4, 5, 13; demo `kill -9` restart|
|7 Old system as answer key|Verifiable conversion with a delivered test suite|CardDemo 3,558 / 0 and 4,404 tests; GENAPP 746 / 0|
|8 AI drafts, gates decide|Reviewable AI output|CardDemo per-program draft records|

Claims not listed here, such as QService raw conservation throughput, are outside these cases and need their own benchmark reports.


---

<a id="section-46"></a>

# Appendices

Appendices A–D develop definitions, assumptions, derivations and counterexamples for deeper reading. E provides language/runtime references; F sources and evidence; G is the language quick reference for release 26.12; H covers emit targets, APP keys and implementation bindings; I shows how to move work into APP and write your own implementation classes, with S++ Exchange as the worked example. All equations use plain text.


---

<a id="section-47"></a>

# Appendix A — The Service Model and Formal Derivations

This appendix formalizes the participant–behavior model, composition and the conditions under which equivalence holds.

## A1 Participants and Behavior Jointly Determine an Activity

Account A transfers 100 US dollars to account B. The **participant configuration** p lists who and what takes part: both accounts and the agreement. The **behavior** b defines what happens: the debit, the credit, the bounds and the results. In the first and last lines below, the capital B on the left stands for the business activity; do not confuse it with account B:

```text
B = p × b
p = {source: A, destination: B, agreement: 100 US dollars}
b = complete the agreed transfer
B = the business activity of A transferring 100 US dollars to B
```

p is not a vector of amounts, and b is not a number; × is not arithmetic multiplication. The product says that the activity is made of both parts. Replace account B with account C and you get a different activity. Replace “transfer” with “balance query” and the objective and the results change.

The book sometimes says “if either is missing, the result is zero”. This means that no defined activity exists without its necessary participants and its behavior. A transfer with no payee is not a successful transfer of zero; it is no transfer at all, and it must be rejected. A rejection is different from the number zero.

## A2 Define What Is Compared

State x contains relevant participant facts. For identified A and B:

```text
x = (A balance, B balance)
x₀ = (1000, 200)
Exec(B, x) = (resulting state, result classification, observable records)
```

Success gives (900, 300) and a record connected to this transaction. Rejection preserves (1000, 200) with its reason. Communication failure may temporarily prevent a definite answer and require actual-state lookup.

Business equivalence must specify records. Equal funds with different receipts is weaker than equal original associations and replay results. Service contracts choose observations; proofs cannot silently narrow them.

## A3 Composition of a Complete Service

Here complete service uses the broad traditional meaning, such as order payment: queries, ownership, amount preparation, transfer and records. Addition denotes activity composition:

```text
S = B₁ + B₂ + … + Bₙ = Σ Bᵢ
```

S is whole business and Σ composition. In SPP, services carry individual responsibilities and scenarios organize them. The equation does not require an ordinary service containing all calls. Dependencies, commit boundaries and failures remain part of composition; names alone do not specify execution.

“Transfer + order save” with joint commit differs from fund-first commit and later recovery. Success objectives may match, while failure contracts and guarantees differ.

### Minimum Services and Composition Boundaries

How small can a service be? For quantum services, the smallest unit is one conserved transfer between two quantum properties, such as `origin.cash -> dest.cash : amount;`. Anything smaller, such as a debit on its own, would break conservation. For other services, the smallest unit is one operation of a role, such as pricing one order line. Reading a field, evaluating an expression or assigning a local variable happens inside a service; these steps do not become separate business services.

Distinguish the inputs a service reads from the target it changes. A line calculation reads prepared pricing rules, but its target is the amount of the order line. A transfer reads the amount from a contract, but conservation concerns only the two balances. A service may also handle many units at once, for example a loop over a collection, a reused calculation or several transfers merged into one request. That does not change what the smallest unit is.

## A4 Distribution over Behavior

If b₁ + b₂ means explicitly organized behaviors on the same participants:

```text
p × (b₁ + b₂) = (p × b₁) + (p × b₂)
```

Left names the whole; right expands responsibilities. Equality requires the same bindings, inputs, sequence, boundaries and observations.

For pricing two lines (60, 2) and (20, 3):

```text
Line 1 = 60 × 2 = 120
Line 2 = 20 × 3 = 60
Subtotal = 120 + 60 = 180
```

Expansion into two prices and aggregation preserves 180 because aggregation reads exactly their results. Moving aggregation earlier or changing per-line rounding requires rechecking.

Distribution explains expansion, not commutativity. Aggregation waiting for prices is a counterexample to arbitrary exchange.

## A5 Distribution over Participants Describes Contributions

A contributes −100 and B +100:

```text
δ_A = (−100, 0)
δ_B = (0, +100)
δ = δ_A + δ_B = (−100, +100)
Result = (1000, 200) + (−100, +100) = (900, 300)
(p_A + p_B) × b_transfer = p_A × b_transfer + p_B × b_transfer
```

Each right-hand term is this behavior's effect on its party, not an independent complete transfer. Otherwise the right side transfers twice.

Contributions can be analyzed separately while commit honors the whole. A-only completion (900, 200) violates conservation. Vector addition does not replace a joint-settlement protocol.

Joint eligibility also limits distribution: two jointly qualified applicants need not each qualify alone. Distinguish local contributions from whole-only rules before decomposition.

## A6 Quantum Commutativity

For prepared identities and deltas δ_A and δ_B, when both settle:

```text
A then B: (x + δ_A) + δ_B
B then A: (x + δ_B) + δ_A
```

Addition makes results equal. Both can affect one property: 1000 minus 100 and 200 gives 700 in either order. The basis is fixed-delta commutativity, not disjoint writes. Appendix B0 gives details.

General queries, checks and calculations still need dependency analysis; Appendix B treats them separately. Bound rejection and recovery require execution contracts.

## A7 Testing Business/Technology Separation

Let F be the logical business transformation, G its implementation, and π the mapping from physical records to business facts. Successful semantics require:

```text
π(G(physical input)) = F(π(physical input))
```

A cents column maps 10000 to 100 US dollars. A 10-dollar transfer must move 1000 cents, not ten. The mapping then preserves the formula.

Full contracts also preserve identity, bounds, failure and duplicate handling. Not changing the business objective does not make technical duration or responsibility zero.

## A8 Constructing a Role-Behavior Model from Object Execution

This section concerns the expressiveness of a modeling method. It does not establish that the current SPP compiler supports every general-purpose program, or that either representation is shorter or faster. Complexity here means that structures, rules and execution steps can continue to compose; it does not mean executing an infinite process completely in finite time.

Consider an explicitly defined object model consisting of object states, operations and their composition. Let state x include object identities, relevant fields and execution position, and let a identify an operation and its inputs. One execution step is:

```text
Object model: x --a--> x′
```

The state must include facts that affect later execution. A hash table includes not only key/value records but capacity and collision rules. If resizing affects later positions, the new capacity is part of the state. If the original model permits alternative next steps, as with concurrent scheduling, this notation denotes a transition relation rather than a single function.

Construct a role behavior for each object operation. Its target becomes a participating role; input values become necessary participants or behavior inputs; state changes follow the original rules. An operation involving several objects lets them play their corresponding roles. Method calls, conditional choices and repetition become behavior composition, branches and repetition.

Let E encode object-model states as role-model states and b_a be the constructed behavior. Each step must satisfy:

```text
Original step:      x --a--> x′
Corresponding step: E(x) --b_a--> E(x′)

Business or algorithm observations:
Obs_role(E(x)) = Obs_object(x)
```

Induction then covers every finite execution sequence:

1. E encodes the initial state with equal relevant facts and observations.
2. Suppose the representations correspond after step k. The behavior for operation k+1 was constructed from its original rules, so the resulting state and observations still correspond.
3. After any finite number of steps, the role model therefore continues to express the process already described by the object model.

If an object-based hash insertion encounters a collision at slot 2, checks slot 3 and writes a record, the role model follows the same steps. If the object model resizes and rearranges records first, the role model must include that migration and switch. Encoding only the final key/value set would discard facts that affect subsequent behavior.

The construction assumes the ability to preserve required state, express original operation rules, and provide necessary choice, repetition and composition. These algorithmic facilities need not mean remote services, business transactions or commercial contracts. Imposing SPP's domain constraints on general modeling would change the subject of the argument.

A reverse construction is also possible: objects hold role-model participant state, methods implement behavior, and coordinating objects organize composition. The two modeling starting points can therefore carry the same computable process under these conditions. Clarity and implementation cost remain separate questions.

## A9 Expressiveness, Domain Brevity and Implementation Capability

The preceding argument is conditional and constructive. Without explaining how state, rules and composition are expressed, merely observing that no counterexample has been found is not a universal proof. A counterexample must likewise identify a missing expressive capability, rather than show that one notation is inconvenient.

Simulation of the real world first needs an observation scope. A chess model records rules, positions and outcomes; it need not also record the material of each piece or every molecule's motion. Simulation here means preserving specified observations between models. Changing the modeling starting point does not make infinite-precision continuous facts or noncomputable rules fully manageable by finite computation.

Three questions can now be separated:

|Question|What Must Be Established|What Does Not Follow Automatically|
|---|---|---|
|Can the modeling method express a complex process?|Constructions for state, change and composition, with corresponding observations|The current compiler implements every required capability|
|Can the domain architecture express commercial services concisely?|How roles, services and scenarios reuse recurring domain structures|Every scientific algorithm fits a few business declarations|
|Can current tools execute a requirement?|Syntax, binding interfaces, representation, execution and resources|A valid model alone guarantees performance and reliability|

S++ obtains much of its brevity from common commercial-service capabilities. Once payment participants, amounts and processing relationships are declared, tools provide standard queries, updates, identity maintenance and technical integration. A new route-search algorithm still has its own complexity; existing Java code can implement it without expanding it into many business declarations.

For external calculation reuse, let C denote the business-required result, J the adapter and implementation, and encode/decode the input/output mappings. The contract requires:

```text
decode(J(encode(business input))) = C(business input)
```

The agreement must also cover precision, missing input and failure semantics. A route-search implementation cannot return straight-line distance when road distance is required and still claim equivalence. Missing road data cannot silently produce a zero distance. Approximation needs a contractual error bound; comparison then asks whether the result satisfies that contract, rather than demanding exact numerical equality.

A pure calculation implementation must not hide data queries, persistence or transactional side effects, or the scenario's dependencies and boundaries become incomplete. Required external facts should first be prepared through queries and then passed to calculation. Persistence remains an update organized by the scenario. Reusing general algorithms must not conceal business responsibilities inside technical adapters.

A complex requirement can therefore use roles for business modeling, APP bindings and adapters for existing capabilities, and PHY for implementations and resources. Missing support in a particular binding interface is an implementation gap; it does not prove that the modeling method cannot express the requirement.

Sources: S++ concepts (maintainer reference: `../../../spp/docs/cn/concept.md`), [numeric semantics](../references/numeric-physical-semantics.md) and [participant execution](../references/spp-participant-execution.md). Cross-document issues are tracked outside the manuscript in known issues.


---

<a id="section-48"></a>

# Appendix B — Conditions for Exchange, Reordering and Parallelism

Fixed quantum deltas commute algebraically; general activities require separate independence conditions and settlement guarantees.

## B0 Quantum-Service Commutativity

Let x be a state vector within one business dimension. A and B express prepared δ_A and δ_B. Identities, amounts and units are fixed; intermediate balances do not redefine deltas. If both settle:

```text
F_A(x) = x + δ_A
F_B(x) = x + δ_B
A then B: F_B(F_A(x)) = (x + δ_A) + δ_B
B then A: F_A(F_B(x)) = (x + δ_B) + δ_A
By associativity and commutativity of addition:
(x + δ_A) + δ_B = (x + δ_B) + δ_A
```

Both orders produce the same state even with overlapping coordinates. From 1000, −100 and −200 both give 700. Transfers from A to B and C can be written:

```text
x = (1000, 0, 0)
δ_A = (−100, +100, 0)
δ_B = (−200, 0, +200)
Either final state = (700, 100, 200)
```

Each delta and their joint result conserve. Intermediate states can differ, but settled totals cannot. Using intermediate values to recalculate amounts changes the delta set being compared.

For n changes and any permutation π:

```text
x_final = x + Σ δᵢ = x + δ_π(1) + … + δ_π(n)
```

Every permutation is a finite sequence of adjacent exchanges, each preserving results. This compares the same settled set. Which competing requests settle and how faults avoid lost/duplicate deltas are separate contracts, treated in B7–B9.

## B1 Fact Granularity

View state as a map from fact locations to values:

```text
(buyer A, tier) → VIP
(goods P, price) → 60
(order O, discount) → 12
```

Different objects of one type are different locations; properties of one object may also be distinct. Include actual mapper completion: copying a whole object writes more than one visibly used field.

R_A contains every location possibly read by A, W_A every changed location. Reads in conditions count. Resolve aliases before deciding whether names denote the same fact.

## B2 Assumptions

The following proof assumes:

1. A and B are deterministic, terminating and successful over the input range; rejection and faults are separate.
2. R and W cover every effect, including conditions, mapping and hidden access.
3. Activities use only their read facts and modify only declared writes, with no additional external effects.
4. No third activity changes relevant inputs during comparison.
5. Implementation correctly realizes independent logical writes, with final observation after both finish.

The last excludes corrupting adjacent fields, partial-object reads or undefined memory behavior as substitutes for the logical model.

## B3 Sufficient Independence Conditions

```text
W_A ∩ R_B = ∅   B does not read A's writes
W_B ∩ R_A = ∅   A does not read B's writes
W_A ∩ W_B = ∅   no shared writes
```

∩ denotes intersection and ∅ the empty set. Read sets may overlap; both reading one stable price does not overwrite it.

## B4 Step-by-Step Proof for Successful States

Start with any qualifying x. Let a be the result of A alone and b of B alone.

First, A modifies only W_A, disjoint from R_B. B reads the same facts in a as in x.

Second, B is deterministic, so preceding A does not change B's calculated writes. Symmetrically, preceding B does not change A's writes.

Third, compare each final position:

|Location|A then B|B then A|
|---|---|---|
|In W_A|A's value, not overwritten|The same A value|
|In W_B|The same B value|B's value, not overwritten|
|Outside both|Original x|Original x|

Disjoint writes assign each location exactly one category. Final states are equal. Deterministic outputs from those facts are equal too, completing the proof within assumptions.

## B5 Why Parallel Execution Can Be Considered

Neither activity changes the other's reads, and disjoint writes do not overwrite. Correctly protected interleavings can therefore produce the same final state.

Business must not observe unfinished whole results. Two fields may be updated at different moments, exposing a partial record. Require publication after joining, appropriate isolation or common commit if only complete results are visible.

The proof does not automatically supply thread safety or atomicity. It establishes logical permission; runtime supplies scheduling, writes and publication.

## B6 Counterexample with a Dependency

A sets line amount to 120; B copies current line amount into subtotal. Both initially zero:

```text
A then B: line = 120, subtotal = 120
B then A: line = 120, subtotal = 0
```

A's writes intersect B's reads. Concurrent B may likewise read zero. Independent line calculations can overlap, but summation waits.

## B7 Commutative Mathematics, Lost Implementation Updates

A adds ten and B twenty to 100. Mathematics gives 130 in either order; read-then-write can lose a delta:

|Time|A|B|Balance|
|---|---|---|---:|
|1|Read 100||100|
|2||Read 100|100|
|3|Write 110||110|
|4||Write 120|120|

A's ten is overwritten. Atomic deltas, exclusion or appropriate isolation prevent this only when implemented. Shared writes do not satisfy B3; other safe concurrency needs another proof.

## B8 Bounds Change Accepted Results

From 100 with no overdraft, A debits 80 and B 30:

```text
A first: A succeeds, balance 20; B rejects; final 20.
B first: B succeeds, balance 70; A rejects; final 70.
```

The algebraic total is order-independent, but acceptance and final balance are not. A contract may permit settlement order to arbitrate competition, but cannot claim each request's result is independent of order. These are separate commands. Within one atomic command, bounds apply to each constrained position's aggregate net delta (Chapter 20 and D4).

## B9 Failures and External Observations

A and B write disjoint parties. If A commits then B fails, A remains; if B fails first and stops the scenario, A never occurs. Successful-path exchange does not prove equivalent failure processes.

Joint success needs common commit or recovery. Permitted partial results need explicit states. A parallel fault requires knowing which other branches completed, not merely terminating a waiting thread.

Notifications are observations too. Announcing success after debit but before credit exposes an incomplete promise. Publish after confirmation, with duplication and delivery handling.

## B10 Joining Parallel Validations

Two validations reading stable facts without mutation can return independently. If both must pass:

```text
Continue = A passes AND B passes
```

AND is order-independent. Choosing the first completed rejection makes displayed reasons schedule-dependent. Fixed priority requires collecting and selecting results accordingly. Immediate-stop control must specify scope and effects on other branches.

This defines the contract that is needed. It does not claim that any bare check inside a parallel block already behaves this way. Appendix E lists the current limits.

## B11 Extending to Groups

Build read/write sets and dependency edges for production, conflicts, observation and commit. Apply sufficient independence to unrelated nodes; legal sequences satisfy all prerequisites.

Two legal sequences differing only in independent-node order can be transformed by adjacent independent exchanges. Each preserves successful results. Shared writes, dynamic aliases or external state prevent direct use of this corollary.

## B12 Ordinary Updates with Complete Inputs Commute

Within one transaction's save phase, built-in updates contain no business queries, calculation or checks. Queries/calculations and quantum changes have prepared facts. Any post-settlement calculation/check completes first in serial groups. Let P be complete facts to save; Uᵢ persists its part Pᵢ.

Writes do not depend on another save's result. Different services save different locations; if they overlap, both save the same already fixed P value.

|Location k|Final Value in Either Order|
|---|---|
|Only A saves|P_A(k)|
|Only B saves|P_B(k)|
|Both save|P_A(k) = P_B(k) = P(k)|
|Neither saves|Original value|

Thus:

```text
U_B(U_A(x; P); P) = U_A(U_B(x; P); P)
```

Adjacent exchange extends to any number, allowing concurrent saves after quantum work followed by a join. Physical implementation still must share transaction context, protect writes and honor common commit or recovery.

Prepared order status, amount and receipt can save independently. Receipt calculations based on settlement must complete first; this proof exchanges ready saves, not calculation with saving.

Built-in updates prevent hidden business access/calls. Serial groups enforce preparation. Complete input and consistent save relations support the proof. Three cases are outside this proof and remain open implementation questions: an insert and a delete of the same identity in one transaction, saves that must follow foreign-key order, and the physical concurrency control of the database.

Different transactions can have different P and still require version/conflict protection. Intra-boundary exchange does not prove arbitrary cross-transaction overwrite commutativity.

## B13 Why Quantum Work Can Move Earlier

For quantum Q and ordinary U within one boundary:

1. The scenario prepares Q's identity, deltas and bounds; U does not complete or change them.
2. U saves facts, does not produce Q's business calculations and does not modify quantum properties.
3. Q's fixed deltas satisfy B0.
4. Q completes settlement facts; required further calculations/checks run in serial groups before U under B12.

Q therefore has no business need to await U. Delaying saves does not affect Q's inputs. Saves may need Q results, so dependency points from quantum results to saving. The compiler can concentrate Q first.

```text
Prepare scenario inputs
          ↓
Q: concentrated quantum execution, unordered or merged
          ↓
Complete settlement facts
          ↓
Serial group: further calculations/checks as needed
          ↓
U: concurrent ordinary saves
          ↓
Join and complete under the transaction contract
```

Commutativity explains Q's internal order, complete-input saving U's internal order, and one-way dependency cross-category scheduling. Quantum-first planning retains explicit settlement-calculation-validation-save dependencies.

Reordering stays within one boundary, without merging independent transactions or turning physical phases into atomic commit. LOCAL can commit common resources together; backends that commit in phases keep their own protocols. Which backends implement quantum-first planning today is tracked in the project's known issues, not in this book.

Sources: [participant execution](../references/spp-participant-execution.md), [transactions/storage](../references/transaction-storage-v1.md) and scenario composition design (maintainer reference: `../../scenario/docs/Composit.docx`).


---

<a id="section-49"></a>

# Appendix C — Performance Models and Experimental Methods

The following hypothetical examples derive latency, capacity and completion models; they are not measured Petstore results.

## C1 Cost of One Call

Along its actual path:

```text
lᵢ = cᵢ + eᵢ + qᵢ + tᵢ + dᵢ
```

|Symbol|Meaning|
|---|---|
|cᵢ|Transfer and round-trip cost|
|eᵢ|Encoding, decoding and adaptation|
|qᵢ|Queueing for service, connections and resources|
|tᵢ|Net business work and resource access|
|dᵢ|Uncounted transaction setup, coordination and commit|

Do not double-count. If server duration includes commit, decompose it or use whole lᵢ without another dᵢ. Overlapping intervals require path analysis, not simple addition.

## C2 Why Serial Calls Accumulate

If each call begins after the preceding complete return, intervals do not overlap:

```text
T_serial = h + Σ lᵢ + u
```

h prepares common input; u is shared postprocessing/commit. Do not recount branch transactions already in dᵢ.

With equal c and d, omitting other costs:

```text
T_fine_serial = Σ(c + d + tᵢ) = n(c + d) + Σ tᵢ
T_one_call = c + d + Σ tᵢ
Difference = (n − 1)(c + d)
```

The difference comes from repeated boundaries. It assumes comparable work/results and genuinely mergeable communication and commits. Independent business phases cannot be merged just to lower a formula.

## C3 Independent Parallel Branches

With simultaneous starts, ready inputs, no mutual waits and no extra contention, completion is the last branch finish:

```text
T_parallel = h + max(l₁, l₂, …, lₙ) + j + u
Savings = Σ lᵢ − max(lᵢ) − j
Net gain requires: j < Σ lᵢ − max(lᵢ)
```

j is additional scheduling/join overhead. Two 1-ms tasks with 3-ms overhead take 2 ms serially but 4 ms in parallel. Small work may not justify it.

## C4 One Communication and One Commit

If one entry carries independent internal work, resources suffice and actual common commit exists:

```text
T_combined_parallel = c + d + max(tᵢ) + j
```

This reduces boundaries and overlaps work. Remote branches still have their own communication, and phased quantum/ordinary commits retain phase costs. SPP syntax alone cannot remove them.

## C5 A Complete Numeric Example

Let h = 5 ms, l₁ = 40, l₂ = 70, j = 3 and u = 10:

```text
T_serial = 5 + 40 + 70 + 10 = 125 ms
T_parallel = 5 + max(40, 70) + 3 + 10 = 88 ms
Savings = 37 ms
Speedup = 125 / 88 ≈ 1.42
```

If contention increases l₂ to 110:

```text
T_parallel_contended = 5 + 110 + 3 + 10 = 128 ms
```

It becomes slower than original serial execution. Measure actual branch times rather than retaining unchanged-duration assumptions.

## C6 Dependency Graphs and Critical Paths

For an acyclic graph with duration t(v), unlimited resources and no scheduling overhead:

```text
E(v) = t(v)                         if v has no predecessors
E(v) = t(v) + max{E(p)}              for predecessors p
T_ideal = max{E(v)}                 over terminal nodes
```

A node waits for every predecessor; the latest determines its start. Computing E topologically gives the longest dependency path.

Queries of 40 and 70, quotation of ten and settlement of twenty yield:

```text
E_buyer = 40
E_goods = 70
E_quote = max(40, 70) + 10 = 80
E_settlement = 80 + 20 = 100
```

Scheduling, queues and retries add or change durations. Improving the 40-ms branch cannot shorten the critical 70-ms branch.

## C7 Lower Bounds with Finite Resources

For homogeneous resource work W and k equivalent slots:

```text
T ≥ max(CP, W/k)
```

Critical-path activities cannot overlap, requiring CP. Over interval T, k slots perform at most k×T work, which must reach W.

Do not treat all network waits as CPU work or database connections as CPU slots. Model heterogeneous bottlenecks separately; thread count is not automatically k.

## C8 Latency and Throughput

Parallelism can reduce one request's time while consuming several connections. If database work capacity is fixed and work unchanged, throughput may not rise.

Under stable load and a fixed boundary, average in-flight L, throughput λ and average residence T satisfy L = λ×T. Summing occupied time over a window and averaging by requests/time explains the relationship. It requires stability, not a continually growing queue, and averages rather than high percentiles.

Measure latency, throughput, concurrency and utilization together. One-request improvement does not establish capacity.

## C9 Comparable Experiments

Keep inputs, scale, relationships, eligibility, commit guarantees, protocols and resources equal. Change only the studied factor. After warmup, alternate repeated trials to avoid cache or JIT favoring a fixed order.

Serial/parallel comparison keeps deployment unchanged; local/remote is a separate experiment. Do not simultaneously alter threads, storage, commits and rules and attribute everything to parallelism.

Observe critical paths at low load, then increase concurrency to locate queueing, rejection and saturation. Branch start/end events verify overlap. Artificial delays establish scheduling, not real workload performance.

## C10 Metrics and Reports

Keep request start/end, result, retries and branch associations. Report median and percentiles from sorted durations; nearest-rank p95 is item ceil(0.95×N), with the method stated.

Report success, business rejection, technical failure and timeout separately. Do not discard slow failures and report success averages alone. Define throughput as completed requests or successful business, and distinguish replay from new settlement.

Retain versions, build, resources, workloads, warmup, rounds, correctness, raw data and analysis. Functional regression is not this benchmark.

## C11 Remote Dependencies and Whole-Business Completion

This section asks whether valid business completes within a deadline. Eligibility rejection is not technical unavailability, and per-request completion probability is not time-based availability.

If every remote call must succeed, with Sᵢ its in-deadline success:

```text
P(completion) = P(S₁ ∩ S₂ ∩ … ∩ Sₙ)
```

Only with independence, no retry/alternative/partial-completion policy and equal p:

```text
P(completion) = pⁿ
p = 0.999, n = 20:
pⁿ ≈ 0.980189 ≈ 98.02%
```

For 0 < p < 1, each required call multiplies probability by a factor below one. This proves cost in that model, not universal incompatibility of microservice scalability and availability.

Shared networks, databases and hosts invalidate independence. Use joint probability or measurement instead. Retry, redundancy, isolation, alternatives and recovery change event definitions and structure and require new models.

## C12 What Concurrency, Merging and Local Deployment Change

Serial and parallel require the same intersection if scheduling does not change success conditions. Starting order alone does not remove branch faults. Parallelism mainly reduces time; fixed deadlines may see fewer accumulated-time timeouts, not automatic availability improvement.

Merged requests reduce communication and protocol boundaries. Multiple deltas to one executor can arrive together, reducing request-level failures and confirmation cost. The executor still must apply every change; one entry does not make internal resources infallible.

Local calculation/checks remove separate remote dependencies without changing logical service count. Host and storage still fail, requiring their own statistics. Do not replace pⁿ by p and call it measured improvement.

The book's latency mechanisms are exposed independence, quantum request merging and local small operations. They do not prove SPP fixes remote-dependency availability.

Use C9–C10 with equal guarantees/resources, measuring remote calls, timeouts and failures. Keep slow failures in statistics.

## C13 Property-Use Analysis and Multilevel Caching

### Determining Query Sets

For role R, Uses(R) includes properties read by scenarios, calculations, validations, quantum calls and bound expressions within the compilation scope. Follow calculation calls, mappings and relationships, not merely direct expressions.

Queries also locate and confirm identity and obtain saving baselines:

```text
Fields(R) = Uses(R) ∪ NeededIdentity(R) ∪ NeededBaseline(R)
```

Outputs count as use too. APP and output-protocol dependencies need analyzable implementation or explicit declarations. Without evidence, choose conservative fields rather than treating unrecognized access as absent.

Mapped attributes require source dependency sets: Buyer tier may come from a role and address from a root entity. Preserve identity/mapping/association requirements; on-demand querying is not arbitrarily skipping necessary role relationships.

Correctness requires every property to be completed from its source before use. Unloaded differs from actual null or zero. Pruning must not make defaults business facts or replace stable input participants.

### Partial Queries and Saving

Saving must not overwrite unloaded facts with defaults. Loaded-range metadata, explicit writes or another preservation mechanism can protect them; valid baselines still support versions.

Analysis, reading, mapping and saving jointly implement optimization. Fewer SELECT columns or response fields alone do not prove whole-business equivalence.

### Cache-Hit Conditions

Request caches reduce repeated scenario reads; process caches reuse stable facts across requests. Remote source facts can be locally cached then mapped.

Keys include source domain, identity and isolation conditions, not only type or incomplete numbers. Records state loaded sets. If requested fields F and cached C satisfy F ⊆ C, field coverage qualifies; otherwise fetch missing fields or refresh.

Versions, notifications or expiration offer different freshness guarantees chosen by requirements. Missing identity, technical read failure and expiry differ; old confirmation cannot be reused unconditionally.

Cache speeds retrieval, not actual quantum bounds/conservation. Display balances can be cached, while settlement uses authoritative facts. Protected ordinary transaction reads also need appropriate version, isolation and baseline conditions.

### Gains and Verification

Pruning reduces transfer, reading and mapping but does not guarantee scan time proportional to columns. Cache savings depend on hits, refresh, size and contention.

Keep roles, rules and save results fixed. Record fields, payload, source calls, hits, latency and refresh costs. Test missing dependencies, partial hits, source changes, conflicts and saving unloaded fields to ensure unchanged meaning.

These are methods and correctness conditions. They are not evidence that the current compiler already implements general field pruning or caching.

Sources: S++ concepts (maintainer reference: `../../../spp/docs/cn/concept.md`) and [deployment configuration](../references/deployment-environments-and-physical-defaults.md).


---

<a id="section-50"></a>

# Appendix D — Quantum Services and Conservation Mechanisms

Conservation, command-level bounds, atomic settlement and inverse execution are distinct obligations.

## D1 Changes as Vectors

The minimum quantum service is a pair of properties with equal opposite changes in one dimension. A larger vector can embed that pair or combine several services. State dimension differs from minimum service granularity.

For accounts A, B and C, A transfers 100 to B:

```text
x = (1000, 200, 50)
δ = (−100, +100, 0)
x' = x + δ = (900, 300, 50)
```

Coordinates identify complete participants and properties, not merely “balance.” Units and precision must agree; inventory coordinates are per goods identity.

## D2 Conservation Proof

Define total in one dimension:

```text
Q(x) = Σ xᵢ
Q(x + δ) = Σ(xᵢ + δᵢ) = Σ xᵢ + Σ δᵢ
Σ δᵢ = 0  ⇒  Q(x + δ) = Q(x)
```

Before and after totals are equal exactly when deltas sum to zero. −100 +100 +0 qualifies; debit 100 and credit 99 leave −1. A fee transferred to another account requires that real destination in the model.

This proves the applied complete vector. Crashing after debit before credit can still violate actual conservation, so joint commit is necessary.

## D3 Prove Independent Dimensions Separately

For available, reserved, sold and supply of goods P:

```text
After receipt:       (10, 0, 0, −10)
After reserving 2:    (8, 2, 0, −10)
After shipping 2:     (8, 0, 2, −10)
```

Each sums to zero. Goods Q needs a separate equation; one missing P and extra Q do not prove P correct. Money and item counts cannot be added. Exchange and unit conversion require rates, units, differences and rounding policies.

## D4 Prepared Inputs and Actual Bounds

The caller prepares fixed amount a and postsettlement bounds. Execution uses current x, not an earlier snapshot:

```text
Candidate xᵢ' = xᵢ + Σₖ δₖᵢ
Require Lᵢ ≤ xᵢ' ≤ Uᵢ
```

The sum covers every leg of the same atomic command affecting position i. Check each constrained position once against its net candidate; independent commands retain separate admission decisions. null disables the corresponding side. Participant/contract facts determine limits before invocation; execution handles dynamic balances.

Two debits of 80 may both see 100. After one leaves 20, the other's −60 candidate rejects. Checking and protected writing belong to one mechanism, not a check followed by unprotected write.

## D5 Whole-Group Settlement

Success applies the entire δ; rejection applies none of the group. Partial unfinished state must not be published as success.

A local backend can protect reads, calculate, validate and write in one database transaction. Actual connection, isolation or atomic conditions and transaction capability determine guarantees.

Cross-resource execution needs coordination/recovery. A declared boundary does not coordinate independent connections automatically. Later ordinary failure cannot locally roll back already committed quantum phases.

## D6 Merged Submission and Delta Aggregation

Prepared services have order-independent joint results under B0, so one request can carry several without sequential send-and-wait order. The executor arranges changes and common submission.

A merged request can preserve individual changes, identities, bounds and result associations. If allowed, aggregate by complete identity and dimension:

```text
A → B 100: δ₁ = (−100, +100, 0)
B → C 30:  δ₂ = (0, −30, +30)
Net δ = δ₁ + δ₂ = (−100, +70, +30)
Net sum = 0
```

Zero-sum deltas retain conservation after aggregation. Communication merging differs from netting: one request can retain original details. Per-step and net-value bounds need not agree.

From (0,0), A→B100 and B→A100 in one atomic command net zero, so the net-value lower bounds pass. Submitted as separate commands, the first debit rejects under a zero lower bound. Communication batching must not silently change command boundaries, and passing bounds does not waive other constraints.

With n changes, fixed request overhead h and per-change transmission p:

```text
Separate communication = n × h + n × p
Merged communication = h + n × p
Fixed overhead saved = (n − 1) × h
```

Data still travels. This is not system timing prediction: size, response details, sharding and protocol affect savings. One submitted request may still cause backend cross-resource communication.

Keep duplicate detection, original interpretation and recovery evidence. Net zero does not mean no business occurred. The objective is reduced communication without altered meaning or guarantees.

## D7 Request Identity and Idempotency

Identity binds immutable amounts, endpoints, group and bounds. Successful same-identity retries return original results without reapplying δ; changed facts conflict.

Durable identity/results must relate reliably to actual writes. Crashing between balance and dedupe recording can duplicate credit; recording success first can claim a nonexistent update. Backends must resolve this commit relationship.

## D8 Why Inverse Transactions Preserve Later Changes

Original x, settled δ and later net e give:

```text
Before inverse = x + δ + e
After inverse = x + δ + e − δ = x + e
```

Thus e remains. 100 +50 +20 −50 =120; restoring 100 erases twenty.

The system automatically inverses original records without developer reverse services. It must preserve exact components and identity, additive meaning and deduplication. Assignment or irreversible external effects do not satisfy this proof.

## D9 Inverses Versus Subsequent Business

Failure recovery restores original quantum effects. Original location, inverse constraints, durable results, deduplication and recovery are system duties, with APP technical policy.

Later partial refund, reversal or fees are new business. A partial amount or deducted fee differs from −δ and needs its own eligibility/formula. Original inverse −δ must not be confused with a new δ′.

## D10 Unknown Outcomes and Retry

Disconnection after commit but before response leaves timeout with possibly changed balance. Stable-identity lookup distinguishes confirmed success, rejection, protocol-confirmed nonexecution and unknown.

Unknown does not mean unexecuted. New identity may transfer twice; immediate compensation may reverse something that never occurred. Confirm under protocol or wait for recovery evidence.

## D11 Boundaries and Implementation Coverage

|Relation|Required Actual Guarantee|
|---|---|
|LOCAL|Same JVM, actual database/schema, shared connection/commit resources|
|Non-LOCAL mixed phases|Defined quantum/ordinary order, durable outcomes and recovery|
|REQUIRED|Reuse outer boundary, no independent commit|
|REQUIRES_NEW|Independent resources/propagation and outer-failure handling|
|Unsupported propagation/protocol|Explicit build/deployment rejection, no silent weakening|

Appendices E/F describe example support. Names and passing test counts alone do not prove arbitrary resource combinations.

## D12 Value Uncertainty After Settlement and Observation

At preparation the query sees b; this request settles δ. Let C contain other changes effective before later observation. In the same additive dimension:

```text
b_observed = b + δ + Σ eⱼ    (j ∈ C)
```

Confirming δ without knowing C cannot determine the observed balance from b+δ alone. With b=1000, δ=−100 and another e=−200:

```text
Other request not effective: C = ∅, observed 900
Other request effective: C = {e}, observed 700
```

Both assume this debit settled. Superposition here is epistemic uncertainty after settlement and before observation, not two stored balances or physical probabilities/amplitudes. Confirmation does not identify every concurrent change included in observation.

For a fixed settled set:

```text
(1000 − 100) − 200 = (1000 − 200) − 100 = 700
```

This does not prove every request can settle. From 100, −80 and −30 cannot both satisfy zero lower bound. Order/arbitration can determine rejection. Candidate states pass through bounds; not every algebraic value is legal.

Confirmation answers whether this delta succeeded; observation what the property is then. A preparation query does not freeze later changes and settlement does not fix b+δ. Observations have explicit read semantics and can be followed by new changes.

Lock-read/calculate/overwrite determines a result during protection. Quantum deltas defer dynamic values and bounds to settlement. This distinction does not prove a lock-free backend: short locks, atomic conditions or coordination may still protect delta application and commit. Evidence establishes actual capability.

Sources: [quantum bounds](../references/quantum-call-bounds.md), [transaction/storage](../references/transaction-storage-v1.md), [environments](../references/deployment-environments-and-physical-defaults.md). Unresolved contracts are outside the manuscript in known issues.


---

<a id="section-51"></a>

# Appendix E — Language and Engineering Reference

This appendix is a short reference for the main language concepts, the limits of the example backend, and the commands that build and run the Petstore demo. For exact syntax, see Appendix G. Run all commands from the repository root.

## Concept Reference

|Concept|Responsibility|
|---|---|
|Entity|A thing with its own identity and storage, owned by this domain (for example `Account`)|
|Reference|An entity, role or contract of another domain, read here; the declaration names its source domain|
|Role|The identity a participant takes on in an activity (for example `Buyer`), with the facts that belong to that identity|
|Contract|The facts of one request or agreement: parties, terms and the results the scenario produces|
|take ... as|States that one participant (or several together) can play a role, and how its facts map to the role|
|play ... by|In APP: binds a role to the entity that plays it, possibly in another domain|
|short|Short names of a participant type: `short x, xs` (scalar, array)|
|find... by|Read a participant by key from other participants or a constant|
|mapsame|Inside `take`: map fields with the same name and a compatible type. It must be written; it is not the default|
|takeall|Inside `take`: copy all fields of the player into the role and map them|
|business|`business("...")` on a field that looks technical (such as `orderId`) states its business purpose and removes the `SPP_TECHNICAL_FIELD_NAME` warning|
|query|Loads participants from storage, so that later steps have their facts and `identify` can confirm they exist|
|check|Tests conditions with `require`; never changes any fact|
|calculate|Computes new facts in memory, such as amounts, statuses or receipts; may call other calculations; never reads or writes storage|
|update|Saves prepared facts to storage (insert, update, delete); built in for every entity|
|quantum update|The only place where `->` transfers between quantum balances are written|
|Scenario|The front-end entry point of one complete activity; it orders the atomic services|
|Scenario alias|`readonly Scenario a = b;` gives an atomic service its own front-end entry name; the target is an atomic service, never another scenario|
|`x in {A, B}`|Constant-set membership; `.empty` and `a[cond].length` on filtered collections|
|transaction ... fail|`fail { }` runs business handling after a transaction failed and the runtime has done its technical recovery|
|ResultInfo|A participant the runtime fills in for each scenario run, describing the result and any recovery; scenarios can read it, atomic services cannot take it as a parameter|

A service lists the types of its participants, each type once: `pay(Buyer, ShopOrder)`. The body uses short names, by default the type name starting with a lower-case letter (`buyer`, `shopOrder`). A call without arguments, such as `checkOrderOwner;`, binds each parameter to the caller's participant of the same type, so each type must match exactly one participant. Services have no return values; they change the facts of their participants. A single participant keeps its identity during the scenario, while the contents of a collection can change.

A failing check ends the block that directly contains it. If that block is the `transaction` block, the transaction rolls back. If the check is inside a nested `serial { }`, only the serial block is left and the transaction continues. To roll back from any depth, write `checkXXX, breakTransaction;`. The participant-execution reference defines these rules in detail; not every transaction mode supports every combination.

## Example Backend Coverage

The table lists what the example backend supports today. It does not define new concepts:

|Feature|Conditions|
|---|---|
|LOCAL|All work in one JVM, on one database and schema, sharing connections, so one commit covers everything|
|REQUIRED|Joins the outer transaction; no separate commit|
|REQUIRES_NEW|Supported when the outer and inner transactions use the same kind of local resource; the inner result commits on its own and is handled separately|
|NESTED|Rejected by the example backend|
|Bare check in parallel|What it stops is limited; put the check in a `serial` block or use a guarded call instead|
|`for (X x : xs)`|Runs in collection order; it is not parallelized automatically|
|calculate calls|A calculation may call another calculation, with no cycles and no storage or other technical effects|
|fail|Allowed on outer transactions in serial scenarios; `fail(targetContract)` chooses the contract when there are several; `fail` on nested or parallel transactions is rejected|
|Remote transaction or quantum protocol|Accepted only where real coordination and recovery exist and are tested; otherwise the build rejects it|

The execution, storage and environment references define the exact checks. The principles in the chapters say which combinations make sense; a backend must still implement them.

## Implementation References for Service Categories

|Characteristic|Source or Example|
|---|---|
|Independent concurrent queries followed by fact use|[Ordering](../../demos/petstore/src/main/spp/petshop/order/petshop-scene-placeShopOrder.spp), [payment](../../demos/petstore/src/main/spp/petshop/payment/petshop-scene-payShopOrder.spp)|
|In-place completion and identity|[Query binding](../references/participant-query-binding.md), [execution](../references/spp-participant-execution.md)|
|Built-in query/update; visible scenario rules|[Implicit CRUD](../references/implicit-participant-crud.md)|
|Atomic call restrictions and calculation cycles|SppDomain (maintainer reference: `../../lang/src/main/java/com/servpp/lang/models/SppDomain.java`): validateBusinessCalculations, validateCalculationCycles|
|Calculation-only calls, no check mutation/require|BusinessCalculationValidator (maintainer reference: `../../lang/src/main/java/com/servpp/lang/models/app/expr/BusinessCalculationValidator.java`)|
|Quotation reuses line calculation|[Pricing](../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp): quoteOrder and priceLine|
|Lexical checks, guards and reversal|[Execution](../references/spp-participant-execution.md), [atomics](../references/spp-atomic-services.md)|
|Record rejection after recovery|[Reservation](../../demos/petstore/src/main/spp/petshop/reservation/petshop-scene-reserveShopPet.spp), [system results](../references/spp-transaction-failure-handling.md)|
|Local calculation/validation generation|SppService (maintainer reference: `../../lang/src/main/java/com/servpp/lang/models/SppService.java`): isLocalService; generator (maintainer reference: `../../generator/src/main/java/com/servpp/generator/openapi/MustacheClassWriter.java`); [APP](../../demos/petstore/src/main/spp/petshop/petshop.app)|

Concurrency and local sequencing follow duties/dependencies, not automatically service categories. Local execution still accepts concurrent requests. Part I explains common arrangements, Part II costs and dependencies.

## Build and Test

```bash
mvn -pl :petstore-demo -am package -DskipTests -Dspp.environment=develop
mvn -pl :petstore-demo -am test-compile -DskipTests -Dspp.environment=testing
mvn -pl :petstore-demo -am test -Dtest=PetstoreScenarioTest -Dsurefire.failIfNoSpecifiedTests=false
```

The first two build/compile but skip running tests. The third runs selected tests. package success alone does not prove regression. Latest Petstore acceptance records provide joint-regression commands.

## Local Web Application

```bash
SPP_PETSTORE_JDBC_URL='jdbc:h2:file:/tmp/spp-book-develop' \
  ./demos/petstore/run-demo.sh web
```

Default port is 8086. Existing matching builds can use `SPP_DEMO_SKIP_BUILD=1`. Fixed paths retain previous data; choose paths by experimental round.

## Three-Process testing

Build testing artifacts first. Set identical caller credentials and experiment resources in all three terminals, replacing the token placeholder:

```bash
export SPP_ENVIRONMENT=testing
export SPP_DEMO_SKIP_BUILD=1
export SPP_DOMAIN_RPC_TOKEN='replace-with-session-token'
export SPP_TESTING_CUSTOMER_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-customer'
export SPP_TESTING_PRODUCT_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-product'
export SPP_TESTING_SHOP_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-shop'
export SPP_TESTING_LEDGER_JDBC_URL='jdbc:h2:file:/tmp/spp-book-testing-ledger'
```

Start providers, confirm readiness, then start shop:

```bash
# Terminal 1, default port 8087
./demos/petstore/run-demo.sh web customerService
```

```bash
# Terminal 2, default port 8088
./demos/petstore/run-demo.sh web productService
```

```bash
# Terminal 3, default port 8086
./demos/petstore/run-demo.sh web petstore
```

Cross-host deployment needs endpoints and quantum resources ensuring one actual system. Identical copied H2 file-path strings do not create a shared remote database.

## Numbers and Output

SPP numeric specifications give defaults; PHY replacement and field overrides select representation, with field overrides taking precedence. Capacity is not rounding. Generated output stays in target; source in `src/main/spp`.

See [runtime instructions](../../demos/petstore/docs/running-demo.md), [launcher](../../demos/petstore/run-demo.sh), [execution](../references/spp-participant-execution.md), [numbers](../references/numeric-physical-semantics.md) and [environments](../references/deployment-environments-and-physical-defaults.md).


---

<a id="section-52"></a>

# Appendix F — Sources and Verification Evidence

This appendix lists the sources behind the book: design documents, language references, test records and line counts. For each claim it says what was measured, when, and what the evidence does not cover. Open issues between documents are tracked in the project's issue records, not in this book.

## F1 Theory and Methods

|Reference|Coverage|
|---|---|
|S++ Concepts and Applications (maintainer reference: `../../../spp/docs/cn/concept.md`)|Service model, decomposition, quantum services, polymorphism, separation and performance|
|S++ Modeling (maintainer reference: `../../../spp/docs/cn/modeling.md`)|Shop participants, identity, agreements and storage|
|Scenario Composition Design (maintainer reference: `../../scenario/docs/Composit.docx`)|Categories, dependency groups and scheduling|
|Application Framework Design (maintainer reference: `../../lang/doc/ApplicationFrame.docx`)|Runtime, technical handling and transactions|

The neighboring spp repository must be obtained separately. Relative source references require that checkout beside this repository.

## F2 Language and Engineering Specifications

|Topic|Reference|
|---|---|
|Meaning and participation|[Business model boundaries](../references/spp-business-model-boundary.md)|
|Query, identity and control|[Participant execution](../references/spp-participant-execution.md)|
|Calculation rules|[Atomic calculation](../references/atomic-calculation-services.md)|
|Representation and rounding|[Numeric semantics](../references/numeric-physical-semantics.md)|
|Quantum bounds|[Call bounds](../references/quantum-call-bounds.md)|
|Ownership, commit and recovery|[Transaction/storage](../references/transaction-storage-v1.md)|
|Environments and resources|[Deployment/physical configuration](../references/deployment-environments-and-physical-defaults.md)|

Petstore counts retain the separate baseline in F7. Bank source and newly added capabilities are checked against main revision `0fafa21d`. Specifications state goals and constraints, source expresses implementation, and runtime records evidence specific paths. No single layer replaces the others.

## F3 Petstore Functional Verification

[October 13, 2026 technical-service verification](../references/app-technical-services.md) records 1,123 passing tests: language 362, runtime 617, generator 105, Petstore 39, with zero failures, errors or skips. Coverage includes matching, compilation, phases, access rejection, observer isolation, concurrency and replay. Remote proxies use controlled transport, without real cross-JVM acceptance. The [Petstore example](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/technical-services.md) shows all-service tracing. Capability comes from main revision `65c766fc`; this book cites existing records.

[October 13 failure handling](../references/spp-transaction-failure-handling.md) records 1,104 develop tests: language 356, runtime 607, generator 105, Petstore 36, all passing without skips. [Reservation evidence](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/reservation-failure-handling.md) covers insufficient stock, ordinary-save fault and replay. Framework tests separately establish real JDBC settled inverse before fail. Petstore used LOCAL, not real distributed TCC/external quantum acceptance. These are cited records, not tests rerun for the manuscript.

[October 12 final regression](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/regression-2026-10-12-conserved-transfers.md) records 1,080 passing tests: lang 340, appframe 581, generator 105, appframe-seata 20, Petstore 34; no failures, errors or skips.

That record also covers complete Chrome flows in develop, three-JVM testing with four isolated file databases, and shop restart. After shutdown, checks compare fund totals, per-goods stock/supply and per-transaction delta sums.

Temporary log paths identify original evidence; independent environments must rerun commands to obtain their own results. [Known limitations](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/known-issues.md) cover opening retries and split zero recovery, detailed in [recovery design](https://github.com/lidonge/spp-examples/blob/93d4b68831f1812794e173fd943a77e3be21517a/demos/petstore/docs/quantum-opening-recovery.md). Functional regression is not Appendix C's serial/parallel benchmark.

## F4 Verification of the Bank Deposit Case

The bank deposit case has completed its migration to current syntax and runtime protocols. Its [production source](../../demos/bank-deposit/src/main/spp/bankdeposit) uses only SPP, APP and PHY, with no handwritten production Java. SPP does not use `try/catch/throw`; generated Java and runtime internals can still use exception handling for technical failures. Historical source remains for rule comparison, not as current executable examples.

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

The neighboring qservice repository's SPP boundary contract (maintainer reference: `../../../qservice/docs/spp-qservice-boundary-contract.md`) and quantum design (maintainer reference: `../../../qservice/docs/qservice-early-design.md`) describe commands, durable identities, lookup and recovery.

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
|Credit card platform|269|269|269|269|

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

<a id="section-53"></a>

# Appendix G — S++ Language Quick Reference (Release 26.12 "Altair")

This appendix is a compact reference for the language as the 26.12 compiler accepts it. Every example in it compiles with the 26.12 compiler (checked with `spp-basic check` on the Basic main at `3b233968`). A construct that is not listed here is not promised: check it with the compiler before relying on it. The chapters explain why the language is shaped this way; this appendix says what to write.

## G1 Files and Declarations

A domain has three files, each starting `domain x;`: `.spp` (business), `.app` (technical mapping) and `.phy` (facilities).

|Construct|Example|
|---|---|
|Entity (stored, has identity)|`Entity Account short account, accounts { String code; decimal(15,2) balance; }`|
|Role (field-less roles take their facts from the player)|`Role Origin short origin;` and `Role View { String code; }`|
|Contract (request and agreement facts)|`Contract Transfer short transfer { long amount; }`|
|Reference (another domain's entity, read-only)|`Reference BillingAccount from cardbilling.BillingAccount { String accountId; }`|
|Enum (`other` keeps an unknown raw code)|`Enum Rej { NOT_FOUND: "E01", BAD, ODD: other }`|
|Constant|`const int LIMIT = 10;`|
|Check (`require`, never changes facts)|`atomic check present(Account) { require(account, Rej.NOT_FOUND); }`|
|Calculate (changes in-memory facts)|`atomic calculate bump(Account) { account.balance += 1; }`|
|Query (bodyless, APP binds it)|`atomic query listAccounts(Account, Account[]);`|
|Implicit CRUD (every Entity has it, never declare it)|`findAccount`, `insertAccount`, `updateAccount`, `deleteAccount`|
|Quantum update (the only place for `->`)|`quantum update move(Origin, Dest, Transfer) { origin.cash -> dest.cash : transfer.amount; }`|
|Scenario (front-end entry, orchestration only)|`Scenario pay(Account, Req) { findAccount by Req; identify(account); transaction { updateAccount; } }`|
|Read-only scenario|`readonly Scenario showAccount(Account, Req) { findAccount by Req; identify(account); }`|
|Scenario alias|`Scenario applyPromotion = flatPercentItemTotal;` exposes one atomic service of the same domain as a scenario|

Parameters are **types only**. `f(Account, Req)` is legal; the body uses the short name, which defaults to the lower-camel type name (arrays add `s`). `f(Account a)` and `f(Account, Account)` are errors: model a second participant of the same type as a Role (`take Account as Dest;`). A scenario that updates needs a `Contract` participant. A scenario cannot loop, and service and type names that differ only in the case of the first letter clash.

Scenarios are serial by default; write `Scenario parallel name(...)` only for a parallel one. Control forms inside a scenario are `if ... else`, `serial { }`, `parallel { }`, `transaction { }`, `transaction REQUIRES_NEW { } fail { }` and the guarded call `present { updateAccount; };`. A failing plain check directly inside `transaction { }` rolls it back; `present, breakTransaction;` rolls back from any depth.

Keyed reads:

|Form|Meaning|
|---|---|
|`findAccount by Req;`|The key fields flow from the participant through `take`; APP declares the primary key|
|`findX by A, B.field = CONST;`|Keys from several participants and a constant|
|`findAccount by Account.code = "X";`|A literal key|
|`unique findAccount by Req else Rej.BAD;`|Exactly one row, otherwise the named rejection|

### A complete minimal domain

The three files below compile together. They declare one quantum update with two transfers (one debit with several credits is several transfers, one per line) and the scenario that calls it.

```spp
domain ledger;
Entity Account { String code; String owner; quantum long cash; quantum long hold; }
Role Origin short origin;   Role Dest short dest;
take Account as Origin;     take Account as Dest;
Contract Transfer short transfer { long amount; }
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.hold -> origin.hold : transfer.amount;
}
Scenario transferCash(Origin, Dest, Transfer) {
    transaction { move bounds { origin.cash: [0, null]; dest.hold: [0, null]; }; }
}
```

```app
domain ledger;
application basicLedger { environment develop { deploy ledger; transactions { mode: LOCAL; resource: ledgerResource; } } }
tables entities { table ACCOUNT(Account) { primarykey(Account.code); index byOwner(Account.owner); } }
transactions { default at resource ledgerResource; }
scope { local { repository account where (code == account.code) using records findAccount; } }
play Origin by ledger.Account { code = code; cash = cash; hold = hold; }
play Dest by ledger.Account { code = code; cash = cash; hold = hold; }
```

```phy
domain ledger;
phy { environment develop {
    repository records { adapter jdbcObjectRepository; config default = true; config appDdlTables = true;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; config table = "records"; }
    backend ledgerDb { adapter localJdbc; at ledgerResource; repository records; quantumStore q;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
    quantumStore q { adapter jdbcQuantum; config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver";
        config journalStore = "com.servpp.service.transaction.JdbcQuantumJournalStore"; config journalTable = "journal"; config valueTable = "vals"; }
} }
```

## G2 Types and Literals

|Type or literal|Notes|
|---|---|
|`int`, `long`, `boolean`, `decimal`|Integers `12`, `1_000`; decimals `0.5`, `3.0`; a sign only on a `const`|
|`String`, `String(10)`, `"x"`|`BLANK` is the abstract empty text: `x == BLANK`, `x = BLANK` or `x.isBlank`; APP decides padding|
|`decimal(15,2)`, `decimal(15,0,DOWN)`|Scale and rounding are declared on the field or local; a plain `a / b` rounds once on assignment|
|`Date`, `DateTime`|Dates use operators (G3). Literals `Date("2026-12-10")` and `Date(2026, 12, 10)`; `isDate(y, m, d)` tests parts without rejecting|
|`quantum long x`, `quantum decimal(16,0) x`|Changed only by `->`|
|`T[]`|Arrays of participants, numbers, Strings and enums|
|Enum member|`Rej.BAD`; `Rej(text)` maps a raw code to a member (an unknown code gives the `other` member)|
|Enum with values|`Enum Period(int months, int days) { MONTHLY(1, 0), WEEKLY(0, 7) }`; `p.months` reads that member's value from a compile-time table|

These forms were removed in 26.12 and the compiler reports `SPP_LEGACY_SYNTAX` for them: the types `short float double char BigInteger BigDecimal`; hexadecimal, octal and binary literals, the `L` suffix, `1e3`, `.5` and `'a'`; bit operators and `++`/`--` (write `x += 1`); 8-digit integers as dates and the helpers `isGregorianDate dateYear dateMonth dateDay dateEpochDay addUtcMonths` (keep a `Date` field and write `d.year`, `d.month`, `d.day`, `d + n months`); `isAsciiDigits` and `parseUnsignedInteger` (write `s.isDigital`, `#s`); `pick`, `copy(x)`, `append(xs, x)`, `abs(x)`, `floor(x)`, `x.round(n)` and `|x|` (use the member forms in G3); `TypeName.field` for a participant (use the short name); and the filter `[a = b]` (write `==`). The migration tool `spp-migrate` reports these calls.

```spp
domain datesdemo;
Enum Period(int months, int days) { MONTHLY(1, 0), WEEKLY(0, 7) }
Role Plan { Period period; int months; Date start; Date due; String note; boolean blank; boolean late; }
atomic calculate describe(Plan) {
    plan.months = plan.period.months;
    plan.due = plan.start + 2 months;
    plan.late = plan.due > Date("2026-12-31") || plan.due > Date(2026, 12, 10);
    plan.blank = plan.note.isBlank;
}
```

## G3 Operators

There is no function library: text, dates and math are operators.

|Group|Forms|
|---|---|
|Arithmetic|`+ - * / %`, `x ^ 2` (power, right associative: `2 ^ 3 ^ 2` is 512; `x ^ 0.5` is a root), `x.ln`, `x.abs`, `x.sign`, `x.floor`, `x.ceil`, `x.roundDown(n)`, `x.roundUp(n)`, `x.roundHalfUp(n)`, `x.roundHalfEven(n)`, `x.clamp(lo, hi)`, `e`, `min(a, b)`, `max(a, b)`, `+= -= *= /=`. Results are deterministic decimals|
|Compare and logic|`== != < <= > >=`, `&& \|\| !`, `c ? a : b`, `a ~= b` (Strings, ASCII case ignored)|
|Membership|`x in arr` (numbers, Strings, enums), `s in t` (substring), `d in [d1, d2]` (Date only, inclusive; for numbers write `n >= 1 && n <= 5`)|
|Constant set|`x in {A, B, C}` and `x not in {A, B, C}`: elements are enum values, literals or named constants of x's type; an equality chain is emitted|
|Array filter|`lines[status == Status.OPEN]`: inside `[]` a bare name is an element field and `==` is the only equality|
|Filter terminals|`.first`, `.last` (no value when nothing matches), `.one` (exactly one, else rejected), `.exists`, `.empty`, `.length`|
|Projection and aggregates|`lines.amount` (array of the field), `lines[cond].amount.sum` (exact decimal, 0 when empty), `.min`, `.max` (no value when empty: guard with `.exists`). Every chain is one loop|
|String|`s<i>` one character, `s<i:j>` from i inclusive to j exclusive, `s<:j>`, `s<i:>`, `s.length`, `a + b`, `s.isDigital`, `#s` (text as number), `s.isBlank`|
|Date|`d + 5 days`, `d - 2 months`, `d + 1 year`, `(b - a) / 1 day` (or `month`, `year`), `d.monthEnd`, `d.monthStart`, `d.yearEnd`, `d.daysInMonth`, `d.year`, `d.month`, `d.day`, `d.dayOfWeek`, `d.isLeapYear`|
|Array|`xs.length`, `xs += {amount: 5, code: "FEE"}` (new element, other fields default, quantum fields 0), `xs += x`, `xs -= x`, `x.copy` (snapshot), `for (Line l : xs) { }`, position `xs[i]` (from 0)|
|Flow in a calculate|`long n = 0;`, `Line l = new Line();`, `if else while for switch break continue`|

```spp
domain opsdemo;
Enum Status { OPEN, DONE }
Role Line { Status status; decimal(15,2) amount; String code; }
Contract Doc { Line[] lines; String text; String name; decimal(15,2) total; decimal(15,2) biggest; int count; String head; String mid; long number; boolean hasOpen; boolean match; }
atomic calculate sample(Doc) {
    doc.total = doc.lines[status == Status.OPEN].amount.sum;
    if (doc.lines[status == Status.OPEN].exists) { doc.biggest = doc.lines[status == Status.OPEN].amount.max; }
    doc.count = doc.lines.length;
    doc.hasOpen = doc.lines[0].status in {Status.OPEN};
    doc.head = doc.text<:3>;
    doc.mid = doc.text<1:3>;
    if (doc.text.isDigital) { doc.number = #doc.text; }
    doc.match = doc.name ~= "abc" && doc.text in doc.name;
    doc.lines += {amount: 5, code: "FEE"};
}
```

`s<i>` and `s<i:j>` are String operators (zero-based code points; out of range rejects `SPP_TEXT_RANGE`); arrays have no slice. Write a space in `s<i> == t`. `#s` rejects `SPP_TEXT_NOT_NUMBER` unless guarded by `s.isDigital`. A date needs a unit: `d + 5`, `5 days + d` and `d += 5 days` are errors, and string and date operators are compile errors in quantum amounts. The brackets of `xs[...]` hold a filter when the expression is boolean and a position when it is a number; a position outside the array rejects `SPP_ARRAY_RANGE`, so test `xs.length` first. `xs[i] = v` is not supported.

Absent values: `d == null` and `x != null` work, also inside a filter (`xs[note != null]`); dates accept only `==` and `!=`; an unset `boolean` is `false`; an unset number is `0`, so a field added later reads 0 in old data; a list left out of a request is an empty list, never null.

## G4 Data Idioms

|Need|Write|
|---|---|
|Project a participant|`take Account as View { mapsame; }` then `View v = account;`|
|Rename or compute while mapping|`take Req as Account { String code = acctCode; }`|
|Capture and restore a scalar|`take Account as Image { mapsame; }` and `take Image as Account { mapsame; }`, then `image = account;`|
|All source facts plus your own|`take Funds as Wallet { takeall; quantum long amount; }`|
|Append a line|`page.lines += {debit: 1.00};`|
|One element by key|`items[acct == "A"].one`, or `.first` and `.last`|
|Keys from other participants|`findAccount by Selection, Pub;`|
|Call a calculate per element|`for (Item i : cart.items) { priceItem(i); }`: a loop variable is passed explicitly|
|Rejection code|`require(c, Rej.BAD)` or an enum value; never a string|
|Persist|`transaction { insertPayment; updateAccount; deleteAccount; }`|
|Explain a technical-looking field|`business("Transaction number from the channel") String transactionId;` removes the `SPP_TECHNICAL_FIELD_NAME` warning|

The same idioms in one compiled domain:

```spp
domain idiomdemo;
Entity Account short account { String code; String owner; decimal(15,2) balance; }
Role View { String code; String owner; }
take Account as View { mapsame; }
Role Image { String code; String owner; decimal(15,2) balance; }
take Account as Image { mapsame; }
take Image as Account { mapsame; }
Role Line { String code; decimal(15,2) debit; }
take Account as Line { mapsame; }
Contract Page { Line[] lines; View shown; }
Role Item { int qty; decimal(15,2) amount; }
Contract Cart { Item[] items; }
atomic calculate priceItem(Item) { item.amount = item.qty * 2.00; }
atomic calculate show(Account, Page, Image) {
    View v = account;
    image = account;
    account = image;
    page.lines += {debit: 1.00};
    Line line = account;
    page.lines += line;
}
atomic calculate priceAll(Cart) {
    for (Item i : cart.items) { priceItem(i); }
}
```

## G5 Quantum Rules

- `a -> b : x` is the only way to change a quantum field. `=` and `+=` on one are compile errors.
- `->` is legal only inside a `quantum update`: not in a calculate (`QUANTUM_TRANSFER_IN_CALCULATE`) and not in a scenario. A calculate computes the amounts into facts, the quantum update moves them and the scenario calls the update inside `transaction { }`.
- A multi-leg movement is several transfers, one per line. There is no multi-leg syntax.
- One update is one command and every read sees the positions as they were when it started. The amount `dest.cash` in `dest.cash -> origin.hold : dest.cash;` is the value the position held when the update began, whatever the statement order. To act on the result of a transfer, read it after the update.
- Every debited position needs a call-site bound, `bounds { origin.cash: [0, null]; }`, where `[null, null]` means unlimited. Without it the compiler reports `SPP_QUANTUM_BOUND_REQUIRED`.
- Two positions of one entity are two Roles of it. The same endpoint on both sides is an error; different fields of one object are fine (`origin.cash -> origin.hold`).
- Across domains the provider domain owns the position. The consumer declares a field-less role and plays it in APP, so one update moves both domains' quanta and is checked as a whole.
- Rollback is the reverse of the executed transfers: there is no undo log of values and no two-phase protocol. A business reversal (冲正) is its own quantum update with the arrows flipped.

```spp
domain quantumdemo;
Entity Account { String code; quantum long cash; quantum long hold; }
Role Origin short origin;   Role Dest short dest;
take Account as Origin;     take Account as Dest;
Contract Transfer short transfer { long amount; }
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.cash -> origin.hold : dest.cash;
}
quantum update payBack(Origin, Dest, Transfer) {
    dest.cash -> origin.cash : transfer.amount;
}
```

## G6 Service Call Rules

The compiler enforces these rules.

- Only the front end calls scenarios. A scenario never calls a scenario and there are no helper scenarios.
- A scenario calls atomic services. Atomic services never call each other, except that a calculate may call a calculate.
- There is no query inside a loop and no loop in a scenario: read the set with an array query and loop in a calculate.
- There is no bare database operation, in the domain or across domains. Reads and writes go through the owning domain's atomic service or implicit CRUD.
- `require` belongs in `atomic check`. A quantum update takes only `check(expr)` on a quantum attribute.
- Aggregates, history and summaries are `atomic query` services that APP maps to SQL (`query totals using mybatis "mappers/x.xml#totals" totalsFor;`), never a calculate over found rows.

## G7 Names

Keywords are contextual. Every keyword (`domain const Enum Entity Reference Role Contract from business String short take as takeall mapsame Scenario serial parallel atomic quantum query check calculate update insert delete require if else while for switch case default break continue new transaction REQUIRED REQUIRES_NEW NESTED identify bounds other boolean int long decimal`) is a legal field, local, member and argument name, yet it still starts a declaration or statement where one is expected, so a type or service cannot be named after one. Still reserved are the literals `null true false` and a field named `class`. Names are escaped for the target language and quoted for SQL, so words such as `order`, `group` and `value` are fine as field names.


---

<a id="section-54"></a>

# Appendix H — Emit Targets, APP Keys and Implementation Bindings (Release 26.12 "Altair")

This appendix collects the technical choices that change how a domain runs without changing what it means. Business SPP never changes for them. They are made in three places: the build target on the command line, APP keys and bindings, and PHY facilities. One rule governs all of them: **the compiler has no hidden switches**. It applies no optimisation that APP did not select. If you leave a key out, the generated output is byte-identical to the output of a source that never mentioned the key.

## H1 Choosing an Emit Target

The compiler reads one business source and emits one of three things (Chapter 22). The choice follows what you need to own afterwards.

|You need|Choose|Command|
|---|---|---|
|The full S++ runtime: several domains in one application, role performers, hosted services, the native test runner, every APP feature|Native (S++ Community)|`mvn` build of the generated sources, or `spp build` without `--target`|
|A standalone Java project that maintainers can extend in Spring and MyBatis, with no S++ runtime library|`spring-mybatis`|`spp build --target spring-mybatis --source src/main/spp --out target/spring-app --group-id com.example --package com.example.shop`|
|A standalone Node 22 project on PostgreSQL 16, with no S++ runtime|`ts-nest`|`spp build --target ts-nest --source src/main/spp --tests src/test/spp --out target/nest`|
|Several processes, distributed transactions or QService|S++ Enterprise (any target)|PHY chooses the technology; asking a target for it without Enterprise fails with `SPRING_TARGET_ENTERPRISE_REQUIRED` or `TS_TARGET_ENTERPRISE_REQUIRED`|

Rules that hold for every target:

- The target lowers each construct independently (a `check`, a `calculate`, a role projection, a date or decimal operation). It never reinterprets the business meaning.
- A construct a target cannot yet express is a build error that names it. A half-translated project is never published.
- Spring and TypeScript run in one process with LOCAL transactions on one database. A quantum update becomes one local database transaction: rows are locked in a fixed order, the final balance of each position is checked against its bounds, and the writes and the transfer journal are committed together.
- A target translates the `.spptest` files, so the same cases run against each backend and compare HTTP status, reply, rejection and database state.
- Rules change in the S++ source, never in generated files.

Build the compiler on JDK 25. The Spring target emits Java 21 bytecode by default.

## H2 Where a Technical Choice Lives

|Choice|Layer|Form|
|---|---|---|
|How a collection or row store is implemented|APP|`bind Owner.field implementation "class" { key: "value"; };`|
|How a decimal is stored|APP|`decimal Type.field as long(P,S);`|
|Hosted (QService) optimisation|APP|`hosted.<name> = <value>;`|
|Concurrency control of a table|APP|`concurrency: snapshot;` inside the table|
|Scenario code path|APP|`scenarioPath: straight;` or `scenarioPath: direct;`|
|Which environment is built|Command line or property|`--environment name`, or `-Dspp.environment=name`|
|Pooling and statement caches of a JDBC resource|PHY|`config connectionPool = "true";` and similar keys on the backend or repository|

A new optimisation is added as a documented key or an `implementation` binding, never as a switch inside the compiler.

## H3 Implementation Bindings for Collections and Rows

Every collection declared in SPP, such as `BookQueue[] bids ordered by price unique;`, has a default implementation (an ordered FIFO ring). APP can bind it to another class. The results must be identical for valid input.

```spp
domain exchange;
Entity MarketAccount short market {
    String(16) symbol;
    quantum decimal(32,14) cash;
    BookQueue[] bids ordered by price unique;
    BookQueue[] asks ordered by price unique;
    QueueItem[] fresh;
}
Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
    retire when items.length == 0;
}
Role QueueItem {
    long acceptNo;
    quantum decimal(18,10) qty;
}
Entity Position { String code; quantum decimal(32,14) balance; }
```

```app
domain exchange;
decimal Position.balance as long(19,10);
bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind MarketAccount.asks implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind BookQueue.items    implementation "spp.lib.MonotonicFifoRing" { capacity: "64"; };
bind MarketAccount.fresh : ring;
bind Position rows implementation "spp.lib.LongColumnStore" { columns: "balance"; capacity: "4096"; };
```

- `implementation` names a class with a public no-argument constructor that implements `spp.lib.SppCollection<E>`. The block `{ key: "value"; }` goes to the class uninterpreted.
- `bind Field : ring;` spells the default ring.
- The compiler generates, for each bound collection, an interface `<Owner><Field>Collection` that carries the binding. A hand-written class may implement it.
- The system library `spp.lib` holds `MonotonicFifoRing` (the order key only grows, every insert is an append, a lower key fails with `SPP_COLLECTION_NOT_MONOTONIC`), `SteppedOrderedMap` (a unique decimal key on a grid is addressed directly, any other key goes to a sorted fallback, so it is correct for any keys) and `LongColumnStore` (fixed-capacity 64-bit fields with reusable row positions).
- A ladder (`SteppedOrderedMap`) holding queues (`MonotonicFifoRing`) lets the hosted lane store the book as per-level rings of record words. The compiler chooses by capability, never by class name or business field name. All bound ladders share `step`, `low` and `slots`; the queue takes `capacity` and the layout hints `layoutCold`, `layoutColdArrays`, `layoutOrderIndex`, `layoutOrderIndexCapacity` and `layoutRingGrowth`.
- `bind Type rows implementation ...` binds the row store of a participant. Each column must be a scalar quantum decimal with explicit 64-bit storage. A full store fails with `PUSH_ROW_COLUMNS_FULL`.
- [Appendix I](#section-55) shows how to write your own collection or row-store class, test it against the default and bind it, with S++ Exchange as the worked example.

## H4 Decimal Storage

`decimal Type.field, Type.other as long(P,S);` stores each named field in one 64-bit word at scale `S` (`P` at most 18, or 19 for the full signed range). Moves between two such fields use one word update per side. Omitted, the field keeps its declared representation. The default for all decimals of a domain can be declared with `decimal default (32,14) as long128;`, with narrower overrides such as `decimal (18,10) as long;`. The 64-bit declaration is the base for columnar rows and static-book slots.

## H5 Hosted Keys

A hosted setting is one line in APP: `hosted.` followed by a dotted name, `=`, a value and `;`. An unknown key under the prefix is a generation error. The supported keys are:

|Key|Values (default first)|Effect|
|---|---|---|
|`hosted.reports`|`rows`, `tuples`|Report rows are written as fixed tuples in per-round buffers|
|`hosted.reports.async`|`false`, `true`|A report thread encodes replies from committed outputs|
|`hosted.lanes.capacity`|`0` (off), or a positive integer|Gives each caller thread a single-producer lane per market|
|`hosted.lanes.round`|`true`, `false`|The round processes typed lane records in place|
|`hosted.lanes.fused`|`false`, `true`|The round reads only the lane participants it needs|
|`hosted.calls.typed`|`true`, `false`|Typed lane entry per service|
|`hosted.entry.cells`|`Type.field, ...` (empty)|Folded per-caller cells for clearing fields|
|`hosted.matcher.idle`|`spinThenPark`, `spin`|Matcher thread idling; scheduling only|
|`hosted.rollback`|`journal`, `reverse`|Rollback by reverse transfer on the typed matching path|
|`hosted.reconcile.fresh`|`array`, `single`|One hidden slot instead of the unordered fresh array|

Each key has preconditions (for example, lanes need the typed static book) and a semantic guarantee: the same results, replies and committed state as without the key. Some keys measured no gain on the measured hardware and are kept off by default. Experimental keys (`hosted.atomic.typedTransfers`, `hosted.atomic.coalesceCredits`) are not part of the supported set. The former `hosted.book.*` and `hosted.rows.*` keys no longer exist; the geometry now comes from the bindings in H3 and an explicit old key is a compile error.

Hosted pushdown is a QService (S++ Enterprise) feature. S++ Community runs the same services through its general translation with the same semantics.

### Placing the matcher and its ingress lanes

Lanes (`hosted.lanes.capacity`) and the matcher are threads, and where the operating system runs them matters on machines whose last-level cache (L3) is split into groups of cores. AMD EPYC and Ryzen server parts are the common case. On the Zen 5 server parts we tested, one L3 group has 8 cores.

- **Keep the matcher thread and its ingress lanes in one L3 group.** An order that a lane wrote is read by the matcher straight from the shared cache. When a lane runs in another group, every order crosses between caches and the matcher's cost per order rises.
- **Do not add lanes beyond what the group holds.** One lane already accepts orders much faster than one matcher can finish them, so a handful of lanes is enough: about 6 on a Zen 5 group of 8 cores, which leaves room for the matcher, the report thread and the log hand-off thread. More lanes raise how fast orders are accepted but not how many are completed, and once a lane no longer fits in the matcher's group, completed throughput falls.
- **Pin the process to one group.** Restrict the QService process to the cores of one L3 group (for example with `taskset -c` or a systemd `CPUAffinity=` setting, or by sizing a container to that group). Check the group layout with `lscpu -e=CPU,CORE,CACHE` or `lstopo`.
- **Machines with one L3 for all cores** (a single shared last-level cache) have no other group to fall into, so this rule does not apply; measure before choosing the lane count.

This is deployment guidance, not an APP key: the S++ and APP source do not change, and results, replies and committed state are identical wherever the threads run.

## H6 Table and Scenario Keys

```app
tables entities {
    table CARD_ACCOUNT_MASTER(CardAccountUpdateRow) {
        concurrency: snapshot;
        primarykey(CardAccountUpdateRow.id);
    }
}
```

By default every APP-mapped table carries a version column `spp_version` and a write is one versioned `UPDATE`; zero rows gives `PERSISTENCE_VERSION_CONFLICT`. `concurrency: snapshot` compares a snapshot image of the row instead, so a write by another system that does not touch a version column is still detected. Use it only for tables that other systems also write; it costs four more statements per written row. Spring keeps its revision column and TypeScript uses `spp_version` (or PostgreSQL's `xmin` for snapshot tables).

`scenarioPath: straight;` at domain level (default `generic`, which is also the way to switch it off) generates a straight-line path for declared LOCAL transactions whose steps are lock reads of typed tables, plain calculates and versioned upserts. `scenarioPath: direct;` adds a direct body for a whole scenario made of checks, calculates, key reads, `if` and serial blocks, and a LOCAL transaction of inserts with at most one fixed-amount quantum update. Anything that does not qualify runs the generic body of the same transaction, with the same failure codes and the same rollback.

## H7 Compiler Properties

The compiler reads a `spp.*` system property only if it is listed here.

|Property|Effect|
|---|---|
|`spp.environment`|Selects the deployment environment of APP `environment` blocks (default `develop`); also the option `--environment`|
|`spp.rule.<rule>=warning`|Turns a named migration rule error into a warning|
|`spp.lint.<key>`|Sets a numeric lint threshold of the review lint|
|`spp.lint.strict`|`true` makes lint findings errors|
|`spp.straight.debug`|Prints the straight-line scenario path decisions; diagnostic only|
|`spp.migrate.allLiterals`|The `spp-migrate` tool rewrites every literal, not only the ambiguous ones|

Optimisations are never selected by a property. A guard test fails the build if the compiler reads an unlisted property.

## H8 Community and Enterprise

|Capability|S++ Community|S++ Enterprise|
|---|---|---|
|Compiler, language, all three emit targets|Yes, unrestricted|Same compiler|
|Process model|One process, LOCAL transactions, one database|Several processes and databases|
|Distributed transactions (Seata AT and TCC, DTM TCC, Saga)|Not offered|Open-source engines with generated fences and compensation|
|QService (space coordinator, central quantum store, hosted pushdown)|Not included|Yes|
|Hosted `hosted.*` keys and lane entry|The services run through general translation, same semantics|Yes|

The compiler is never crippled in Community: limits apply only to the distributed and high-performance modules.

---

<a id="section-55"></a>

# Appendix I — Moving Work into APP: Writing Implementation Classes (Worked Example: S++ Exchange)

This appendix is for developers who write business SPP and APP and may write Java, but who do not have the compiler source. It shows how to make a domain faster by changing only APP and, where needed, one Java class of your own. The worked example is the matching engine of S++ Exchange, rebuilt from the open-source OPEX exchange (Chapter 38; source in the public repository `lidonge/opex2spp`).

## I1 The Principle

**The platform hides no optimisation inside the compiler.** Every optimisation is an explicit, documented APP item, either a key (`hosted.reports = tuples;`) or a binding (`bind ... implementation "Class" { ... };`). With the item omitted, the generated code is byte-identical to the code without it. The compiler selects a fast path by a capability a class declares, never by a class name or a business field name. The optimisation keys and bindings are listed in [Appendix H](#section-54); the repository reference pages are `docs/reference/app-performance-keys.md` and `docs/reference/app-collection-bindings.md` in the S++ Community source (`spp-basic`).

Three rules follow for the person doing the work:

1. **Business SPP does not change for speed.** SPP says who transfers what to whom and in which order. How an ordered collection is stored, or whether a balance lives in an object or in a `long[]` column, is technical and is decided in APP. After any tuning, `git diff -- '*.spp'` must be empty.
2. **Only do what the SPP semantics allow.** `BookQueue[] bids ordered by price unique;` promises order by `price` and unique prices. Any structure that gives the same results as the default for valid input is allowed: an array grid, a skip list, a ring. A 64-bit decimal (`as long(P,S)`) never rounds; a value outside its precision fails with `DECIMAL_OVERFLOW`.
3. **A class you write must prove it is the same.** It passes the conformance test against the default implementation (I4) and a zero-difference run of your own business tests (I6).

"Sinking" means taking a technical concern out of the business code and placing it in an implementation that APP references. The concerns sunk in S++ Exchange are the order-book data structure (price ladder and FIFO queues), the column storage of balances, the rollback method and the report encoding. S++ has no `implement` keyword; in this appendix "implement" means writing a Java class and naming it with the APP keyword `implementation`.

## I2 The Business Source Stays As It Is

The S++ Exchange model declares only what the business needs:

```text
Entity MarketAccount short market {
    String(16) symbol;
    quantum decimal(32,14) cash;
    Position baseFee;
    Position quoteFee;
    BookQueue[] bids ordered by price unique;
    BookQueue[] asks ordered by price unique;
    QueueItem[] fresh;
}
Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
    retire when items.length == 0;
}
Role Position short pay {
    String(64) account;
    String(64) trader;
    quantum decimal(32,14) balance;
}
```

Trades and fees are quantum transfers in the same transaction as the match. For example `ask.qty -> bid.qty : q;` and `bid.claim -> market.baseFee.balance : buyerFee;`. They stay on the matching thread whatever the storage. The default APP binds every collection to the default ring:

```text
bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
bind MarketAccount.fresh : ring;
```

## I3 What the Compiler Generates and How a Class Is Bound

### Syntax

```text
bind Owner.field[, Owner.field2 ...] : ring;
bind Owner.field[, ...] implementation "pkg.Class" { key: "value"; ... };
bind Type rows implementation "pkg.Class" { key: "value"; ... };
```

The first form is the default ring. The second binds a collection. The third binds the row store of a participant type. The values in the braces are strings that the compiler does not interpret; they reach your class unchanged. Binding one field twice is a compile error.

### The generated interface

For each collection field bound with `implementation`, the compiler generates `<package>.<domain>.collection.<Owner><Field>Collection`. For `MarketAccount.bids` it is:

```java
public interface MarketAccountBidsCollection
        extends spp.lib.SppCollection<com.servpp.generated.opexv11.model.BookQueue> {
    String IMPLEMENTATION = "spp.lib.SteppedOrderedMap;step=0.01;low=50.00;slots=10000";
    boolean UNIQUE = true;
    static Object orderKey(com.servpp.generated.opexv11.model.BookQueue member) { return member.getPrice(); }
    default com.servpp.generated.opexv11.model.BookQueue findByKey(Object key) { /* ... */ }
}
```

Your class may implement this interface (typed elements and `orderKey`) or be a generic class shared by several fields; the system-library classes are generic.

### The parent interface `spp.lib.SppCollection<E>`

Module `calc-engine` defines every operation S++ needs from a collection:

```java
public interface SppCollection<E> extends List<E> {
    void configure(Map<String, String> params);                  // called once after construction; the APP parameters
    void insertOrdered(E element, Function<E, ?> key, boolean unique);  // a null key appends
    boolean removeIdentity(Object element);                      // retire by object identity
    boolean containsIdentity(Object element);
    E findByKey(Object key, Function<E, ?> keyOf);               // first member in order with an equal key
    default E best()  { /* first */ }
    default E worst() { /* last */ }
    Rollback checkpoint();                                       // start recording; finish(false) restores exactly
    SppCollection<E> copy();                                     // independent copy, same members and order
}
```

The default implementation `com.servpp.calc.RingList` implements the same interface.

### How your class is loaded

The generated code asks `spp.lib.CollectionBinding.of("pkg.Class;k=v;...").create()` for the collection. It loads the class with the thread context class loader, checks that it implements `SppCollection`, calls the public no-argument constructor and then `configure(params)`. A missing class fails with `COLLECTION_IMPLEMENTATION_NOT_FOUND`; a class of the wrong type, or a constructor that throws, fails with `COLLECTION_IMPLEMENTATION_INVALID`.

### Two execution paths

|Path|Where the collection is stored|What your class does|
|---|---|---|
|Ordinary generated path (the S++ Community runtime)|In **your class**|Every insert, lookup, retirement, rollback and copy calls it|
|QService hosted push path (S++ Enterprise)|In the host's own arrays, or in the static order book (`spp.lib.RecordLadder` with one `spp.lib.RecordRing` per price level)|See the limitation below|

**Current limitation on the hosted path.** On the hosted path, custom collection bindings are not yet honoured; row-store bindings are. A class bound to a collection field is used by the ordinary path, but the hosted push unit does not use it as the storage. For a hosted domain the class only influences the layout through the capability markers `spp.lib.HotBookCapability.Ladder` and `spp.lib.HotBookCapability.Queue` (the system-library classes `SteppedOrderedMap` and `MonotonicFifoRing` carry them), and the storage is the system library's. If you need a different structure on the hosted path today, ask for a system-library class; do not rely on a custom class being called there. This section will be updated when the change that lets the hosted unit use a bound custom collection is released.

## I4 Writing a Collection Class

### The contract

1. **Type.** Implement `SppCollection<E>`. The least work is to extend `spp.lib.AbstractJournaledCollection<E>`: it already implements checkpoints, `copy`, `add`, `remove` and `findByKey`. You write `doInsert`, `doRetire`, `undoInsert`, `undoRetire` and `emptyLike`, plus `size` and `get`.
2. **Constructor.** A public constructor without arguments.
3. **Parameters.** `{ capacity: "256"; }` arrives in `configure` as the key `capacity` with the string value `256`. Validate it yourself and throw `IllegalArgumentException` with a clear reason for an unknown or invalid parameter. Parameters named `layoutXxx` are hints for the hosted record layout; an object implementation ignores them (`AbstractJournaledCollection.isLayoutHint`).
4. **Behaviour, identical to `RingList` for valid input.**
   - Iteration order is ascending by order key. Equal keys keep insertion order (FIFO). An insert without a key appends.
   - With `unique`, a duplicate key throws `IllegalStateException("PARTICIPANT_ARRAY_DUPLICATE_KEY")` and leaves the collection unchanged.
   - A null element throws `NullPointerException("PARTICIPANT_ARRAY_NULL_ELEMENT")` (the base class does this).
   - `removeIdentity` compares with `==` and returns false for a non-member.
   - `findByKey` returns the first member with an equal key, compared with `compareTo` (for `BigDecimal` the scale is ignored: `50.00` equals `50.0`).
   - After `checkpoint()`, `finish(false)` restores members and order exactly. One checkpoint at a time.
   - Parameters are performance hints and never change the result. For example, `SteppedOrderedMap` sends a price outside its grid to a sorted fallback and stays correct.
   - Input the class cannot handle must fail loudly with a coded exception, never reorder silently. `MonotonicFifoRing` does this with `SPP_COLLECTION_NOT_MONOTONIC` when a key decreases.
5. **Threads.** The class has no locks and no threads. The runtime provides concurrency and transaction isolation.

### Example: a sorted-array collection

This class keeps the members in an array ordered by key and finds the insert position by binary search. It conforms to `RingList`; `capacity` is only a sizing hint.

```java
package com.example.lib;

import java.util.ArrayList;
import java.util.Map;
import java.util.function.Function;
import spp.lib.AbstractJournaledCollection;

public final class SortedArrayCollection<E> extends AbstractJournaledCollection<E> {
    private ArrayList<E> members = new ArrayList<>();
    private Function<E, ?> keyOf;

    public SortedArrayCollection() { }

    @Override public void configure(Map<String, String> params) {
        for (var entry : params.entrySet()) {
            if (isLayoutHint(entry.getKey())) continue;
            if (!entry.getKey().equals("capacity"))
                throw new IllegalArgumentException("SortedArrayCollection: unknown parameter " + entry.getKey());
            int capacity = Integer.parseInt(entry.getValue());
            if (capacity < 1) throw new IllegalArgumentException("SortedArrayCollection: capacity must be positive");
            members = new ArrayList<>(capacity);
        }
    }

    @Override public int size() { return members.size(); }
    @Override public E get(int index) { return members.get(index); }

    /** First position whose key is greater than the given key: equal keys insert after, which keeps FIFO. */
    private int upperBound(Object key) {
        int low = 0, high = members.size();
        while (low < high) {
            int mid = (low + high) >>> 1;
            if (compare(keyOf.apply(members.get(mid)), key) <= 0) low = mid + 1; else high = mid;
        }
        return low;
    }

    @Override protected int doInsert(E element, Function<E, ?> key, boolean unique) {
        if (key == null) { members.add(element); return members.size() - 1; }
        keyOf = key;
        Object k = key.apply(element);
        int at = upperBound(k);
        if (unique && at > 0 && compare(key.apply(members.get(at - 1)), k) == 0)
            throw new IllegalStateException("PARTICIPANT_ARRAY_DUPLICATE_KEY");
        members.add(at, element);
        return at;
    }

    @Override protected int doRetire(Object element) {
        for (int i = 0; i < members.size(); i++)
            if (members.get(i) == element) { members.remove(i); return i; }
        return -1;
    }

    @Override protected void undoInsert(E element, int token) { members.remove(token); }
    @Override protected void undoRetire(E element, int token) { members.add(token, element); }

    @Override protected AbstractJournaledCollection<E> emptyLike() {
        var copy = new SortedArrayCollection<E>();
        copy.keyOf = keyOf;
        return copy;
    }

    @Override public void clear() { members.clear(); }
}
```

Bind it in APP in place of the default ring for the two book sides:

```text
bind MarketAccount.bids, MarketAccount.asks implementation "com.example.lib.SortedArrayCollection" { capacity: "256"; };
```

### Conformance test

The system library is held to one standard: `SppLibCollectionsTest` drives the default `RingList` and the candidate class with the same random sequence of operations (inserts, duplicate keys, retirements, retirements of non-members) and compares after every step all members by identity, `best`, `worst` and `findByKey`. It also checks that rollback restores the collection exactly, that `copy` is independent, and the same operations through `ParticipantCollections.boundInsert` and `boundRemove`, which is the entry point the generated code calls.

**The test ships as source only.** It is in the `spp-basic` source tree at `appframe/src/test/java/com/servpp/service/runtime/SppLibCollectionsTest.java`. There is no test jar of it (the `testing` jar of `appframe` holds only the atomic-service testing helpers). To run the system library's own test from a checkout of the source, on JDK 25:

```text
mvn -pl appframe -am -Dtest=SppLibCollectionsTest -Dsurefire.failIfNoSpecifiedTests=false test
```

To test your own class, copy the test's pattern into the `src/test` of your module. A minimal version builds both sides from the same entry point as the generated code and fails on the first difference, including the failure code:

```java
SppCollection<Item> reference = new RingList<>();
SppCollection<Item> candidate =
    CollectionBinding.of("com.example.lib.SortedArrayCollection;capacity=8").create();
// per random step:
String a = failure(() -> reference.insertOrdered(item, KEY, unique));
String b = failure(() -> candidate.insertOrdered(item, KEY, unique));   // the failure codes must match too
same(reference, candidate, where);                                      // member by member, by identity
mark.finish(commit); refMark.finish(commit);
if (!commit) same(saved, candidate, "restored");                        // rollback restores exactly
```

Run it for `unique` true and false, many seeds, and many checkpoint blocks that randomly commit or roll back. A deliberately wrong class, for example one that inserts equal keys before earlier ones, must fail this test on the first seed; if your test cannot catch that, it is too weak.

## I5 Writing a Row-Store Class

A row-store binding (`bind Type rows implementation ...`) replaces the per-object fields of a participant with columns of a class that implements `spp.lib.LongRowStore`:

```java
public interface LongRowStore {
    void configure(Map<String, String> params);   // validate yourself; IllegalArgumentException when invalid
    List<String> columns();                       // stored row fields, without the type name; valid after configure
    int capacity();
    int size();
    long[] addColumn(long initialValue);
    int tryAllocate(long initialValue);           // every word reset to initialValue; -1 when full
    void release(int position);
}
```

Requirements: a public constructor without arguments; column arrays and the positions of live rows stay unchanged for the lifetime of the row; a reused position starts from the default value in every word. The compiler instantiates and configures your class when it generates, to read `columns()` and `capacity()`, so the class must be on the compiler's class path and, at run time, on the host's. It checks what it can: each column is a scalar quantum field declared `decimal ... as long(...)`, and the slot type of a static book cannot bind rows again. Row-store bindings are honoured on the hosted path. The system-library implementation is `spp.lib.LongColumnStore`; its tests include one that compares the column store with a map of rows.

## I6 Packaging and the Order of Work

1. Put the class in its own Maven module that depends on `calc-engine` (it provides `spp.lib.*` and `com.servpp.calc.RingList`) and keep the conformance test in that module's `src/test`.
2. Add the jar to the compiler class path when you generate. This is required for row stores. Example: `java -cp spp-basic-cli-1.0-SNAPSHOT.jar:my-lib.jar com.servpp.sdk.basic.Main generate --source <sources> --output <out> --package com.servpp.generated`.
3. Put the jar on the application's run-time class path (and on the QService host's, if you use row stores there).
4. Reference the class by its fully qualified name in the APP binding.

The order of work for one optimisation:

1. **Measure one segment** (for example price-level lookup, one transfer, report encoding) on one thread with an isolated benchmark. Do not stress-test.
2. **Look for an existing item.** Check the system library `spp.lib.*` and the two reference pages first; bind it if it is there. Write your own class only otherwise.
3. **Bind in APP only.** The `.spp` files stay as they are. A parameter is a hint: changing it must not change a result.
4. **Run the conformance test** for a class of your own.
5. **Run your business tests and your request replay against the default APP and the new APP** (default is `: ring` and no row binding). All replies and the final state must match exactly. In S++ Exchange the check is identical reply bytes and an identical snapshot hash.
6. **Measure and state the hardware.** Same machine, same script, median of several runs, with the spread. Every published number carries a hardware line. If a build is slower than the previous one beyond the noise, stop and fix it before measuring on.
7. **Check** that `git diff -- '*.spp'` is empty and that each new binding is documented in the project.

## I7 What Is Not Allowed or Needed

- Do not change business logic to gain speed. If APP cannot express what you need, ask for a new APP key or system-library class.
- Settlement of fills and fees stays inside the match transaction on the matching thread. Reports may be encoded on another thread; settlement may not move.
- A class of your own must pass the conformance test and the zero-difference run. A parameter may change speed only, never a result.
- You do not need to change the compiler, set JVM switches or find a hidden mode. If an optimisation is not in the two reference pages, it does not exist.

## I8 The S++ Exchange APP, Item by Item

The S++ Exchange APP below was generated with the compiler on the current `main` of `spp-basic` (JDK 25). The business SPP is the unchanged file of the S++ Exchange model.

```text
domain opexv11;
decimal default (32,14) as long128;
decimal (18,10) as long;
decimal MarketAccount.cash, QueueItem.budget, QueueItem.qty, QueueItem.claim, QueueItem.improvement, OrderRequest.quantity, OrderRequest.budget, Position.balance, Market.quantityTick, Market.minOrder, Market.maxOrder, Fill.quantity, Fill.buyerFee, Fill.sellerFee, Remainder.quantity as long(19,10);
application opexv11App { deploy opexv11; }
push group OrderBook services recordBuy, recordSell, reconcile, cancelOrder;
check pushdown strict;
bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind MarketAccount.asks implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" { capacity: "64"; layoutCold: "QueueItem.price"; layoutColdArrays: "true"; };
bind MarketAccount.fresh : ring;
group value OrderBook Market on MarketAccount.symbol;
schedule reconcile(config, market, report) after recordBuy, recordSell;
/* quantumStore localValues { ... } and primary { ... } declare local quantum attributes and primary keys; they are not performance keys */
hosted.reconcile.fresh = single;
hosted.atomic.typedTransfers = true;     // Experimental
hosted.atomic.coalesceCredits = true;    // Experimental
bind Position rows implementation "spp.lib.LongColumnStore" { columns: "balance"; capacity: "1048576"; };
bind MarketAccount rows implementation "spp.lib.LongColumnStore" { columns: "cash"; capacity: "4096"; };
hosted.reports = tuples;
hosted.lanes.fused = true;
hosted.rollback = reverse;
```

Everything from `push group` onward is the S++ Enterprise hosted path (QService). The items and what each one relies on:

|APP item|What it does|Precondition and guarantee|
|---|---|---|
|`decimal ... as long(19,10)`; `decimal (18,10) as long`|Stores the named decimals in one 64-bit word at scale 10; a quantum transfer is one word update per side|The business declaration is unchanged. A value out of precision fails with `DECIMAL_OVERFLOW`; nothing is rounded. The base for most items below|
|`push group OrderBook ...`; `check pushdown strict`|Pushes the four quantum services to the hosted path, one market after another on one matching thread; `strict` turns pushdown warnings into generation errors|`group value OrderBook Market on MarketAccount.symbol` groups by market|
|`bind ...bids/asks implementation "spp.lib.SteppedOrderedMap" {step, low, slots}`|A price ladder: a price on the grid `low + n*step` is addressed directly|Needs `ordered by price unique`. A price off the grid is correct on the ordinary path (sorted fallback) and is rejected on the hosted static book with `PUSH_STATIC_BOOK_OFF_TICK`, never rounded. All ladders share one `step/low/slots`|
|`bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" {capacity, layoutCold, layoutColdArrays}`|One FIFO ring per price level; an insert is an append|`ordered by acceptNo` must only grow; a smaller key fails with `SPP_COLLECTION_NOT_MONOTONIC`. `layoutCold` keeps a field on the stable row; `layoutColdArrays` keeps the column positions of the cold references in arrays parallel to the ring|
|`hosted.reconcile.fresh = single`|The unordered `fresh` array becomes one hidden slot|At most one append between clears; a second one fails with `PUSH_FRESH_NOT_SINGLE`|
|`bind Position rows` and `bind MarketAccount rows` with `spp.lib.LongColumnStore`|Balances live in preallocated `long[]` columns; the row keeps only a position|Each column is a scalar quantum field declared `as long(...)`. A full store fails closed with `PUSH_ROW_COLUMNS_FULL`; it never grows silently|
|`hosted.atomic.typedTransfers = true`|Typed code for 64-bit quantum transfers on the matching thread|**Experimental.** On a measurement of its own it was neutral; `layoutColdArrays` and `hosted.rollback = reverse` depend on it|
|`hosted.atomic.coalesceCredits = true`|Sums the deferred credits of one command per row and field and settles each sum with one compare-and-set|**Experimental.** Needs `typedTransfers`. Credits stay invisible until commit and each one is precision-checked|
|`hosted.reports = tuples`|Report rows are written as fixed-size tuples, with no array of report objects|Report element types are String and 64-bit decimals only (at most four words and two strings); otherwise generation refuses. Same reply bytes and snapshot as `rows`|
|`hosted.lanes.fused = true`|Each lane service converts only the participants it reads|Needs typed lane rounds. Same order of rounds, results, replies and snapshot|
|`hosted.rollback = reverse`|Rollback is a reverse transfer, newest first, in one pass|Records (slot, signed amount) instead of old values; needs `typedTransfers`|

The keys `hosted.atomic.typedTransfers` and `hosted.atomic.coalesceCredits` are Experimental: they are not in the supported key set of Appendix H, may change or be removed, and the configuration above depends on the first of them. Do not use them in production APP without that in mind.

## I9 Measured Result

The APP above was run on the unchanged S++ Exchange business source. The numbers for the final build are published on the S++ Performance page together with their hardware. Read the appendix for the method. Read the Performance page for the figures. This keeps the numbers in one place, so the two never disagree.

## I10 Limits of This Appendix

- Hosted custom collections: see the limitation in I3.
- `hosted.atomic.typedTransfers` and `hosted.atomic.coalesceCredits` are Experimental (I8).
- The conformance test is source only; there is no ready-made test jar (I4).
- Today a custom collection class cannot provide its own hosted storage. Row stores do not have this restriction.
