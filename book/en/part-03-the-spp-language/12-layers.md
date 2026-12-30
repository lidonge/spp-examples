# Chapter 12 — Responsibilities of SPP, APP and PHY

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

S++ separates business from technology, and technical logic from physical implementation. Each S++ domain is written in three kinds of source file:

- **SPP** (`.spp` files) defines the business: participants, roles, contracts, calculations, checks, scenarios and transaction boundaries.
- **APP** (`.app` files) declares the technical contracts needed to run that business: how roles map to tables, which entity plays which role, how the domains are deployed.
- **PHY** (`.phy` files) supplies the physical resources for one environment: the database connection, the quantum store, the adapters.

Every file starts with the line `domain name;`, so the three files of one domain belong together.

## A Complete Minimal Domain

The smallest useful example is a ledger that moves cash between two accounts. Here are all three files. Together they compile and run.

The business file:

```spp
domain ledger;
Entity Account { String code; String owner; quantum long cash; quantum long hold; }
Role Origin short origin;   Role Dest short dest;
take Account as Origin;     take Account as Dest;
Contract Transfer short transfer { long amount; }
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.hold -> origin.hold : transfer.amount;      // a second leg is a second transfer
}
Scenario transferCash(Origin, Dest, Transfer) {
    transaction { move bounds { origin.cash: [0, null]; dest.hold: [0, null]; }; }
}
```

It says: there are accounts with two quantum amounts; in a transfer, one account plays Origin and another plays Dest; a transfer moves the agreed amount of cash from origin to destination, and the same amount of "hold" back the other way; the front end can call `transferCash`, which runs that move in one transaction and refuses to let either debited amount go below zero. Nothing here mentions tables, SQL or connections.

The technical file:

```app
domain ledger;
application basicLedger { environment develop { deploy ledger; transactions { mode: LOCAL; resource: ledgerResource; } } }
tables entities { table ACCOUNT(Account) { primarykey(Account.code); index byOwner(Account.owner); } }
transactions { default at resource ledgerResource; }
scope { local { repository account where (code == account.code) using records findAccount; } }
play Origin by ledger.Account { code = code; cash = cash; hold = hold; }    // role played by an entity (here, or provider.Entity)
play Dest by ledger.Account { code = code; cash = cash; hold = hold; }
```

It says: in the `develop` environment, deploy this domain with local transactions on a logical resource called `ledgerResource`; store accounts in a table `ACCOUNT` keyed by `code`, with an index on the owner; find an account by its code; and both roles, Origin and Dest, are played by the Account entity. `ledgerResource` is only a name here. APP does not say which database it is.

The physical file:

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

It says: in `develop`, the logical resource `ledgerResource` is an in-memory H2 database reached through JDBC, and the quantum store keeps its journal and values in two tables of that database. Moving to PostgreSQL in production means writing another PHY environment. The SPP file does not change, and neither does the APP file unless the mapping itself changes.

![Figure 12.1 — The three files of the ledger domain, linked by names: SPP roles are bound in APP, and APP's logical resource is made physical in PHY](../figures/part-03-the-spp-language/12-three-layers.svg)

*Figure 12.1 — The three files of the ledger domain, linked by names: SPP roles are bound in APP, and APP's logical resource is made physical in PHY.*

## Who Owns Which Layer

| Layer | Content | Primary responsibility |
|---|---|---|
| SPP | Buyer, merchant, agreement, qualifications, amounts and transaction boundaries | Business developers, or requirements specialists who know the language |
| APP | Storage mappings, role players, interfaces and technical contracts | Technical developers and integrators |
| PHY | Databases, endpoints, resources and physical representations | Operators, with adapters supplied by technical developers |

A membership discount belongs in SPP. SQL, transport protocols and the integration of an external system do not. Requirements specialists who know the language can write business models that compile; technical developers connect their roles and contracts to real systems.

APP also organizes duplicate-request protection, numbering, logical resources and the deployment of domains. PHY selects databases, protocols, numeric representations, endpoints and runtime resources. A new protocol or representation may first need an adapter written by a developer before PHY can select it.

APP mappings can fix part of a selection in the declaration. A repository where-term may compare a column with a named constant of the column's type instead of a parameter field:

```text
repository rows where (groupCode == HOME and sequence >= FIRST) homeFrom;
```

with `const String HOME = "H";` and `const int FIRST = 2;` declared in the SPP source. The constant may be a string, a number or a boolean. It cannot be used with `in`, and there is no inline literal: declare a named `const`.

A where-term may also name a fact of a role's performer, or follow a reference from one participant to another. Suppose a `Member` role plays a `Person` entity (`take Person as Member { mapsame; }`), so the member stores only its code and the current email belongs to the person, and a `Ticket` contract has an `owner` of type `Member`. Two queries find rows by those facts:

```text
repository member where (email == search.email) using records byEmail;
repository ticket where (owner.email == search.email) using records byOwner;
```

The first finds a member by the performer's indexed email. The second follows the ticket's owner to the member and then to the same person; a longer path such as `member.account.number` follows two declared foreign keys. Every step must be single-valued. A missing link matches nothing, and an unknown path, an ambiguous performer or a missing key mapping is the compile error `QUERY_COLUMN_UNKNOWN`. The tables beside it declare the keys that make the lookup indexed:

```text
tables entities { table PEOPLE(Person) { primarykey(Person.code); unique index byContact(Person.email); } }
tables contracts {
    table TICKETS(Ticket) {
        primarykey(Ticket.number);
        foreignkey(Ticket.owner) references Member;
        index byAssignee(Ticket.owner);
    }
}
```

Declare an index on the table that owns the final fact (`Person.email`) and on each referencing foreign key or mapped performer key, unless the primary key or another declared index already supplies the leading columns; a missing prefix is `QUERY_NOT_INDEXED` or `QUERY_RANGE_ORDER`. Joined keys accept `==` and `in`; range and tuple bounds stay on the result table. The result rows keep the ordering, limit and read revision of the result table, so a later update or delete of a found row is checked against the revision that was read. The native runtime and the Spring target support local foreign keys and mapped performer keys (the native runtime also a cross-domain reference on the same database); the TypeScript Nest target also supports them (equality and `in`, emitted as correlated subqueries). An external or independent performer path in a joined predicate stays with the native runtime, and the TypeScript target stops with `TS_TARGET_UNSUPPORTED` for it.

## Drawing the Line: Three Examples

- **Order numbers.** A number that the buyer sees and quotes on the phone has business use, so it can belong to SPP. An internal storage key, used only by the database, is supplied by the compiler and the runtime. The business model does not declare a technical ID for it.
- **Rounding.** "Round the line amount half up to two decimals" is a business rule, so it is written in SPP. Whether the number is stored as a decimal column or as a scaled integer is physical, so it belongs to APP and PHY.
- **Payment.** SPP states that the buyer's wallet goes down by 100 and the merchant's cash goes up by 100, and that an order receipt results. APP organizes storage and integration and picks an execution that honors the transaction boundary. PHY supplies the actual database and quantum store.

## Deterministic Generation and Review

The compiler, the code generators and the runtime derive the repetitive code from these declarations: models, mappings, query and save integration, interfaces and storage. With the same source, configuration and tool version, the output is the same. Humans and AI therefore maintain much less implementation code by hand.

Each group reviews its own layer. Business specialists check roles, formulas, conditions and settlement results against the requirements. Technical developers check mappings and adapter guarantees. Operators check resources and configuration. An AI assistant can change only the layer concerned, instead of regenerating business and infrastructure code mixed together.

Generation does not prove that the business is right, or that an adapter keeps its promises. Requirements, exceptions, expected results and real execution still need testing, and a change in the toolchain needs its own review.

## Locate a Change in Its Layer

A new membership discount changes an SPP calculation. A new customer system changes the APP mapping and integration. A new production database or endpoint changes PHY.

The following chapters introduce the SPP source forms one by one. Part V, Chapters 23 to 27, extends the benefits of the separation to technical services for performance, security, reliability and governance.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](../part-02-service-cooperation/11-deployment-granularity.md) · [Next Chapter](13-business-models.md)
