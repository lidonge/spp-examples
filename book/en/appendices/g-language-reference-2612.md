# Appendix G — S++ Language Quick Reference (Release 26.12 "Altair")

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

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
|Prefab function (a pure numeric rule for transfer amounts, Chapter 20)|`prefab decimal(18,2) feeWithMinimum(decimal amount, decimal rate, decimal minimum) { return max((amount * rate).roundHalfUp(2), minimum); }`|
|Scenario (front-end entry, orchestration only)|`Scenario pay(Account, Req) { findAccount by req; identify(account); transaction { updateAccount; } }`|
|Read-only scenario|`readonly Scenario showAccount(Account, Req) { findAccount by req; identify(account); }`|
|Scenario alias|`Scenario applyPromotion = flatPercentItemTotal;` exposes one atomic service of the same domain as a scenario|

Parameters are **types only**. `f(Account, Req)` is legal; the body uses the short name, which defaults to the lower-camel type name (arrays add `s`). `f(Account a)` and `f(Account, Account)` are errors: model a second participant of the same type as a Role (`take Account as Dest;`). A scenario that updates needs a `Contract` participant. A scenario cannot loop, and service and type names that differ only in the case of the first letter clash.

Scenarios are serial by default; write `Scenario parallel name(...)` only for a parallel one. Control forms inside a scenario are `if ... else`, `serial { }`, `parallel { }`, `transaction { }`, `transaction REQUIRES_NEW { } fail { }` and the guarded call `present { updateAccount; };`. A failing plain check directly inside `transaction { }` rolls it back; `present, breakTransaction;` rolls back from any depth.

Keyed reads use participant short names:

|Form|Meaning|
|---|---|
|`findAccount by req;`|The key fields flow from the participant through `take`; APP declares the primary key|
|`findX by a, b.field = CONST;`|Keys from several participants and a constant|
|`findAccount by account.code = "X";`|A literal key|
|`repository ticket where (owner.email == search.email) using records byOwner;`|APP: a query key may be a performer fact or a reference path; declare the indexes (Chapter 12)|
|`unique findAccount by req else Rej.BAD;`|Exactly one row, otherwise the named rejection|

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
|`Date`, `DateTime`|Dates use operators (G3). Literals `Date("2026-12-10")` and `Date(2026, 12, 10)`; `isDate(y, m, d)` tests parts without rejecting. `DateTime` is a UTC instant: literal `DateTime("2026-12-10T10:00:00Z")`, units `hours`, `minutes`, `seconds`, `days`; the difference of two instants is floored, a `Date` difference is truncated (Chapter 16, "Instants: DateTime")|
|`quantum long x`, `quantum decimal(16,0) x`|Changed only by `->`|
|`T[]`|Arrays of participants, numbers, Strings and enums|
|Nullable numeric field|`int? count;`, `long? quota;`, `decimal(15,2)? amount;`. APP may also declare `nullable Rate.amount, Rate.quota;`.|
|Enum member|`Rej.BAD` and `Rej(text)`. In `Enum Rej { BAD, UNKNOWN: other, MISSING: null }`, unknown codes keep their wire value and null selects `MISSING`. With only `: other`, null selects that member too. A member named `OTHER` alone has no fallback effect.|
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
|String|`s<i>` one character, `s<i:j>` from i inclusive to j exclusive, `s<:j>`, `s<i:>`, `s.length`, `a + b`, `s.isDigital`, `#s` (text as number), `s.isBlank`, `s.lower`, `s.upper`|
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

`s<i>` and `s<i:j>` are String operators (zero-based code points; out of range rejects `SPP_TEXT_RANGE`); arrays have no slice. Write a space in `s<i> == t`. `#s` rejects `SPP_TEXT_NOT_NUMBER` unless guarded by `s.isDigital`. `s.lower` and `s.upper` return the text with the ASCII letters A-Z (or a-z) converted and every other character, including accented letters, `ß` and Chinese, unchanged, as `a ~= b` ignores ASCII case only; an unset text is the empty text, as for `s.length`. A date needs a unit: `d + 5`, `5 days + d` and `d += 5 days` are errors, and string and date operators are compile errors in quantum amounts. The brackets of `xs[...]` hold a filter when the expression is boolean and a position when it is a number; a position outside the array rejects `SPP_ARRAY_RANGE`, so test `xs.length` first. `xs[i] = v` is not supported.

Absent values: `d == null` and `x != null` work, also inside a filter (`xs[note != null]`); dates accept only `==` and `!=`; an unset `boolean` is `false`; a missing number defaults to `0` unless its field has `?`, which preserves null for requests, stored rows and list literals; a list left out of a request is an empty list, never null.

## G4 Data Idioms

|Need|Write|
|---|---|
|Project a participant|`take Account as View { mapsame; }` then `View v = account;`|
|Rename or compute while mapping|`take Req as Account { String code = acctCode; }`|
|Capture and restore a scalar|`take Account as Image { mapsame; }` and `take Image as Account { mapsame; }`, then `image = account;`|
|All source facts plus your own|`take Funds as Wallet { takeall; quantum long amount; }`|
|Append a line|`page.lines += {debit: 1.00};`|
|One element by key|`items[acct == "A"].one`, or `.first` and `.last`|
|Keys from other participants|`findAccount by selection, pub;`|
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
- One update is one command and every read sees the positions as they were when it started. An earlier transfer of the same update does not change what a later statement reads. To act on the result of a transfer, read it after the update. Inside the update only transfers, the control flow that selects them, block-local variables and new rows that are transfer endpoints are allowed; any other statement is reported as `QUANTUM_UPDATE_STATEMENT` (a migration warning by default, and such a body keeps the earlier running reads). Block-local variables read their own running value, and a top-level `check(expr)` constraint is evaluated after the update's transfers are staged and before they are booked. An amount or a condition must not read a position the same update transfers (from 27.01, any position at all, transferred or not; see G8), directly or through a block-local variable: `a -> b : a / 2; a -> c : a / 2;` is ambiguous (a snapshot gives `c` half of the original, a sequential read a quarter). Amounts are parameters or results computed before the transaction (compile error `QUANTUM_AMOUNT_READS_POSITION`).
- A store that supports balance-dependent transfer amounts evaluates them against the command-start values. The typed and logical QService vote paths carry fixed deltas. A hosted (push) group always runs in primary-space mode: the primary space evaluates the expression and the other spaces apply its transfer groups, because vote mode is refused for hosted groups. Chapter 20 lists the supported amount expressions and `SPP_QUANTUM_AMOUNT_UNSUPPORTED`.
- Every debited position needs a call-site bound, `bounds { origin.cash: [0, null]; }`, where `[null, null]` means unlimited. Without it the compiler reports `SPP_QUANTUM_BOUND_REQUIRED`.
- Reads and calculations that prepare inputs run before the transaction. A calculation followed by a quantum update on the same path inside the transaction raises `CALC_BEFORE_QUANTUM` (a migration warning by default; `-Dspp.rule.CALC_BEFORE_QUANTUM=error` makes it an error).
- `SPP_XA_MULTI_DATASOURCE` reports a Community AT or XA block that requires writes through more than one data source. Use one data source or an S++ Enterprise transaction coordinator (Chapter 19).
- Two positions of one entity are two Roles of it. The same endpoint on both sides is an error; different fields of one object are fine (`origin.cash -> origin.hold`).
- Across domains the provider domain owns the position. The consumer declares a field-less role and plays it in APP, so one update moves both domains' quanta and is checked as a whole.
- A LOCAL rollback discards uncommitted changes. In split storage, recovery can require a reverse transfer for a committed quantum movement. A committed hosted push can survive failure of a mixed block (Chapter 19). A business reversal (冲正) is its own quantum update with the arrows flipped.

```spp
domain quantumdemo;
Entity Account { String code; quantum long cash; quantum long hold; }
Role Origin short origin;   Role Dest short dest;
take Account as Origin;     take Account as Dest;
Contract Transfer short transfer { long amount; }
quantum update move(Origin, Dest, Transfer) {
    origin.cash -> dest.cash : transfer.amount;
    dest.hold -> origin.hold : transfer.amount;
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

## G8 Changes in 27.01

- An amount or a condition in a quantum update may not read any quantum position, transferred or not (`QUANTUM_AMOUNT_READS_POSITION`, an error by default). In 26.12 a position the update did not transfer could be read. Compute such values before the transaction.
- A calculation before a quantum update inside a transaction is reported as `CALC_BEFORE_QUANTUM` (a warning by default, an error with `-Dspp.rule.CALC_BEFORE_QUANTUM=error`).
- A top-level `check(...)` in a quantum update is evaluated after the transfers are staged and before they are booked. A body with statements other than transfers is reported as `QUANTUM_UPDATE_STATEMENT` and keeps the earlier running reads until it is migrated.
- Every hosted (push) group runs in primary-space mode; vote mode is refused for it.
- A missing value in `.min`, `.max` or `.first.field` assigns null to an optional number and zero to an ordinary one.

---

[Appendix Contents](README.md) · [Full Book Contents](../README.md) · [Previous](f-sources-and-evidence.md) · [Next](h-app-keys-and-targets.md)
