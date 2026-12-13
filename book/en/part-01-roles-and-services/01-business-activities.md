# Chapter 1 — From Objects to Business Activities

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

Object-oriented modeling starts with entities and gives each entity its operations. Role-oriented modeling starts with a business activity: what it must achieve, who takes part, which rules apply and when it counts as finished. Both styles use objects. The difference is which idea organizes the model.

## The Modeling Subject

Take a purchase in an online shop. An object-oriented design usually begins with the classes Customer, Product, Inventory and Order. The purchase is then spread across their methods:

```text
customer.checkCredit()
inventory.reserve(product, 2)
order.addLine(product, 2, price)
order.setStatus(PLACED)
```

Each method can be correct on its own and still the purchase can end up half done. Suppose `inventory.reserve` succeeds and then `order.addLine` fails because the price has changed. Two units of stock are now reserved for an order that does not exist. No single class owns the question "did the purchase succeed?", so the answer is buried in whichever controller happens to call these methods.

A role-oriented design asks four questions first:

1. What business result counts as a completed purchase?
2. In which capacities do people and things take part?
3. Which facts and changes establish that result?
4. Which changes must succeed or fail together?

For the purchase, the answers might be:

| Question | Answer for a purchase |
|---|---|
| Result | An order exists with an agreed quantity and price, and the stock for it is committed |
| Capacities | A **Buyer**, the **Goods** being sold and the **Seller** (the shop) |
| Facts and changes | The buyer may buy; the goods are on sale; two units move from available stock to reserved stock; an order record is written |
| Must succeed together | The stock reservation and the order record |

The capacities in the second row are called **roles**. A role is not a class of thing. A person is a thing; *buyer* is a capacity in which a person takes part in a purchase. The same person can be a buyer in one activity and a seller in another. Concrete entities, such as a Person record or a Product record, supply the facts a role needs. [Chapter 3](03-roles.md) defines roles in detail. The behavior itself is organized as **services** (one responsibility each) and **scenarios** (one complete activity each), which Chapters 2 and 4 introduce.

![Figure 1.1 — Starting from objects spreads the purchase over methods; starting from the activity makes the roles and the all-or-nothing result explicit](../figures/part-01-roles-and-services/01-object-vs-activity.svg)

*Figure 1.1 — Starting from objects spreads the purchase over methods; starting from the activity makes the roles and the all-or-nothing result explicit.*

## Actions Are Not Complete Behavior

Setting an order status, reserving stock or sending a payment request is an *action*. Purchasing is a *behavior*: it has an objective and a rule that says when it is complete. If stock is reserved but the order is not established, the purchase has not succeeded, even though one action did.

Technical steps are actions too. Serializing a message, opening a database connection or calling a remote endpoint can all succeed while the business result fails. They are useful, but they are not the measure of completion. The business result decides which actions matter and which effects must be settled together or undone together.

## One Running Example

Most examples in this book come from a pet store. Here is the first one. Alex buys two units of dog food from the store. The purchase must establish four things:

- Alex is allowed to buy (for example, Alex is a registered member).
- The quantity and the price are agreed (two units at the current price).
- The store commits two units of stock to this order.
- An order record exists that Alex can look up later.

The purchase succeeds only when all four hold together. The model then gives each of these responsibilities to the participant it belongs to. No single object's method is declared to be "the purchase".

This change of starting point does not remove entities or their data. Person and Product still exist and are still stored. What changes is that their *capacity in an activity* (buyer, goods) and the *activity's result* (an agreed, committed order) become explicit in the model. The next chapter gives that relationship a short formula.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Next Chapter](02-service-model.md)
