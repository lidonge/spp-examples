# Chapter 14 — Composing Roles: take, Field Mappings, play and Role Storage

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

A role is two things at once: a business identity, and the data structure that services read. A role does not depend on any one player, but its members must be written out. This chapter shows the four tools for building roles:

| Tool | Where | What it does |
|---|---|---|
| Participant members (`Buyer;` inside a role) | SPP | Say which participants a role always contains |
| `take X as R` | SPP | Say which other types can supply or join a role |
| Field mappings inside `take { }` | SPP | Say which source field fills which role fact |
| `play R by Entity` | APP | Bind a role to the entity that plays it, possibly in another domain |

The last section explains how APP stores a role and the links to its players.

## Intrinsic Composition Needs No Repeated take

```spp
Role CartLine {
    Buyer;
    Goods;
    int quantity;
}
```

A line with only a type name, such as `Buyer;`, declares a **participant member**: every cart line contains a buyer and some goods. This is called *intrinsic composition*, because it is part of what a cart line is. `int quantity;` is an ordinary fact of the cart line.

Services read `cartLine.buyer`, `cartLine.goods` and `cartLine.quantity`. Generated Java and JSON keep ordinary bean property names.

Because Buyer and Goods are already members, writing `take Buyer, Goods as CartLine` as well would add nothing. The opposite mistake is worse: declaring only `quantity` and expecting an empty `take` to add the members silently would leave the service contract incomplete. A reader of CartLine should see everything a cart line contains.

A member can also be given an explicit name. If a role contains two buyers, each needs its own name, because the type alone cannot tell them apart.

## take Adds Players Rather Than Replacing Intrinsic Roles

`take` says which types can supply a role. Suppose a cart line can also be created from a reservation:

```spp
take ReservationSource as CartLine;
```

With ReservationSource declared, a cart line created this way combines Buyer, Goods *and* ReservationSource. Quantity remains a fact of the cart line. The intrinsic members are never replaced.

Two rules decide how several `take` lines combine:

- **Commas inside one `take` mean "together".** `take C, D as R` means that C and D take part jointly.
- **Separate `take` lines mean "one or the other".** `take A as R;` and `take B as R;` are alternatives.

```spp
Role R;
take A as R;
take B as R;
take C, D as R;
```

Here an R is made from A alone, or from B alone, or from C and D together: the valid combinations are `{A}`, `{B}` and `{C, D}`. Each stored R uses one complete combination. Separate A and B lines do not make A and B joint, and C cannot appear without D.

Intrinsic members join every alternative:

```spp
Role R { R1; R2; }
take A as R;
take B as R;
take A, B as R;
```

The valid combinations are `{R1, R2, A}`, `{R1, R2, B}` and `{R1, R2, A, B}`. R1 and R2 are always present. When a role has no `take` at all, its intrinsic members alone are the only combination. To store an R, one complete declared combination must be present.

![Figure 14.1 — Separate take lines are alternatives, commas mean together, and intrinsic members join every alternative](../figures/part-03-the-spp-language/14-take-combinations.svg)

*Figure 14.1 — Separate take lines are alternatives, commas mean together, and intrinsic members join every alternative.*

At run time, the request decides which combination applies. If a request supplies the participants of several `take` lines together, they are joint; if it supplies only one line's participants, that line is chosen. A role that is never found or filled stays blank and unidentified. It is not created implicitly just because other roles share its players, and a lookup of a sibling role keeps its own key. In storage, the identities of players that are not active are null (inline layout) or absent (separate layout); see the last section.

The chain of identities stays visible. If Person plays Buyer and Product plays Goods, a cart line can be traced back to that person and that product, while Buyer and Goods remain distinct business identities in between.

A role can also be identity-only, with no fields:

```spp
Role Goods;
take Product, Package as Goods;
```

Here Goods is made from a product and a package together. Their fields are **not** automatically copied into Goods. If services need facts on Goods, declare them on the role and map their sources. A role with no fields still expresses an identity: "this product, in this package, is being sold".

## Field Mappings: Filling Role Facts

When a role's member and a player match uniquely, S++ maps the whole participant automatically. Scalar facts (single values such as a name or a price) need a mapping when their names differ or when several sources could supply them:

```spp
Role OrderLine {
    Goods;
    String name;
    decimal(19, 2) unitPrice;
    int quantity;
}

take Goods as OrderLine {
    String name = name;
    decimal unitPrice = price;
}
```

Goods is an intrinsic member of OrderLine. The mapping says: the order line's `name` comes from the goods' `name`, and its `unitPrice` comes from the goods' `price`. This is how the order line captures the agreed price at the moment of ordering (Chapter 3). A mapping can only target facts declared on the role. It never adds new fields silently. If two sources could fill one fact, the mapping must choose explicitly.

Three shorthand forms exist:

- `mapsame;` maps every field that has the same name and a compatible type in both. It must be written; an empty `take { }` block does not imply it. Loading `Product.name` does not by itself make it `Goods.name`. When the player's fact is a quantum fact (a balance) and the role's field of the same name and type is a plain one, `take Account as View { mapsame; }` copies the value the position currently holds into the plain field, which is how a role can show a balance. The copy goes one way only: a quantum fact of the role is never filled by a `take`; a balance moves only by a transfer. The same rule holds when a take is used as a value (`held = account;`): if the take would map a quantum fact of the player onto a quantum fact of the role, the compiler rejects it (`A take copies no quantum fact: ...`), because a quantum fact of a role is the position of its player, not a copy of a value. Leave that fact out of the take, or map it to a plain role fact.
- `takeall;` imports all source properties into the role. It still works, but new models should prefer a complete role declaration, so that the facts services depend on stay visible.
- Collections keep the identity of each element. A list of goods is not turned into one scalar player. When several members share a type, they still need explicit names.

## Binding a Player in APP

An SPP `take` joins roles in the business model. APP can also bind a role to a player in another domain, with `play`. The pet store binds its buyer to the customer domain's person:

```app
play Buyer by customer.Person {
    customerNumber = customerNumber;
    name = name;
    email = email;
    address = address;
}
```

The mapping lists the role facts that the player supplies.

A role carries all the facts of one player: the player named in the APP `play` if there is one, otherwise the first `take` in declaration order. Further `take` lines of the same role only map their own sources onto those facts; they add none.

One entity can play two roles. In a transfer between two accounts, Origin and Dest are both played by Account (Chapter 12). Both roles then address the same stored facts under different business names. When a quantum update moves `origin.cash -> dest.cash`, it books the change on the stored Account rows behind each role: one conserved attribute moves between two positions.

### Updating a role played in the same domain

A role played by an entity of the same domain can be saved with its built-in update. In this stock count, the role Slot is played by the entity Item:

```spp
Entity Item { business("Item id") String id; long qty; String note; }
Role Slot { String id; long qty; }
Contract Count { long counted; }

atomic calculate recount(Slot, Count) { slot.qty = count.counted; }

Scenario recountSlot(Item, Slot, Count) {
    findItem;
    identify(item);
    findSlot by item;
    recount;
    transaction { updateSlot; }
}
```

```app
play Slot by shop.Item { id = id; qty = qty; }
```

`updateSlot` writes the facts the play maps back to the Item row, in the same transaction and against the revision the scenario read. If item I-7 has quantity 12 and the note "top shelf", and the count says 10, the row ends with quantity 10 and the note unchanged. The player still does the storing; the role has no table of its own.

The compiler guards this write:

- Only `update` is allowed. `insertSlot` and `deleteSlot` are refused: a role cannot create or remove its player.
- The play must map the player's primary key (`id = id` here), so the write finds exactly one row.
- One scenario may not write the same row twice. `updateSlot` together with `updateItem` is refused, because one write would silently undo the other.

A role played by an entity of another domain stays read-only. A change goes through a service of the domain that owns the entity.

## Stable Role Identity and APP Storage

A role that is stored (such as a cart line) needs its own identity, and that identity must not change when the role later gains a new kind of player. APP handles this.

A role table without an explicit key receives an APP-only text key called `roleId`. A named, independent key can be declared:

```app
tables roles {
    table SHOP_CART_LINES(CartLine) {
        primarykey notnull String cartLineId;
        identity independent;
        performers in SHOP_CART_LINE_PLAYERS;
    }
}
```

The runtime generates `cartLineId` when a cart line is inserted, and later reads, updates and deletes use it. SPP never declares or changes it. The keys of the players (the buyer's key, the goods' key) are relationship facts, not the role's primary key by default. Older models with explicit business keys or composite keys are still supported. Business uniqueness and physical identity are separate concerns.

The links from a role to its players (its *performers*) can be stored in two layouts:

- `performers inline;` stores each player's identity in extra columns of the role table.
- `performers in TABLE;` stores them in a separate association table, joined through the role's stable identity. The current JDBC implementation uses the columns role_type, role_id, performer_type and performer_key.

Both layouts store identities only, not copies of the players' facts.

![Figure 14.2 — A stored role has its own stable key; its players are linked inline or through an association table](../figures/part-03-the-spp-language/14-role-storage.svg)

*Figure 14.2 — A stored role has its own stable key; its players are linked inline or through an association table.*

Role rows and association rows are written in the same local transaction and roll back together. Nested participants carry their technical identity in private persistence metadata, not in business properties. Whether ordinary facts are stored as current values or as snapshots is a separate policy; agreed order prices, for example, still belong in the role's snapshot storage.

Adding a new kind of player later does not invent history. Existing rows do not get backfilled relationships; the business rules decide whether the new relationship is required. With the inline layout, a new player type needs new columns and therefore a schema migration. With the separate layout, new association rows can simply be added. APP chooses the layout; PHY chooses the database and deployment. Neither changes the business cardinality or obligations.

See the [composition and storage specification](../../references/role-composition-and-storage.md) for the full rules.

---

[Part contents](README.md) · [Book contents](../README.md) · [Previous](13-business-models.md) · [Next](15-atomic-services.md)
