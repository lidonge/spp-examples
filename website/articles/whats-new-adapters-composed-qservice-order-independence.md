# What's New in S++: Interface Adapters, Composed QService Domains and Order-Independent Builds

> **Edition note (2026-12-06):** the open-source SDK called “basic” here is now **S++ Community**; the commercial edition is **S++ Enterprise** (see [editions](/editions/)). Since the 26.12 edition split, the QService client, several domains on one QService (`UNIFIED_SERVICE`) and multi-process deployment are S++ Enterprise features. Interface adapters, `openApiClient`, multi-take roles, order-independent compilation and the runtime caching described below remain in S++ Community. The rest of this article is unchanged.

This note follows [the previous summary](/articles/whats-new-qservice-bounds-committed-reads/) and covers the changes that reached the public basic SDK on 29 and 30 November 2026. It describes the SDK at the time of writing; the [tutorial](/tutorial/) and [SDK user guide](/sdk/user-guide/) remain the reference for exact behaviour.

## Several takes of one role are joint when supplied together

A role can declare several `take` clauses. Takes whose participants a request supplies together are now treated as joint; a request that supplies only one take's participants selects that take; an exactly declared joint take wins over the others. Hydrating a stored role row keeps the performer binding the request supplied, so a role found by key no longer fails with `ROLE_PERFORMER_VARIANT_INVALID`. Roles with a single take are unaffected: their facts stay independent of the performer.

A role that was never found and never filled is not materialized. Before this fix its empty facts were written back onto the performers it shares with sibling roles, and a later find of a sibling could see a missing key and fail with a false not-found result. [Chapter 14](/book/part-03-the-spp-language/14-take/) states the rule.

## Interface technology lives in APP and PHY

A front-end scenario stays business behavior. Its HTTP method, path, query parameters, wire names and the status of a business rejection are declared in APP:

```app
@parameter(path="{id}/Deposit/Initiate", method="POST")
@payload(request  = "order.facilityId=path.id, order.amount=body.Deposit.Amount",
         response = "Reference=deposit.depositId, Deposit.Amount=deposit.amount")
{ initiateDeposit; }

@rejectionStatus(FACILITY_NOT_FOUND="404", FACILITY_NOT_ACTIVE="409", fallback="400") { }
```

`@parameter` selects GET, POST, PUT, PATCH or DELETE (PUT when absent), `@payload` maps path, query and body names to participant fields and back, and `@rejectionStatus` maps the rejection codes of a domain to HTTP statuses. Unknown participants or fields, an unmapped path placeholder and a body source on GET or DELETE are compile errors. The generated OpenAPI carries the methods, query parameters and rejection statuses, and `appframe` ships a dispatcher that serves them; a production host only calls its `handle` method.

For calls to other REST services the PHY declares `adapter openApiClient` on a `remote` atomic. The service is unchanged in SPP and APP. `send` and `receive` map participant fields to path, query and body names, `status` turns codes such as 404 into a business outcome (an absent party, or a named rejection), and bearer tokens, idempotency headers, retries and timeouts are configuration. Money now travels as a plain decimal with its scale preserved, so 120.00 stays 120.00 instead of turning into `1.2E+2`. Publishing events from committed flow is a design note in the SDK documentation and is not built. See [chapter 22](/book/part-04-consistency-and-execution/22-generation-and-runtime/).

## Several domains on one QService

Domains whose quantum stores resolve to the same QService endpoint, namespace and protocol are no longer reported as a distributed transfer. The application binds `quantum { system: UNIFIED_SERVICE; ... }` in every deploying environment, and the transaction reaches the service as one command covering the stores it touches. A consumer domain whose quantum roles are all played by other domains declares no store. Stores on different services are still reported as not yet supported.

Around that:

- The client uses the service's invocation bounds and committed reads. A bound rejection carries the same code, `QUANTUM_BOUND_REJECTED`, as in a local deployment, and a service without the capability still refuses a scenario with bounds. The bounds rules themselves are unchanged and described in [chapter 20](/book/part-04-consistency-and-execution/20-quantum-execution/).
- Quantum facts of repository objects are read through the committed read, and a position is opened, idempotently, after the owner object commits, so a composed application needs no provisioning code in its technical layer.
- The unified store keeps the quantum definitions of every domain. An attribute declared by several domains must be declared identically, or deployment fails with `QUANTUM_DEFINITION_CONFLICT` naming both domains.
- A play that moves no quantum needs no coordinator in any transaction mode; it is a read of the provider record in the consumer transaction.

## Compilation no longer depends on file order

Validation and generation used to run per domain in one loop, so a provider that sorted before its consumers could fail with a misleading "requires APP primary-key fields" error, and mutual plays were impossible. All domains are now validated before any is generated, tables are matched to participant types by name, and APP files are compiled in two passes so a scope may name tables from a later file. One domain's tables and scope can be split over several APP files; a duplicate table, a business type mapped by two tables or a service declared twice names both declaring files.

## Runtime hot path

The scenario call path no longer repeats work whose answer cannot change: bean property descriptors and per-class reflective lookups are cached per class, and the framework no longer describes every registered service on each call. There is no semantic change. The commit messages report a warm loop of the BIAN proof-of-concept deposit scenario rising from 21.6 to about 260 deposits per second over the series, measured with the harness added to the SDK repository in the same range. Treat these as the authors' single-machine observations, not a benchmark of your workload.

## What has not changed

The language surface of SPP is the same, and every item above is configuration or tool behaviour behind it.
