# What's New in S++ 26.12 "Altair"

S++ 26.12 is the first named release, the first long-term support (LTS) release and the first to implement a versioned language, S++ Language 1.0. This note lists what a developer will notice. Every item below is merged and documented in the [tutorial](/tutorial/), the [SDK user guide](/sdk/user-guide/) or the [book](/book/). The full list, with editions and versioning, is in the [release notes](/releases/26.12/).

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

With APP `ordinaryUpdates: PARALLEL`, S++ Community runs updates on disjoint participants concurrently, and the compiler warns when a check or calculation splits an update run. Clients retry on `503 SPP_INFRA_UNAVAILABLE` and `503 SPP_OUTCOME_UNKNOWN` with the same request key, while business rejections keep their 4xx status.

## Editions

S++ Community is open source under Apache-2.0 and contains the whole compiler. S++ Enterprise adds distributed deployment, QService and the high-performance central quantum store. See [Editions](/editions/).
