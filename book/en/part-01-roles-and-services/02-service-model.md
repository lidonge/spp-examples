# Chapter 2 — Service Equals Participants Multiplied by Behavior

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

A transfer behavior alone cannot make a payment: it needs to know the source, the destination and the agreed amount. Two accounts alone do not move money either: they just exist. A business result needs both the participants, in their business capacities, and the behavior applied to them.

## The Service Model

S++ writes this idea as a short formula:

```text
B = p × b
B: a business activity, or its result
p: the participants (or a structured combination of participants)
b: the behavior applied to them in their business capacities
```

The phrase "service = participants × behavior" uses *service* in the everyday sense of a complete business activity. Inside the S++ language the words are more precise. An atomic **service** has exactly one defined responsibility, such as "check that the amount is positive" or "move this amount from the wallet to the shop". A **scenario** combines several services and their participants into one complete activity, such as "pay for an order". The formula describes both levels.

The multiplication sign is not arithmetic. It means that participants and behavior *contribute jointly* to the result. You cannot understand the behavior without knowing who takes part and in which capacity.

## One Behavior, Three Activities

The pet store moves money in three situations. All three use the same mechanical behavior: decrease one balance and increase another by the same amount. But the participants differ, and so does the business meaning:

| Activity | Money leaves | Money arrives | Who may start it | What it means |
|---|---|---|---|---|
| Wallet funding | An external settlement account | The buyer's wallet | The buyer | The buyer adds money to spend later |
| Order payment | The buyer's wallet | The merchant's cash | The buyer, for their own order | The order is paid |
| Refund | The merchant's cash | The buyer's wallet | The store, after a return is accepted | Money goes back for returned goods |

If you model only the behavior ("transfer"), these three collapse into one method with flags, and the rules about who may start it and what it means are lost in `if` statements. If you model only the participants (two accounts), nothing tells you why money moved. `B = p × b` keeps both visible: three different products of participants and behavior, even though the behavior part is shared.

![Figure 2.1 — B = p × b: one shared behavior, three sets of participants, three different business activities](../figures/part-01-roles-and-services/02-participants-times-behavior.svg)

*Figure 2.1 — B = p × b: one shared behavior, three sets of participants, three different business activities.*

## Decomposition and Composition

A complex activity can be split into smaller responsibilities:

```text
Purchase = eligibility + quotation + stock commitment + order formation
```

The `+` here lists responsibilities. It is not an equation about money or stock. A scenario puts the matching services together, keeps the order they depend on, and defines one completion result for all of them.

The model also allows a rule that looks like algebra. For a fixed set of participants and a way of combining behaviors that keeps their meaning:

```text
p × (b1 ⊕ b2) ≡ (p × b1) ⊕ (p × b2)
```

Here `⊕` means "combine these two compatible activities in a specified way" and `≡` means "gives the same business result". In words: applying two behaviors to the same participants as one combined step gives the same result as applying them one by one and combining the results.

An example shows when this holds and when it does not. Let `p` be the buyer Alex. Let `b1` be "check that Alex's membership number is present" and `b2` be "look up Alex's address for delivery". Neither uses the other's result, and neither changes anything the other reads. Running them as one step, or as two separate steps, gives the same result. The rule holds.

Now let `b2` be "give Alex a 10 percent member discount", which depends on `b1` having confirmed the membership. Here the order matters: running `b2` without `b1`, or before it, gives a different result. The rule does not hold for this pair as written; the combination must keep `b1` first.

So the rule is conditional. The behaviors must have well-defined participants, contracts, ordering and failure rules. Neither the notation nor the S++ syntax proves that any two behaviors can be split or reordered. Part II uses this rule to decide what can run in parallel, and Appendix A states its formal assumptions.

## The Boundary Between Service and Scenario

Paying for an order involves separate responsibilities: read the payer's facts, check that the payer may pay, calculate the amount, and move the money. Each is one service. The scenario binds them to the order and the payment agreement, says which changes form one transaction, and decides whether the whole payment completed.

This split lets each service stay small and precise, without pretending to be the whole business. Chapters 4 to 7 define the kinds of atomic service and what each kind is allowed to do.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](01-business-activities.md) · [Next Chapter](03-roles.md)
