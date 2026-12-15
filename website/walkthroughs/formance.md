Formance Ledger is a programmable double-entry ledger. Its Numscript language describes where value comes from and where it goes. This walkthrough follows the S++ implementation of the posting engine, starting with a structured representation of each `send` statement.

## Follow a send through the engine

1. Open the [stored cases and expected results](https://github.com/lidonge/spp-examples/tree/main/demos/formance) and the [engine source](https://github.com/lidonge/spp-examples/blob/main/demos/formance/spp/ledger.spp). Find `f01455` in the engine grid. Trace its `COIN` send through the ordered sources and their fractional allotment to the destination `erin`.
2. Compare the posting destinations and amounts with the expected result. For a case that runs out of funds, look for `MISSING_FUNDS` with the amount needed and the amount available.
3. To run the comparison, use the engine instructions under [Running it](https://github.com/lidonge/spp-examples/tree/main/demos/formance#running-it). The tools build the generated service, adapt the saved grid and compare its output with the pinned interpreter's results.

## Evaluate the source before the destination

[Send evaluation](https://github.com/lidonge/spp-examples/blob/main/demos/formance/spp/ledger.spp#L71-L81)

```spp
atomic calculate executeProgram(Run, Send[], Node[], Balance[], Fund[], Posting[]) {
    for (Send send : sends) {
        run.stmt = send.stmt;
        run.asset = send.asset;
        run.amount = send.amount;
        run.cur = send.srcRoot;
        walk;
        run.cur = send.dstRoot;
        walk;
    }
}
```

Each statement sets its asset and amount, walks the source tree and then walks the destination tree. The walk stops on failure. Both stages operate on the same working balances and posting list, so later statements in the program can use the results of earlier ones.

## Limit the amount a source can supply

[Source account rule](https://github.com/lidonge/spp-examples/blob/main/demos/formance/spp/ledger.spp#L136-L148)

```spp
atomic calculate pull(Run, Node[], Balance[], Fund[]) {
    Node node = nodes[stmt == run.stmt && nodeNo == run.cur].first;
    Balance balance = balances[account == node.account && asset == run.asset].first;
    decimal(60,0,DOWN) pulled = node.arg;
    if (node.overdraft != Overdraft.UNBOUNDED && node.account != WORLD) {
        pulled = min(node.arg, max(0, balance.amount + node.limit));
    }
    balance.amount -= pulled;
    node.left -= pulled;
    if (pulled > 0) {
        funds += {account: node.account, amount: pulled};
    }
}
```

A bounded account can supply up to its balance plus its allowed overdraft, floored at zero and capped at the amount requested by the tree. The special world account and unbounded overdrafts can supply the full request. The engine debits the working balance and queues only the amount actually drawn.

## Allocate whole units across destinations

[Allotment arithmetic](https://github.com/lidonge/spp-examples/blob/main/demos/formance/spp/ledger.spp#L191-L202)

```spp
    decimal(60,0,DOWN) allotted = 0;
    for (Node item : nodes[parent == node.nodeNo && stmt == run.stmt]) {
        decimal(60,0,DOWN) over = item.isRemaining ? den : item.portionDen;
        decimal(60,0,DOWN) share = (item.isRemaining ? den - num : item.portionNum) * node.arg;
        item.arg = (share - share % over) / over;
        allotted += item.arg;
    }
    for (Node item : nodes[parent == node.nodeNo && stmt == run.stmt]) {
        if (item.rank < node.arg - allotted) {
            item.arg += 1;
        }
    }
```

The engine floors each fractional share to whole units of the asset. Then it gives one additional unit to each of the earliest ranked items until the rounding remainder has been assigned. The same rounding rule applies when one item claims the `remaining` share.

## Parity evidence

The [engine difftest](https://github.com/lidonge/spp-examples/blob/main/demos/formance/evidence/grid-difftest.txt) records **7,620 cases and 90,156 compared fields** with **zero differences** against the original Numscript interpreter. The grid covers posting behavior for the supported statement forms, including caps, overdrafts and allotments. The page starts at the interpreter's inputs, after parsing.
