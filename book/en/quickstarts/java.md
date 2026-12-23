# S++ for Java developers

Build a wallet transfer and run it through a generated Spring/MyBatis application. Start with the Java concepts you already use to model a payment.

## Map your Java code to S++

| In Java | In S++ | In the wallet |
| --- | --- | --- |
| Persistent entity class | `Entity` for durable facts with an identity | `Wallet` is stored by `walletCode`. |
| Request record or DTO | `Contract` for request or agreement facts | `Payment` carries the wallet keys and amount. |
| Method parameters for different uses of one class | `Role` and `take` | A `Wallet` can play `Sender` or `Recipient` for a transfer. |
| Application service method | `Scenario` for an operation that coordinates services | `transfer` validates the request, resolves participants and opens the transaction. |
| Validator and balance update method | `atomic check` for validation and `quantum update` for conserved changes | `validatePayment` checks input and `moveFunds` moves cents. |
| `@Transactional`, JPA mappings and a data source | `transaction` in SPP, storage mapping in APP and physical resources in PHY | The scenario sets the boundary, APP declares the key and PHY selects the local resources. |

## First app in 10 minutes

Have JDK 25, Maven 3.9+ and a built [S++ Community CLI](/get-started/) ready. Set `SPP_CLI` to the absolute CLI JAR path and `MAVEN_REPO` to the local repository used to install the SDK, usually `~/.m2/repository`. Allow extra time for the SDK build and the first download of dependencies.

**Minutes 1–3.** [Download and unzip the wallet project](/tutorial/downloads/wallet-30min.zip). Open `src/transfer.spp`. Read the scenario as the body of your application service. `findSender by payment` uses the declared key mapping and `identify(sender)` requires that the wallet exists. The bound is checked during `moveFunds` and keeps the sender's balance at or above zero.

```spp
domain walletledger;

atomic check validatePayment(Payment) {
    require(payment.cents > 0, WalletError.NON_POSITIVE_AMOUNT);
    require(payment.fromWallet != payment.toWallet, WalletError.SAME_WALLET);
}

quantum update moveFunds(Sender, Recipient, Payment) {
    sender.balance -> recipient.balance : payment.cents;
}

Scenario transfer(Sender, Recipient, Payment) {
    validatePayment;
    findSender by payment;
    identify(sender);
    findRecipient by payment;
    identify(recipient);

    transaction {
        moveFunds bounds {
            sender.balance: [0, null];
        };
    }
}
```

**Minutes 4–7.** Run these commands from the extracted `tutorial-30min` directory. The compiler checks SPP, APP and PHY together, then generates the Spring/MyBatis app and its tests. Maven runs the tests on embedded H2.

```bash
java -jar "$SPP_CLI" check --source src --environment develop
java -jar "$SPP_CLI" build --target spring-mybatis --source src \
    --tests tests --environment develop --out target/wallet
mvn -B -f target/wallet/pom.xml -Dmaven.repo.local="$MAVEN_REPO" test
```

**Minutes 8–10.** Open `tests/wallet.spptest` and trace the two outcomes. Alice starts with 1,000 cents and Bob with 250. A transfer of 300 leaves them with 700 and 550. A separate attempt to transfer 1,001 cents from the original fixture rejects with `QUANTUM_BOUND_REJECTED` and preserves both balances. Expect seven passing tests across the two suites.

## Three pitfalls coming from Java

- **Money.** S++ rejects `float` and `double`. Use `long` for whole cents or a fixed-precision type like `decimal(15,2)`. The S++ type name is `decimal`.
- **Balance updates.** Change a quantum field only with `->` inside a `quantum update`. The scenario calls that service in a `transaction` and declares the debit bound. Direct assignment and `+=` are compile errors for quantum fields.
- **Missing numbers.** Use an explicit nullable type such as `decimal(15,2)?` where a Java reference field could be `null`. An omitted ordinary numeric field defaults to zero. Guard nullable values with `!= null` before arithmetic.

Continue with [the wallet tutorial](/tutorial/30-minutes/) or the [S++ language reference](../appendices/g-language-reference-2612.md). The same app is covered in the [TypeScript](typescript.md) and [Python](python.md) quickstarts.
