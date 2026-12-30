# What's New in S++ Community: Order-Key Checks, Stored Collection Guards, Local Idempotency and Route Fixes

These changes reached the public spp-basic repository between 19 and 23 December 2026. They belong to S++ Community and do not change the S++ business language. The [SDK user guide](/sdk/user-guide/) and the [technical services manual](/sdk/technical-services/) were refreshed for them.

## New compile-time checks

Several mistakes that used to compile and misbehave at run time now stop the build with a named diagnostic.

- **`ORDER_KEY_ASSIGNED`.** The order key of an element is fixed while the element is in an ordered collection. Assign it in one body as `xs -= x; x.key = k; xs += x;`, or on a new element before it is added. Any other assignment to the key of an element that may be in an ordered collection is a compile error. A participant fact assigned through a path (`p.f = v;`) is a known limitation that the check does not see.
- **`STORED_COLLECTION_OWNER_UNSUPPORTED`.** A stored member collection (members kept in their own table) is written only through the parameter that owns it, with `+=` and `-=`. Writing it through an array element, a local, a loop variable, a longer path or a Role is refused for now.
- **`RESIDENT_SOURCE_MISSING`.** In an explicit APP `schedule`, a keyed quantum participant that is not a trigger parameter needs an explicit source line such as `group value Book Reserve on Group.ordinary;`. The old implicit lookup by type is removed, with or without a push group. The error names the line to add.
- **`PLAY_COLLECTION_FIELD_UNSUPPORTED`.** A field-less role played from another domain does not inherit a collection whose element type the consumer domain does not declare. Read it through a service of the owner domain. Plays inside one domain are unchanged.
- **`MEMBER_KEY_NOT_UNIQUE_ACROSS_OWNERS`.** With a system-wide member key (`number(...)` or an APP key) the key alone identifies the member row, so attaching a different member whose key is already linked under another owner is refused with this code. A member read from storage in the same call is never refused. On the default member table the key is unique per array and owner (the `SPP_OWNER` column), so two owners may use the same key.
- **`APP_MEMBER_NUMBER`.** `number(Role.field, "P")` belongs on the service that appends the member (`x.coll += m`), not on the implicit `update<Role>`.

## A `take` used as a value copies

`dup = src;` and `Dup copy = src` now copy array, list and model facts by value on the native, Spring MyBatis and TypeScript targets. Changing the copy never changes its source. This is about `take` used as a value. A Role played by `take` still shares the collections of the player row.

## Local scenario idempotency and scenario interception

An APP `idempotency key` on a scenario is now enforced on entry by the native, Spring MyBatis and Nest targets, without a technical HTTP header. The key is checked once, before the first read and outside the source transactions. Reusing a key returns the declared duplicate result (`REQUEST_DUPLICATE` by default, or a code chosen with `@idempotencyResult(onDuplicate=...)`), and a blank key returns `REQUEST_KEY_REQUIRED`. This returns a result code. It does not replay the original response. Receipts are kept in a `SPP_ORDER_KEYS` table for a window that defaults to the APP request retention or three days. The manual `docs/local-order-keys.md` in spp-basic has the settings and recovery rules.

Native Java and Spring MyBatis can also bind a technical service to a scenario entry with the same APP `intercept` declaration used for services: `before`, `after` and `failure` phases, where a `before` hook can complete the call with its own response or business refusal. TypeScript/Nest reports a custom scenario hook as pending at compile time.

## HTTP behaviour

- A request body the server cannot decode (bad JSON, an unknown enum code) is answered `400` on the native, Spring and TypeScript targets. It is not retriable; fix the request. A `503` still means infrastructure.
- A table keyed through a reference (for example a cart keyed by its buyer) now gets its path variable bound, so a read such as `GET /carts/{buyerMembershipNumber}` carries no request body. Two keys with the same name no longer produce a repeated placeholder. An APP path that uses a dotted placeholder or one that two keys share is a compile error.
- The tutorial preview is a plain `GET /ledger/preview` and the reply is `{"facts":{"amount":14}}`. The tutorial sample README was updated.

## Generated main and tests

- For an application whose services take runtime resources (APP `repository` or `persist` rules), or that declares a transaction coordinator or a proceeding technical service, the generated native `<App>Application.main` now boots the local runtime on the PHY datasource and serves the routes itself. No hand-written host class is needed.
- In a native test, repeating `given Entity key { ... }` replaces the earlier quantum value on the local journal. Against a quantum service an equal repeat does nothing and a different value is reported as `QUANTUM_FIXTURE_REPLACEMENT_UNSUPPORTED`.
- When the quantum access adapter a test runs against exposes no test evidence, `expect transfer` and `expect journal count` fail with `QUANTUM_TEST_EVIDENCE_UNAVAILABLE`. The conservation check is skipped, and the runner prints a notice.

## Removed and corrected

- The APP `pushdown ... to ...` form (hosted calculate) is removed. Hosted push groups remain an S++ Enterprise feature, and the open command line no longer lists `calc deploy` and `prefab deploy`.
- **Correction to the December 19 article.** Bounded optimistic retry replays a step only after `PERSISTENCE_VERSION_CONFLICT` (and, for a step that ends at a quantum transfer, the transfer's own `QUANTUM_BOUND_REJECTED`). An insert rejected with `PERSISTENCE_ALREADY_EXISTS` ends the step without replaying its reads or hooks. The earlier statement that duplicate keys are also retried no longer holds.
