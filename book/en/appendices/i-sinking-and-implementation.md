# Appendix I — Moving Work into APP: Writing Implementation Classes (Worked Example: S++ Exchange)

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

This appendix is for developers who write business SPP and APP and may write Java, but who do not have the compiler source. It shows how to make a domain faster by changing only APP and, where needed, one Java class of your own. The worked example is the matching engine of S++ Exchange, rebuilt from the open-source OPEX exchange (Chapter 38; source in the public repository `lidonge/opex2spp`).

## I1 The Principle

**The platform hides no optimisation inside the compiler.** Every optimisation is an explicit, documented APP item, either a key (`hosted.reports = tuples;`) or a binding (`bind ... implementation "Class" { ... };`). With the item omitted, the generated code is byte-identical to the code without it. The compiler selects a fast path by a capability a class declares, never by a class name or a business field name. The optimisation keys and bindings are listed in [Appendix H](h-app-keys-and-targets.md); the repository reference pages are `docs/reference/app-performance-keys.md` and `docs/reference/app-collection-bindings.md` in the S++ Community source (`spp-basic`).

Three rules follow for the person doing the work:

1. **Business SPP does not change for speed.** SPP says who transfers what to whom and in which order. How an ordered collection is stored, or whether a balance lives in an object or in a `long[]` column, is technical and is decided in APP. After any tuning, `git diff -- '*.spp'` must be empty.
2. **Only do what the SPP semantics allow.** `BookQueue[] bids ordered by price unique;` promises order by `price` and unique prices. Any structure that gives the same results as the default for valid input is allowed: an array grid, a skip list, a ring. A 64-bit decimal (`as long(P,S)`) never rounds; a value outside its precision fails with `DECIMAL_OVERFLOW`.
3. **A class you write must prove it is the same.** It passes the conformance test against the default implementation (I4) and a zero-difference run of your own business tests (I6).

"Sinking" means taking a technical concern out of the business code and placing it in an implementation that APP references. The concerns sunk in S++ Exchange are the order-book data structure (price ladder and FIFO queues), the column storage of balances, the rollback method and the report encoding. S++ has no `implement` keyword; in this appendix "implement" means writing a Java class and naming it with the APP keyword `implementation`.

## I2 The Business Source Stays As It Is

The S++ Exchange model declares only what the business needs:

```text
Entity MarketAccount short market {
    String(16) symbol;
    quantum decimal(32,14) cash;
    Position baseFee;
    Position quoteFee;
    BookQueue[] bids ordered by price unique;
    BookQueue[] asks ordered by price unique;
    QueueItem[] fresh;
}
Role BookQueue {
    decimal(18,10) price;
    QueueItem[] items ordered by acceptNo;
    retire when items.length == 0;
}
Role Position short pay {
    String(64) account;
    String(64) trader;
    quantum decimal(32,14) balance;
}
```

Trades and fees are quantum transfers in the same transaction as the match. For example `ask.qty -> bid.qty : q;` and `bid.claim -> market.baseFee.balance : buyerFee;`. They stay on the matching thread whatever the storage. The default APP binds every collection to the default ring:

```text
bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
bind MarketAccount.fresh : ring;
```

## I3 What the Compiler Generates and How a Class Is Bound

### Syntax

```text
bind Owner.field[, Owner.field2 ...] : ring;
bind Owner.field[, ...] implementation "pkg.Class" { key: "value"; ... };
bind Type rows implementation "pkg.Class" { key: "value"; ... };
```

The first form is the default ring. The second binds a collection. The third binds the row store of a participant type. The values in the braces are strings that the compiler does not interpret; they reach your class unchanged. Binding one field twice is a compile error.

### The generated interface

For each collection field bound with `implementation`, the compiler generates `<package>.<domain>.collection.<Owner><Field>Collection`. For `MarketAccount.bids` it is:

```java
public interface MarketAccountBidsCollection
        extends spp.lib.SppCollection<com.servpp.generated.opexv11.model.BookQueue> {
    String IMPLEMENTATION = "spp.lib.SteppedOrderedMap;step=0.01;low=50.00;slots=10000";
    boolean UNIQUE = true;
    static Object orderKey(com.servpp.generated.opexv11.model.BookQueue member) { return member.getPrice(); }
    default com.servpp.generated.opexv11.model.BookQueue findByKey(Object key) { /* ... */ }
}
```

Your class may implement this interface (typed elements and `orderKey`) or be a generic class shared by several fields; the system-library classes are generic.

### The parent interface `spp.lib.SppCollection<E>`

Module `calc-engine` defines every operation S++ needs from a collection:

```java
public interface SppCollection<E> extends List<E> {
    void configure(Map<String, String> params);                  // called once after construction; the APP parameters
    void insertOrdered(E element, Function<E, ?> key, boolean unique);  // a null key appends
    boolean removeIdentity(Object element);                      // retire by object identity
    boolean containsIdentity(Object element);
    E findByKey(Object key, Function<E, ?> keyOf);               // first member in order with an equal key
    default E best()  { /* first */ }
    default E worst() { /* last */ }
    Rollback checkpoint();                                       // start recording; finish(false) restores exactly
    SppCollection<E> copy();                                     // independent copy, same members and order
}
```

The default implementation `com.servpp.calc.RingList` implements the same interface.

![Figure I.1 — How an implementation class replaces a collection without touching the S++](../figures/appendices/i-binding-path.svg)

*Figure I.1 — How an implementation class replaces a collection without touching the S++.*

### How your class is loaded

The generated code asks `spp.lib.CollectionBinding.of("pkg.Class;k=v;...").create()` for the collection. It loads the class with the thread context class loader, checks that it implements `SppCollection`, calls the public no-argument constructor and then `configure(params)`. A missing class fails with `COLLECTION_IMPLEMENTATION_NOT_FOUND`; a class of the wrong type, or a constructor that throws, fails with `COLLECTION_IMPLEMENTATION_INVALID`.

### Two execution paths

|Path|Where the collection is stored|What your class does|
|---|---|---|
|Ordinary generated path (the S++ Community runtime)|In **your class**|Every insert, lookup, retirement, rollback and copy calls it|
|QService hosted push path (S++ Enterprise)|In the static order book (`spp.lib.RecordLadder` with one `spp.lib.RecordRing` per price level) for hot-book classes; in **your class** for any other bound `SppCollection`; otherwise in the host's own arrays|See the hosted path rules below|

**The hosted path.** A collection bound with `bind X.f implementation "Class"` takes effect on the hosted push path. The capability markers `spp.lib.HotBookCapability.Ladder` and `spp.lib.HotBookCapability.Queue` (carried by the system-library classes `SteppedOrderedMap` and `MonotonicFifoRing`) still select the static order book. A collection bound to any other class (a class that implements `spp.lib.SppCollection` and has no hot-book marker) is stored in an instance of that class:

- The generated hosted unit names the binding and the host builds the array from it, exactly as the ordinary path does.
- Members are ordered by the declared key, first in first out among equal keys. One checkpoint per command makes a failed command roll the collection back.
- A bound array serves no key lookup, so generated range reads fall back to their filter. This costs speed, never results. A class that wants the speed of the static book implements the capability markers.
- A unit with such a binding runs on the host's generic engine, not the fast engine.

The compiler fails with `PUSH_COLLECTION_BINDING_UNSUPPORTED`, never a silent default, when:

- the class is not on the compiler classpath;
- the class does not implement `SppCollection`;
- the class has no public no-argument constructor, or rejects its parameters;
- the group also needs the host's fast engine: a static book, `hosted.atomic.typedTransfers`, `hosted.lanes.fused`, `hosted.rollback = reverse`, `hosted.reports = tuples` or a bound row store.

With no such binding the generated unit is byte-identical to the unit without it.

## I4 Writing a Collection Class

### The contract

1. **Type.** Implement `SppCollection<E>`. The least work is to extend `spp.lib.AbstractJournaledCollection<E>`: it already implements checkpoints, `copy`, `add`, `remove` and `findByKey`. You write `doInsert`, `doRetire`, `undoInsert`, `undoRetire` and `emptyLike`, plus `size` and `get`.
2. **Constructor.** A public constructor without arguments.
3. **Parameters.** `{ capacity: "256"; }` arrives in `configure` as the key `capacity` with the string value `256`. Validate it yourself and throw `IllegalArgumentException` with a clear reason for an unknown or invalid parameter. Parameters named `layoutXxx` are hints for the hosted record layout; an object implementation ignores them (`AbstractJournaledCollection.isLayoutHint`).
4. **Behaviour, identical to `RingList` for valid input.**
   - Iteration order is ascending by order key. Equal keys keep insertion order (FIFO). An insert without a key appends.
   - With `unique`, a duplicate key throws `IllegalStateException("PARTICIPANT_ARRAY_DUPLICATE_KEY")` and leaves the collection unchanged.
   - A null element throws `NullPointerException("PARTICIPANT_ARRAY_NULL_ELEMENT")` (the base class does this).
   - `removeIdentity` compares with `==` and returns false for a non-member.
   - `findByKey` returns the first member with an equal key, compared with `compareTo` (for `BigDecimal` the scale is ignored: `50.00` equals `50.0`).
   - After `checkpoint()`, `finish(false)` restores members and order exactly. One checkpoint at a time.
   - Parameters are performance hints and never change the result. For example, `SteppedOrderedMap` sends a price outside its grid to a sorted fallback and stays correct.
   - Input the class cannot handle must fail loudly with a coded exception, never reorder silently. `MonotonicFifoRing` does this with `SPP_COLLECTION_NOT_MONOTONIC` when a key decreases.
5. **Threads.** The class has no locks and no threads. The runtime provides concurrency and transaction isolation.

### Example: a sorted-array collection

This class keeps the members in an array ordered by key and finds the insert position by binary search. It conforms to `RingList`; `capacity` is only a sizing hint.

```java
package com.example.lib;

import java.util.ArrayList;
import java.util.Map;
import java.util.function.Function;
import spp.lib.AbstractJournaledCollection;

public final class SortedArrayCollection<E> extends AbstractJournaledCollection<E> {
    private ArrayList<E> members = new ArrayList<>();
    private Function<E, ?> keyOf;

    public SortedArrayCollection() { }

    @Override public void configure(Map<String, String> params) {
        for (var entry : params.entrySet()) {
            if (isLayoutHint(entry.getKey())) continue;
            if (!entry.getKey().equals("capacity"))
                throw new IllegalArgumentException("SortedArrayCollection: unknown parameter " + entry.getKey());
            int capacity = Integer.parseInt(entry.getValue());
            if (capacity < 1) throw new IllegalArgumentException("SortedArrayCollection: capacity must be positive");
            members = new ArrayList<>(capacity);
        }
    }

    @Override public int size() { return members.size(); }
    @Override public E get(int index) { return members.get(index); }

    /** First position whose key is greater than the given key: equal keys insert after, which keeps FIFO. */
    private int upperBound(Object key) {
        int low = 0, high = members.size();
        while (low < high) {
            int mid = (low + high) >>> 1;
            if (compare(keyOf.apply(members.get(mid)), key) <= 0) low = mid + 1; else high = mid;
        }
        return low;
    }

    @Override protected int doInsert(E element, Function<E, ?> key, boolean unique) {
        if (key == null) { members.add(element); return members.size() - 1; }
        keyOf = key;
        Object k = key.apply(element);
        int at = upperBound(k);
        if (unique && at > 0 && compare(key.apply(members.get(at - 1)), k) == 0)
            throw new IllegalStateException("PARTICIPANT_ARRAY_DUPLICATE_KEY");
        members.add(at, element);
        return at;
    }

    @Override protected int doRetire(Object element) {
        for (int i = 0; i < members.size(); i++)
            if (members.get(i) == element) { members.remove(i); return i; }
        return -1;
    }

    @Override protected void undoInsert(E element, int token) { members.remove(token); }
    @Override protected void undoRetire(E element, int token) { members.add(token, element); }

    @Override protected AbstractJournaledCollection<E> emptyLike() {
        var copy = new SortedArrayCollection<E>();
        copy.keyOf = keyOf;
        return copy;
    }

    @Override public void clear() { members.clear(); }
}
```

Bind it in APP in place of the default ring for the two book sides:

```text
bind MarketAccount.bids, MarketAccount.asks implementation "com.example.lib.SortedArrayCollection" { capacity: "256"; };
```

### Conformance test

The system library is held to one standard: `SppLibCollectionsTest` drives the default `RingList` and the candidate class with the same random sequence of operations (inserts, duplicate keys, retirements, retirements of non-members) and compares after every step all members by identity, `best`, `worst` and `findByKey`. It also checks that rollback restores the collection exactly, that `copy` is independent, and the same operations through `ParticipantCollections.boundInsert` and `boundRemove`, which is the entry point the generated code calls.

**The test ships as source only.** It is in the `spp-basic` source tree at `appframe/src/test/java/com/servpp/service/runtime/SppLibCollectionsTest.java`. There is no test jar of it (the `testing` jar of `appframe` holds only the atomic-service testing helpers). To run the system library's own test from a checkout of the source, on JDK 25:

```text
mvn -pl appframe -am -Dtest=SppLibCollectionsTest -Dsurefire.failIfNoSpecifiedTests=false test
```

To test your own class, copy the test's pattern into the `src/test` of your module. A minimal version builds both sides from the same entry point as the generated code and fails on the first difference, including the failure code:

```java
SppCollection<Item> reference = new RingList<>();
SppCollection<Item> candidate =
    CollectionBinding.of("com.example.lib.SortedArrayCollection;capacity=8").create();
// per random step:
String a = failure(() -> reference.insertOrdered(item, KEY, unique));
String b = failure(() -> candidate.insertOrdered(item, KEY, unique));   // the failure codes must match too
same(reference, candidate, where);                                      // member by member, by identity
mark.finish(commit); refMark.finish(commit);
if (!commit) same(saved, candidate, "restored");                        // rollback restores exactly
```

Run it for `unique` true and false, many seeds, and many checkpoint blocks that randomly commit or roll back. A deliberately wrong class, for example one that inserts equal keys before earlier ones, must fail this test on the first seed; if your test cannot catch that, it is too weak.

## I5 Writing a Row-Store Class

A row-store binding (`bind Type rows implementation ...`) replaces the per-object fields of a participant with columns of a class that implements `spp.lib.LongRowStore`:

```java
public interface LongRowStore {
    void configure(Map<String, String> params);   // validate yourself; IllegalArgumentException when invalid
    List<String> columns();                       // stored row fields, without the type name; valid after configure
    int capacity();
    int size();
    long[] addColumn(long initialValue);
    int tryAllocate(long initialValue);           // every word reset to initialValue; -1 when full
    void release(int position);
}
```

Requirements: a public constructor without arguments; column arrays and the positions of live rows stay unchanged for the lifetime of the row; a reused position starts from the default value in every word. The compiler instantiates and configures your class when it generates, to read `columns()` and `capacity()`, so the class must be on the compiler's class path and, at run time, on the host's. It checks what it can: each column is a scalar quantum field declared `decimal ... as long(...)`, and the slot type of a static book cannot bind rows again. Row-store bindings are honoured on the hosted path. The system-library implementation is `spp.lib.LongColumnStore`; its tests include one that compares the column store with a map of rows.

## I6 Packaging and the Order of Work

1. Put the class in its own Maven module that depends on `calc-engine` (it provides `spp.lib.*` and `com.servpp.calc.RingList`) and keep the conformance test in that module's `src/test`.
2. Add the jar to the compiler class path when you generate. This is required for row stores. Example: `java -cp spp-basic-cli-1.0-SNAPSHOT.jar:my-lib.jar com.servpp.sdk.basic.Main generate --source <sources> --output <out> --package com.servpp.generated`.
3. Put the jar on the application's run-time class path (and on the QService host's, if you use row stores there).
4. Reference the class by its fully qualified name in the APP binding.

The order of work for one optimisation:

1. **Measure one segment** (for example price-level lookup, one transfer, report encoding) on one thread with an isolated benchmark. Do not stress-test.
2. **Look for an existing item.** Check the system library `spp.lib.*` and the two reference pages first; bind it if it is there. Write your own class only otherwise.
3. **Bind in APP only.** The `.spp` files stay as they are. A parameter is a hint: changing it must not change a result.
4. **Run the conformance test** for a class of your own.
5. **Run your business tests and your request replay against the default APP and the new APP** (default is `: ring` and no row binding). All replies and the final state must match exactly. In S++ Exchange the check is identical reply bytes and an identical snapshot hash.
6. **Measure and state the hardware.** Same machine, same script, median of several runs, with the spread. Every published number carries a hardware line. If a build is slower than the previous one beyond the noise, stop and fix it before measuring on.
7. **Check** that `git diff -- '*.spp'` is empty and that each new binding is documented in the project.

## I7 What Is Not Allowed or Needed

- Do not change business logic to gain speed. If APP cannot express what you need, ask for a new APP key or system-library class.
- Settlement of fills and fees stays inside the match transaction on the matching thread. Reports may be encoded on another thread; settlement may not move.
- A class of your own must pass the conformance test and the zero-difference run. A parameter may change speed only, never a result.
- You do not need to change the compiler, set JVM switches or find a hidden mode. If an optimisation is not in the two reference pages, it does not exist.

## I8 The S++ Exchange APP, Item by Item

The S++ Exchange APP below was generated with the compiler on the current `main` of `spp-basic` (JDK 25). The business SPP is the unchanged file of the S++ Exchange model.

```text
domain opexv11;
decimal default (32,14) as long128;
decimal (18,10) as long;
decimal MarketAccount.cash, QueueItem.budget, QueueItem.qty, QueueItem.claim, QueueItem.improvement, OrderRequest.quantity, OrderRequest.budget, Position.balance, Market.quantityTick, Market.minOrder, Market.maxOrder, Fill.quantity, Fill.buyerFee, Fill.sellerFee, Remainder.quantity as long(19,10);
application opexv11App { deploy opexv11; }
push group OrderBook services recordBuy, recordSell, matchBooks, settleBooks, closeOrders, cancelOrder;
check pushdown strict;
bind MarketAccount.bids implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind MarketAccount.asks implementation "spp.lib.SteppedOrderedMap" { step: "0.01"; low: "50.00"; slots: "10000"; };
bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" { capacity: "64"; layoutCold: "QueueItem.price"; layoutColdArrays: "true"; };
bind MarketAccount.fresh : ring;
group value OrderBook Market on MarketAccount.symbol;
schedule matchBooks(config, market, report) after recordBuy, recordSell;
schedule settleBooks(market, report) after matchBooks;
schedule closeOrders(market) after settleBooks;
/* quantumStore localValues { ... } and primary { ... } declare local quantum attributes and primary keys; they are not performance keys */
hosted.reconcile.fresh = single;
hosted.atomic.typedTransfers = true;
hosted.atomic.coalesceCredits = true;
bind Position rows implementation "spp.lib.LongColumnStore" { columns: "balance"; capacity: "1048576"; };
bind MarketAccount rows implementation "spp.lib.LongColumnStore" { columns: "cash"; capacity: "4096"; };
hosted.reports = tuples;
hosted.lanes.fused = true;
hosted.rollback = reverse;
```

Since hosted interface version 2 the space holds every quantum value, and each quantum move is one transfer by ordinal. `hosted.atomic.typedTransfers`, `hosted.atomic.coalesceCredits`, `hosted.entry.cells`, the quantum half of `hosted.rollback = reverse`, quantum columns of a row binding and static-book slot words for quantum fields are still read and their preconditions checked, but they no longer change quantum code: each one that is set warns `PUSH_APP_KEY_NO_EFFECT` at generation. Remeasure any tuning that depended on them.

Everything from `push group` onward is the S++ Enterprise hosted path (QService). The items and what each one relies on:

|APP item|What it does|Precondition and guarantee|
|---|---|---|
|`decimal ... as long(19,10)`; `decimal (18,10) as long`|Stores the named decimals in one 64-bit word at scale 10; a quantum transfer is one word update per side|The business declaration is unchanged. A value out of precision fails with `DECIMAL_OVERFLOW`; nothing is rounded. The base for most items below|
|`push group OrderBook ...`; `check pushdown strict`|Pushes the six services of the group to the hosted path; `matchBooks`, `settleBooks` and `closeOrders` run as scheduled steps in the order of the `schedule` lines, one market after another on one matching thread; `strict` turns pushdown warnings into generation errors|`group value OrderBook Market on MarketAccount.symbol` groups by market|
|`bind ...bids/asks implementation "spp.lib.SteppedOrderedMap" {step, low, slots}`|A price ladder: a price on the grid `low + n*step` is addressed directly|Needs `ordered by price unique`. A price off the grid is correct on the ordinary path (sorted fallback) and is rejected on the hosted static book with `PUSH_STATIC_BOOK_OFF_TICK`, never rounded. All ladders share one `step/low/slots`|
|`bind BookQueue.items implementation "spp.lib.MonotonicFifoRing" {capacity, layoutCold, layoutColdArrays}`|One FIFO ring per price level; an insert is an append|`ordered by acceptNo` must only grow; a smaller key fails with `SPP_COLLECTION_NOT_MONOTONIC`. `layoutCold` keeps a field on the stable row; `layoutColdArrays` keeps the column positions of the cold references in arrays parallel to the ring|
|`hosted.reconcile.fresh = single`|The unordered `fresh` array becomes one hidden slot|At most one append between clears; a second one fails with `PUSH_FRESH_NOT_SINGLE`|
|`bind Position rows` and `bind MarketAccount rows` with `spp.lib.LongColumnStore`|Balances live in preallocated `long[]` columns; the row keeps only a position|Each column is a scalar quantum field declared `as long(...)`. A full store fails closed with `PUSH_ROW_COLUMNS_FULL`; it never grows silently|
|`hosted.atomic.typedTransfers = true`|Typed code for 64-bit quantum transfers on the matching thread|Documented APP key. Matching thread only. On a measurement of its own it was neutral end to end (memory-bound): use it for the shorter matching-thread path, not as a speed claim. `layoutColdArrays` and `hosted.rollback = reverse` depend on it|
|`hosted.atomic.coalesceCredits = true`|Sums the deferred credits of one command per row and field and settles each sum with one compare-and-set|Documented APP key. Needs `typedTransfers`, otherwise a generation error. Credits stay invisible until commit; each one is precision-checked and the sum is checked at settle|
|`hosted.reports = tuples`|Report rows are written as fixed-size tuples, with no array of report objects|Report element types are String and 64-bit decimals only (at most four words and two strings); otherwise generation refuses. Same reply bytes and snapshot as `rows`|
|`hosted.lanes.fused = true`|Each lane service converts only the participants it reads|Needs typed lane rounds. Same order of rounds, results, replies and snapshot|
|`hosted.rollback = reverse`|Rollback is a reverse transfer, newest first, in one pass|Records (slot, signed amount) instead of old values; needs `typedTransfers`|

The keys `hosted.atomic.typedTransfers` and `hosted.atomic.coalesceCredits` are documented APP keys (Appendix H). With both off the generated output is byte-identical to the output without them; with them on, the committed state and replies are the same (checked by replaying the OPEX regression cases with both keys on).

## I9 Measured Result

The APP above was run on the unchanged S++ Exchange business source. The numbers for the final build are published on the S++ Performance page together with their hardware. Read the appendix for the method. Read the Performance page for the figures. This keeps the numbers in one place, so the two never disagree.

## I10 Limits of This Appendix

- A custom collection bound on the hosted path runs on the generic engine and serves no key lookup (I3).
- The conformance test is source only; there is no ready-made test jar (I4).
- A custom collection cannot be combined, in one hosted group, with the static book, typed transfers, fused lanes, reverse rollback, tuple reports or a bound row store (`PUSH_COLLECTION_BINDING_UNSUPPORTED`).

---

[Appendix Contents](README.md) · [Full Book Contents](../README.md) · [Previous](h-app-keys-and-targets.md)
