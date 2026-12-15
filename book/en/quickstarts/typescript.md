# S++ for TypeScript developers

Build a wallet balance lookup and run a transfer through the same app. Start with how a typed request reaches storage and returns a typed result.

## Map your TypeScript code to S++

| In TypeScript | In S++ | In the wallet |
| --- | --- | --- |
| Persisted object or ORM entity class | `Entity` for stored facts with an identity | `Wallet` has a code and a balance. |
| Interface or schema for a request | `Contract` | `BalanceRequest` carries the wallet code. |
| Interface for a participant in a workflow | `Role` and `take` for the types that can play it | A `Wallet` plays `Sender` or `Recipient`. |
| Service or route handler for a use case | `Scenario` for the operation and its service calls | `showBalance` is the public read-only operation. |
| Repository method returning `Wallet[]` | `atomic query` with a result participant and an APP binding | `queryBalances` returns the matching wallets. |
| ORM configuration and environment variables | APP for mappings, PHY for physical resources | APP declares the filter and PHY supplies resources for `develop`. |

## First app in 10 minutes

Have JDK 25, Maven 3.9+ and a built [S++ Community CLI](/get-started/) ready. Set `SPP_CLI` to the absolute CLI JAR path and `MAVEN_REPO` to the local repository used to install the SDK, usually `~/.m2/repository`. The walkthrough uses the Spring/MyBatis target and embedded H2. Allow extra time for the SDK build and the first download of dependencies.

**Minutes 1–3.** [Download and unzip the wallet project](/tutorial/downloads/wallet-30min.zip). Open `src/balance.spp`. Think of `BalanceRequest` as the handler's input type and `Wallet[]` as its result participant. The query declaration is bound to a repository filter in `src/wallet.app`, which compares the stored wallet code to the supplied one.

```spp
domain walletledger;

Contract BalanceRequest {
    String walletCode;
}

atomic query queryBalances(BalanceRequest, Wallet[]);

readonly Scenario showBalance(BalanceRequest, Wallet[]) {
    queryBalances;
}
```

**Minutes 4–7.** Run these commands from the extracted `tutorial-30min` directory to check the model, generate the app and exercise it against H2.

```bash
java -jar "$SPP_CLI" check --source src --environment develop
java -jar "$SPP_CLI" build --target spring-mybatis --source src \
    --tests tests --environment develop --out target/wallet
mvn -B -f target/wallet/pom.xml -Dmaven.repo.local="$MAVEN_REPO" test
```

**Minutes 8–10.** In `tests/wallet.spptest`, the first test transfers 300 cents from Alice to Bob and calls `showBalance`. It checks that the `wallets` reply contains one row, with code `BOB` and balance 550. In `tests/edge-cases.spptest`, the unknown-wallet lookup returns an empty list. Expect seven passing tests across both suites.

## Three pitfalls coming from TypeScript

- **Numbers.** A TypeScript `number` uses binary floating point. S++ rejects `float` and `double`. Choose `long` for whole cents and `decimal(p,s)` for fixed-precision amounts. At a JavaScript boundary, check the safe-integer range before representing an S++ `long` as a `number`.
- **Mutation.** Assignment and `+=` on a `quantum` balance are compile errors. A transfer uses `->` inside a `quantum update`, and the caller's bounds protect the resulting balances.
- **Optional values.** Use an explicit nullable type such as `long?` for a missing numeric value. An omitted ordinary number defaults to zero. Test for `null` explicitly so a supplied zero remains a value.

Continue with [the wallet tutorial](/tutorial/30-minutes/) or the [S++ language reference](../appendices/g-language-reference-2612.md). The same app is covered in the [Java](java.md) and [Python](python.md) quickstarts.
