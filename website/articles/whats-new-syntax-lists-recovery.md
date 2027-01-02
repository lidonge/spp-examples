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

With `qservice.log.dir` configured, the space coordinator writes sender-sequence records to disk in the background. Only serials matching `qservice.seq.serial` qualify. The default is `off`. Ordinary string keys have no restart protection from these files. On restart the space coordinator can answer retries from retained records and uses the spaces’ sequence numbers to resume numbering. A sender whose first commands all fell in the unflushed tail may be unknown to the recovered log. A retry can then run again. See [Chapter 20](/book/part-04-consistency-and-execution/20-quantum-execution/) for the settings and the role of the standby.
