# Chapter 16 — Calculation Rules and Collection Participants

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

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

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](15-atomic-services.md) · [Next Chapter](17-scenarios.md)
