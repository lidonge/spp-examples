# What's New in S++: One Spelling per Construct, Safer Lists and Restart Recovery

This note covers the changes that reached S++ Community on 10 and 11 December 2026 and the matching change in the QService space coordinator (S++ Enterprise). The [tutorial](/tutorial/) and the [SDK user guide](/sdk/user-guide/) remain the reference for exact behaviour.

## One spelling per construct

The language now has exactly one way to write each of the constructs below. The old spellings are rejected with `SPP_LEGACY_SYNTAX` or a parse error. The command `spp-migrate [--dry-run] DIR_OR_FILE...` rewrites `.spp` and `.app` files mechanically; a few constructs need a decision by a person, such as a date kept in an integer field.

| Before | Now |
| --- | --- |
| `pick xs by k = v` | `xs[k == v].one` (also `.first`, `.last`) |
| `Scenario serial s(...)` | `Scenario s(...)`; scenarios run in order by default |
| `f(Account account)`, `Account.code` in a body | `f(Account)` and `account.code`: a participant is written by its short name |
| `BigDecimal(15,2)`, `double`, `short`, `float` | `decimal(15,2)` |
| `abs(x)`, `floor(x)`, `roundHalfUp(x, 2)`, `\|a - b\|`, `x.round(2)` | `x.abs`, `x.floor`, `x.roundHalfUp(2)`, `(a - b).abs`, `x.roundHalfEven(2)` |
| `dateYear(n)`, `isGregorianDate(n)` on integer dates | a `Date` field and `d.year`, `d + 30 days`, `d.monthEnd` |
| `Status.Saved` (mixed-case enum value) | `Status.SAVED` |

```spp
quantum update moveSlip(Slip, Giving[], Receiving[]) {
    for (SlipLine line : slip.lines) {
        Giving source = givings[owner == slip.giver && kind == line.kind].one;
        Receiving target = receivings[owner == slip.taker && kind == line.kind].one;
        source.pieces -> target.pieces : line.units;
    }
}
```

## Null tests, absent lists and per-element calls

```spp
atomic calculate markGaps(Cart) {
    cart.unnoted = cart.items[note == null].length;
    cart.hasGap = cart.items[due == null].exists;
}
atomic calculate priceItem(Item) { item.amount = item.qty * 2.00; }
atomic calculate priceAll(Cart) {
    for (Item i : cart.items) { priceItem(i); }
}
atomic calculate feesByLoop(Cart) {
    for (Item i : cart.items) {
        cart.fees += i.details[kind == Kind.FEE].total.sum;
    }
}
```

- A bare name inside a filter can be compared with `null` (`xs[note == null]`). An ordinary numeric field is never null (an unset number reads `0`); only an optional `?` numeric field can be null.
- A list that a request leaves out is an empty list, also a list inside a list element, so loops and filters see no elements instead of failing.
- A calculate called for each element of a loop takes the element as an explicit argument: `priceItem(i)`.
- A total over two list levels is a loop over the outer list with a filter over the inner one. A chain through an array-valued field is not part of the language.
- An APP repository where-term may compare a column with a named `const`: `repository rows where (groupCode == HOME and sequence >= FIRST) homeFrom;`.
- Inside one `quantum update`, every read of a quantum field sees the value the position held when the command started; read the result of a transfer after the update.

## QService: space coordinator log and restart recovery (S++ Enterprise)

The QService space coordinator now writes the log of its request results to disk in the background, never once per request. After a restart it answers retries from that log, asks the spaces for the results its log had not yet flushed, and continues numbering above them. The keys `qservice.log.dir`, `qservice.log.flushMillis`, `qservice.log.payloadCapBytes`, `qservice.seq.ring`, `qservice.seq.serial`, `qservice.space.seqRing` and `qservice.lane.groups` are listed with their defaults in [chapter 20 of the book](/book/part-04-consistency-and-execution/20-quantum-execution/). One window is documented: if both space coordinators of a pair die together within one flush interval, a retry from a sender the log has never seen can be executed again.
