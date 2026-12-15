# Move money between wallets

Save this as `src/transfer.spp`.

{{ source: src/transfer.spp }}

`transfer` is the **scenario** a caller invokes. It runs the input check,
looks up both wallets, and confirms that each lookup found a participant.

Follow the arrow in `moveFunds`. The **quantum update** debits the sender and
credits the recipient by the same number of cents. The scenario runs it in
a transaction with a lower bound of zero on the sender’s resulting balance.
A transfer that would cross that bound is rejected. An exact-balance
transfer is allowed.

## Give the wallet a read path

Save this as `src/balance.spp`.

{{ source: src/balance.spp }}

`showBalance` is a read-only scenario that calls `queryBalances`. The
**query** declares the request and result types. Its APP binding will use the
wallet code to return a list with one wallet for a match or an empty list
for an unknown code.
