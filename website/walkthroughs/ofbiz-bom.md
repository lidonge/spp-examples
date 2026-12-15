Apache OFBiz uses a bill of materials to describe the parts that go into a manufactured item. Expanding that bill answers which components are needed on a given date, in what quantities and through which subassemblies. The S++ slice covers the explosion and its quantity roll-up.

## Explore an effective-dated bill of materials

1. Open the [demo source](https://github.com/lidonge/spp-examples/tree/main/demos/ofbiz-bom) and unpack the saved grid using the commands under **Run it**. In `cases/grid.jsonl`, find `B00000`, a request to expand `P1`. Compare it with the same ID in `expected/grid.jsonl`, where `P2` appears one level below `P1`.
2. Run the README's local comparison commands against the generated service. For an effective-date case, compare the same component on its start and end dates. For a shared component, compare its individual lines with the quantity summed across branches.
3. Look up `DANGLING_COMPONENT` and `RULE_DISCARD` in the [comparison record](https://github.com/lidonge/spp-examples/blob/main/demos/ofbiz-bom/evidence/difftest.txt) to see how invalid or discarded components are represented.

## Choose the lines active on the requested date

[Effective-date filter](https://github.com/lidonge/spp-examples/blob/main/demos/ofbiz-bom/spp/bom.spp#L139-L144)

```spp
    int row = 0;
    for (Assoc assoc : assocs) {
        assoc.row = row;
        assoc.live = (assoc.fromDay == null || assoc.fromDay <= run.day) && (assoc.thruDay == null || assoc.thruDay > run.day);
        row += 1;
    }
```

A line can contribute on its `fromDay` and stops contributing on its `thruDay`. An absent endpoint leaves that end of the range open. The walk can reuse the `live` result whenever it looks up a child.

## Scale quantities down the tree

[Child configuration](https://github.com/lidonge/spp-examples/blob/main/demos/ofbiz-bom/spp/bom.spp#L128-L134)

```spp
    if (part == null) {
        run.failure = Failure.DANGLING_COMPONENT;
    } else if (run.failure == Failure.NONE) {
        child.printed = parent.printed && !(run.excludeWips && part.partType == TYPE_WIP);
        child.quantity = child.printed ? parent.quantity * child.multiplier * child.scrap : 0;
        visit;
    }
```

A visible component inherits its parent's required quantity, multiplied by the units per parent and the scrap factor. A missing component produces `DANGLING_COMPONENT`. The print condition carries the parent's visibility down the tree and accounts for excluded work-in-progress components.

## Roll up repeated parts

[Quantity roll-up](https://github.com/lidonge/spp-examples/blob/main/demos/ofbiz-bom/spp/bom.spp#L209-L214)

```spp
    Sum sum = sums[partNo == node.partNo].first;
    if (sum == null) {
        sums += {partNo: node.partNo, quantity: node.quantity};
    } else {
        sum.quantity += node.quantity;
    }
```

The roll-up groups visits by part number. If two subassemblies need the same part, a later visit adds its required quantity to the existing subtotal. The output also retains the visible lines and their depths for tracing where each quantity came from.

## Parity evidence

The [detailed difftest](https://github.com/lidonge/spp-examples/blob/main/demos/ofbiz-bom/evidence/difftest.txt) records **9,800 cases and 343,270 compared fields** against the original `BOMTree` and `BOMNode`. **9,635 cases matched exactly**. In **165 classified cases**, OFBiz throws a `NullPointerException` and S++ returns a named outcome. The comparison expects the named outcomes in those cases and reports zero unexplained differences.
