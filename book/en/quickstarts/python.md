# S++ for Python developers

Model a wallet and run its first transfer. Start with the data classes, request schemas and functions you would reach for in a Python service.

## Map your Python code to S++

| In Python | In S++ | In the wallet |
| --- | --- | --- |
| Dataclass or ORM model for a persisted record | `Entity` for stored facts with an identity | `Wallet` stores a code and a balance. |
| Pydantic request model | `Contract` for typed request or agreement facts | `Payment` carries the sender key, recipient key and cents. |
| Protocol for one use of a data model | `Role` and `take` | One `Wallet` model can play either side of a transfer. |
| Service function called by a route | `Scenario` for the use case | `transfer` calls the check, resolves the wallets and moves the money. |
| Validation function and value-changing helper | `atomic check` and `quantum update` | The check uses semantic error codes and the update conserves the total. |
| ORM mappings and connection settings | APP for mappings, PHY for physical resources | APP defines keys and lookups and PHY supplies local resources. |

## First app in 10 minutes

Have JDK 25, Maven 3.9+ and a built [S++ Community CLI](/get-started/) ready. Set `SPP_CLI` to the absolute CLI JAR path and `MAVEN_REPO` to the local repository used to install the SDK, usually `~/.m2/repository`. The generated app and test runner use Java. Allow extra time for the SDK build and the first download of dependencies.

**Minutes 1–3.** [Download and unzip the wallet project](/tutorial/downloads/wallet-30min.zip). Open `src/model.spp`. The two `take Wallet as ...` declarations let wallets play the two roles. The two `take Payment as ...` declarations map the keys used to look those wallets up. The `WalletError` members are codes the check can return to a caller.

```spp
domain walletledger;

Entity Wallet {
    String walletCode;
    quantum long balance;
}

Role Sender;

Role Recipient;

take Wallet as Sender;

take Wallet as Recipient;

Contract Payment {
    String fromWallet;
    String toWallet;
    long cents;
}

take Payment as Sender {
    String walletCode = fromWallet;
}

take Payment as Recipient {
    String walletCode = toWallet;
}

Enum WalletError {
    NON_POSITIVE_AMOUNT,
    SAME_WALLET
}
```

**Minutes 4–7.** Run these commands from the extracted `tutorial-30min` directory. The S++ compiler checks the sources and generates a Spring/MyBatis app. Maven runs its `.spptest` cases on embedded H2.

```bash
java -jar "$SPP_CLI" check --source src --environment develop
java -jar "$SPP_CLI" build --target spring-mybatis --source src \
    --tests tests --environment develop --out target/wallet
mvn -B -f target/wallet/pom.xml -Dmaven.repo.local="$MAVEN_REPO" test
```

**Minutes 8–10.** Read `tests/wallet.spptest` as a fixture, a request and assertions. The 300-cent request yields balances of 700 and 550, the same total as the fixture. In `tests/edge-cases.spptest`, omitted and negative amounts both reject with `NON_POSITIVE_AMOUNT`, and sending money to the same wallet rejects with `SAME_WALLET`. Expect seven passing tests across both suites.

## Three pitfalls coming from Python

- **Decimal amounts.** S++ rejects `float` and `double`. Use `long` for integer cents, as the wallet does. Use a fixed precision and scale such as `decimal(15,2)` where you would reach for Python's `Decimal`.
- **Conserved balances.** Use `->` inside a `quantum update` to change quantum fields. In `src/transfer.spp`, one arrow debits and credits the same number of cents. The scenario supplies the bound that prevents an overdraft.
- **`None` and zero.** Declare missing numeric values explicitly with a type such as `decimal(15,2)?`. An omitted ordinary numeric field defaults to zero. Check `!= null` when a supplied zero and a missing value have different meanings.

Continue with [the wallet tutorial](/tutorial/30-minutes/) or the [S++ language reference](../appendices/g-language-reference-2612.md). The same app is covered in the [Java](java.md) and [TypeScript](typescript.md) quickstarts.
