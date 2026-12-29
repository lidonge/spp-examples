# What's New in S++ 26.12 "Altair"

S++ 26.12 was released on 2026-12-14. It is the first named release, the first long-term support (LTS) release and the first to implement a versioned language, S++ Language 1.0. This note lists what a developer will notice. Every item below is merged and documented in the [tutorial](/tutorial/), the [SDK user guide](/sdk/user-guide/) or the [book](/book/). The full list, with editions and versioning, is in the [release notes](/releases/26.12/).

## S++ is the source; Spring Boot and TypeScript are targets

The same SPP, APP and PHY can be built for three runtimes:

| Target | Command | Result |
| --- | --- | --- |
| Native S++ Community runtime | Maven build | The generated Java application used by the demos |
| Spring Boot and MyBatis | `spp build --target spring-mybatis` | A standalone Spring Boot 3.5, MyBatis and Java 21 project: controllers, services, mapper XML, schema, OpenAPI and JUnit tests translated from your `.spptest` files |
| TypeScript on NestJS and Kysely | `spp build --target ts-nest` | A standalone Node 22 project on PostgreSQL 16: Nest controllers and services, typed Kysely repositories, schema and Vitest tests |

The emitted projects are ordinary code in a widely used stack and need no S++ runtime library. Business rules still change in the S++ source, never in the generated files. A construct that a target cannot express yet is a build error that names it; the build never publishes a half-translated project. Both targets run in one process with LOCAL transactions on one database. Distributed deployment is S++ Enterprise, and asking a target for it without Enterprise fails with a diagnostic instead of falling back. See [Chapter 22](/book/) and Appendix H of the book.

## One spelling per construct

Every construct now has exactly one spelling, and `spp-migrate` rewrites `.spp` and `.app` files mechanically. The details and the before and after table are in [One Spelling per Construct, Safer Lists and Restart Recovery](/articles/whats-new-syntax-lists-recovery/).

## Sets, filters and aggregates

Membership in a constant set, filters over arrays, projections and exact aggregates are expressions, not loops. The new [set and filter operator reference](/reference/set-operators/) lists every form with a compiled example.

## Operators for text, numbers and dates

- Text: `+`, `~=`, `s.length`, `s.isDigital`, `#s`, substrings `s<i:j>` and `a in b`; see the [string operator reference](/reference/string-operators/).
- Numbers: `^` power (right-associative, `-2 ^ 2` is `-4`), `x.abs`, `x.sign`, `x.ln`, `x.roundHalfEven(2)`, `x.clamp(lo, hi)` and the constant `e`, computed as deterministic decimals. Invalid inputs such as `ln` of a non-positive number are business rejections.
- Dates: `d + 5 days`, `(b - a) / 1 day`, `d in [a, b]` and `d.monthEnd`.

## Contextual keywords

Keywords are contextual. Words such as `transaction`, `check`, `update`, `default` and `quantum` are legal names for fields, locals, enum values and arguments. Only `null`, `true` and `false` stay reserved. Generated code escapes the names, and SQL columns named like reserved words are quoted.

## Transactions and clients

With APP `ordinaryUpdates: PARALLEL`, S++ Community runs updates on disjoint participants concurrently, and the compiler warns when a check or calculation splits an update run. Business rejections keep their 4xx status.

`503 SPP_INFRA_UNAVAILABLE` means the failed step had no effect. Earlier independent commits still stand. With `503 SPP_OUTCOME_UNKNOWN`, the operation may still complete. Check the business result before resending. Verify that the scenario has duplicate protection and still retains the request record. Keep the original caller identity, `X-SPP-Request-Serial` and any idempotency key. Reusing a key alone can still run the request twice.

## All logic generated from S++

The S++ Community runtime no longer has a generic interpreting layer. Every check, calculation, update and transfer of an application is generated from its S++ source, and there is no fallback path that interprets the model at run time.

## Mixed transaction blocks in Community

One transaction can now combine quantum transfers, ordinary database updates (AT) and saga steps in one process. The compiler generates the compensation for each stage. There is no two-phase commit across databases. [Chapter 19](/book/part-04-consistency-and-execution/19-transactions/) of the book explains the stages and the recovery.

## QService (S++ Enterprise)

- **Primary/follower for order books.** Followers apply the transfer groups shipped by the primary and never match orders themselves. A success reply needs at least one follower that is live and caught up to hold the round; otherwise the result is in doubt. If the result is in doubt, check the order state before resending the command with its original key. On takeover, the successor seals the old generation from the most advanced verified copy, and a confirmed round is never left out.
- **Vote mode when spaces disagree.** A majority per transaction can no longer add up to a set of transactions that no space could legally apply. When spaces disagree, the reply waits for the correction, and a transaction whose corrected final state would break a bound is rejected. Transactions on which all spaces agree pay nothing extra. A fenced space coordinator, one that was declared dead or replaced, is refused on every operation that changes a space, and its open transactions can only end as unknown.
- **Memory-mapped primary/follower ×2.** A new deployment mode for two machines. Both write a memory-mapped log, and every transaction is answered only after the flush that covers it has completed on both (group commit, 1 ms batch window by default), so even a simultaneous power loss on both machines loses no confirmed transaction, provided each disk honours its flushes (use drives with power-loss protection). It is recommended for small and mid-size companies; enterprise SSDs with power-loss protection lower the latency.
- **TypeScript on QService.** A NestJS application built with `--target ts-nest` can settle through QService via a Java space-coordinator sidecar on the same host, over loopback TLS 1.3. This release supports one application and memory-mode spaces.

The three deployment tiers are S++ Community with PostgreSQL, QService memory mode on at least three machines across availability zones, and the memory-mapped primary/follower pair. See [Deployment options](/product/qservice/#deployment) and [Chapter 20](/book/part-04-consistency-and-execution/20-quantum-execution/).

## Upgrade notes

QService recovery images and probes use a new format (QSR v4), and the space protocol has new messages. Upgrade the primary and its followers, and each space coordinator with its spaces, together; mixed versions are not supported.

## Editions

S++ Community is open source under Apache-2.0 and contains the whole compiler. S++ Enterprise adds distributed deployment and transaction coordination. Distributed quantum execution uses QService in memory mode or Disk edition, or TCC when each domain must keep its own database. See [Editions](/editions/).
