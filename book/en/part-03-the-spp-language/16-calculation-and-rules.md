# Chapter 16 — Writing Calculations: Rounding, Collections, Numbers and Dates

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

A calculation derives candidate facts from facts that are already loaded, using formulas, conditions and loops. This chapter is a guided tour of the calculation language: rounding, the order of rules, collections and arrays, filters and totals, missing values, numbers and dates. SPP states the business arithmetic; PHY chooses how numbers are physically represented. There is no function library: text, dates and mathematics are all written with operators.

## Make Rounding a Business Rule

A line amount is the unit price times the quantity, rounded to two decimals as agreed with the customer. In `priceLine` (Chapter 15), `.roundHalfUp(2)` states that rule in the source. Rounding is a business decision: if the business has not asked for rounding, the size of a database column or a default precision must not silently change a value.

How the number is stored is a separate, physical choice. Java's BigDecimal is one option; a scaled integer is another. Even exact decimal arithmetic cannot represent every result exactly: one divided by three has no finite decimal form. So whenever a result may have more digits than its field can hold, the business must say how to round it.

A result can also declare its precision, scale and rounding mode, such as `decimal(15,0,DOWN) qualifiedUnits;`, and the calculation then uses ordinary division: the repeating quotient of 0.29 by 0.03 is computed at high precision and the assignment rounds it toward zero to 9. A calculation local can declare the mode the same way, for example `decimal(18,6,HALF_UP) rate`. If a calculation may lose fractional digits at a target that has a scale but no rounding mode, the compiler warns and uses `DOWN`. Choosing the mode in SPP keeps the business rule the same across PHY representations.

## Rules Execute in Defined Order

A calculation runs from top to bottom, like ordinary code. The pet store's quotation (`quoteOrder` in the [pricing source](../../../demos/petstore/src/main/spp/petshop/order/petshop-20-calculations.spp)) works in this order:

1. Build one order line per cart line, price it with `priceLine`, and add its amount to the subtotal.
2. Give VIP members a discount of 10 percent of the subtotal, rounded half up to two decimals.
3. Set shipping to 8, or to 0 when the subtotal minus the discount is at least 100.
4. Total = subtotal − discount + shipping, rounded half up to two decimals.

Each rule uses the facts as they are at that point. The shipping rule sees the discount because the discount was calculated first. Swap steps 2 and 3 and free shipping would be decided on the undiscounted subtotal: a different business rule.

`if`, `switch`, `while` and `for` give deterministic control flow. This is not a rule engine, where rules fire again and again whenever their conditions match, and it is not a way to call arbitrary Java. Formulas use only the supported expressions and the calls allowed between calculations.

## Collections and Internal Lines

A participant can be a one-dimensional collection, such as `Goods[]`. A query fills it; a calculation loops over it. The quotation, for example, loops over the cart lines and the goods list and builds new order lines inside the order. A calculation may change the facts of a scalar participant, but it cannot replace the participant with another object. For a collection participant, the list itself stays the same while its contents change.

The syntax accepts `Goods[][]`, but the current query, update and calculation implementations do not support collections of collections as participants. The examples use one dimension; support may be added if real demand appears.

A subtotal calculation (an illustration; the domain and type declarations are left out):

```spp
atomic calculate sumOrderLines(ShopOrder) {
    shopOrder.subtotal = 0;
    for (OrderLine line : shopOrder.lines) {
        shopOrder.subtotal += line.amount;
    }
}
```

The loop runs the lines one after another. Processing lines in parallel would need explicit per-branch results, a safe way to combine them and runtime support, so the language does not do it implicitly.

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

`a[cond]` filters an array of participants. Inside the brackets a bare name is a field of the element, `==` is the only equality, and the condition must be boolean. (When the expression in the brackets is a number instead, `xs[0]` or `xs[page.at + 1]`, it reads the element at that position, counting from 0. A position outside the array rejects with `SPP_ARRAY_RANGE`, so test `xs.length` first. Assigning to `xs[i]` is not supported.) A local variable that has the same name as an element field is a compile error; rename the local. A chain of `a[cond]` and the members below compiles to one loop with no intermediate array:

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

An array member (`length`, `first`, `last`, `exists`, `empty`, `sum`, `min`, `max`) wins over an element field of the same name. When there is no value, `.min`, `.max` and `.first.field` assign null to an optional number (`decimal(12,2)?`) and zero to an ordinary one. A supplied zero counts as a value in `.min` and `.max`. Guard with `.exists` when zero would be misleading:

```spp
if (lines[status == Status.OPEN].exists) { order.biggest = lines[status == Status.OPEN].amount.max; }
order.openTotal = lines[status == Status.OPEN].amount.sum;
```

These replace the `||` chains and search loops that a membership test or a total used to need.

## Absent Values and Nested Lists

A bare name inside a filter may be compared with `null`, so a filter can ask which elements have no text, no date or no enum value. For `decimal(12,2)? amount;`, `xs[amount != null]` selects every supplied amount, including zero. If the declaration omits `?`, a missing amount defaults to zero, so `xs[amount != null]` selects every element.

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

## Instants: DateTime

`DateTime` is a point in time in UTC with millisecond precision. It maps to `java.time.Instant` and to a `timestamp(3) with time zone` column, and it never depends on the time zone of the JVM, Node or database session. Like `Date`, it is handled with operators:

```spp
const DateTime Launch = DateTime("2026-12-10T10:00:00Z");
atomic calculate plan(Shift) {
    shift.late = shift.ends + 90 minutes;
    shift.minutes = (shift.ends - shift.starts) / 1 minute;
    shift.hours = (shift.ends - shift.starts) / 1 hour;
    shift.early = (shift.starts - shift.ends) / 1 minute;
    shift.onBreak = shift.breakAt in [shift.starts, shift.ends];
    shift.afterLaunch = shift.starts >= Launch;
    shift.day = shift.starts.date;
    shift.midnight = DateTime(shift.day);
}
```

|Form|Meaning|
|---|---|
|`DateTime("2026-12-10T10:00:00Z")`|A constant. The only text is `YYYY-MM-DDTHH:MM:SSZ` with an optional fraction of one to three digits and an upper-case `T` and `Z`; offsets, lower-case letters, a space for `T`, missing seconds and leap seconds are refused. A constant that is not an instant is a compile error|
|`DateTime(text)`, `DateTime(d)`|A run-time text (a bad one rejects with `SPP_DATETIME_INVALID`), or midnight UTC of a `Date`|
|`t + n hours`, `t - n minutes`, `t + n seconds`, `t + n days`|The instant moved by a whole number of fixed units (`n` that is not whole rejects with `SPP_DATE_AMOUNT`). There are no months or years: a month is not a fixed length|
|`(b - a) / n unit`|The whole number of units (`second`, `minute`, `hour`, `day`) between two instants, **rounded toward negative infinity**|
|`==`, `!=`, `<`, `<=`, `>`, `>=`, `t in [a, b]`|Comparison; `in` is inclusive at both ends|
|`t.date`|The UTC calendar day, as a `Date`; read calendar parts from it (`t.date.year`)|

Two rules differ from `Date`. First, the difference of two instants is floored: when `b` is 61 seconds earlier than `a`, `(b - a) / 1 minute` is `-2`, and in the example a shift of 2 hours 30 minutes 30 seconds gives `150` minutes while the same span reversed gives `-151`. A `Date` difference such as `(b - a) / 1 day` keeps its truncation toward zero, so a distance of minus one and a half days is `-1`. Second, `Date` and `DateTime` never mix implicitly: write `t.date` or `DateTime(d)`. A `const Date` cannot be built with `DateTime(...)`, nor the reverse. A result outside `0001-01-01T00:00:00.000Z` to `9999-12-31T23:59:59.999Z` rejects with `SPP_DATE_RANGE`. Write `t = t + 1 hour`; `t += 1 hour` and text concatenation with an instant are not available.

A request, a reply, a stored JSON fact (an array element, a nested participant, a `DateTime[]`) and the replayed result of an idempotent request all carry the same canonical text `YYYY-MM-DDTHH:MM:SS.SSSZ`, always with three fraction digits, on the native, Spring and TypeScript targets; a JSON number is refused. A request whose instant text is not valid is refused before the scenario runs with `SPP_DATETIME_INVALID`. Inside a filter, compare the field itself (`legs[dep >= cutoff]`); `legs[dep.date == d]` is refused, so compare an instant range (`dep >= DateTime(d) && dep < DateTime(d) + 1 day`) or test it in a loop. A repository query may use a DateTime column as a condition, and every target compares it as an instant. A DateTime cannot be a primary key, a unique index, a business number or an ordering key, and it is refused in quantum services and push groups; its column has no APP override.

## Date Literals, Enum Values and Blank Text

A date constant is written `Date("2026-12-10")` or `Date(2026, 12, 10)`. A constant that is not a calendar day is a compile error, a computed one rejects with `SPP_DATE_INVALID`, and `isDate(y, m, d)` tests the parts without rejecting. A date is never an eight-digit integer: keep the field a `Date` and use `d.year`, `d.month`, `d.day` and `d + n months`. The old integer helpers (`isGregorianDate`, `dateYear`, `dateMonth`, `dateDay`, `dateEpochDay`, `addUtcMonths`) and the text helpers `isAsciiDigits` and `parseUnsignedInteger` are reported as `SPP_LEGACY_SYNTAX`; write `s.isDigital` and `#s` for the text ones.

```spp
atomic calculate open(Clock) {
    clock.day = Date("2026-12-10");
    clock.end = Date(2026, 12, 31);
    clock.valid = isDate(clock.y, clock.m, clock.d);
}
```

An enum can carry values. Each member supplies the values as literals. Read the values through a field or an indexed array element, for example `week.days[week.n].iso`. To filter on a value carried by an enum, iterate over the elements and test the value on each element.

`BLANK` is the abstract empty text. `s.isBlank` means `s == BLANK`. The application’s read settings decide which stored values match (empty, spaces or NUL). An assignment can use `BLANK` as a conditional branch, as in `n.code = n.present ? n.memo : BLANK;`. The destination field supplies its representation.

```spp
Enum Period(int months, int days) { MONTHLY(1, 0), WEEKLY(0, 7) }
Role Plan { Period period; int months; String note; boolean blank; }
atomic calculate c(Plan) {
    plan.months = plan.period.months;
    plan.blank = plan.note.isBlank;
}
```

## Reading a Number Before It Is Assigned

A numeric local that is declared without a value, or a numeric field of an object just made with `new T()`, holds its default until it is assigned. Reading it first usually means a statement is missing. The compiler warns `SPP_NUMERIC_UNASSIGNED` and changes nothing else; any earlier assignment, even inside a branch, silences it.

## Candidate and Settled Facts

Everything a calculation produces is a *candidate*: a fact in memory that nobody else can see yet. In the pet store's paid-order cancellation, `preparePaidCancellation` sets `shopOrder.status = OrderStatus.CANCELLED` and computes the quantity to release. At that moment the order is not cancelled. It becomes cancelled only when the scenario's transaction runs the quantum update that returns the money and stock, and the ordinary update that saves the order, and commits. If the database fails before the commit, the candidate is discarded, and no other request ever sees a cancelled order whose money was not returned.

![Figure 16.1 — A calculation produces candidate facts; only the transaction's commit makes them settled and visible](../figures/part-03-the-spp-language/16-candidate-settled.svg)

*Figure 16.1 — A calculation produces candidate facts; only the transaction's commit makes them settled and visible.*

This split has two benefits. Formulas can be tested on their own, without a database. And transactions stay short, because the calculations run before the transaction opens.

The split also has a cost to keep in mind: time passes between preparation and commit. Another request may change the same order in between. Version checks on ordinary records, and bounds on quantum settlement, must prevent a prepared candidate from overwriting a newer state; Part IV explains how.

Collection bounds, the per-member limits on a quantum transfer over a list of participants, are described with quantum updates in [Chapter 15](15-atomic-services.md).

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](15-atomic-services.md) · [Next Chapter](17-scenarios.md)
