# Wire the ledger and run the tests

## Connect the business model to storage

Save this as `src/wallet.app`.

{{ source: src/wallet.app }}

**APP** maps `Wallet` to a table keyed by `walletCode` and maps both roles
to that entity. The `repository` binding gives `queryBalances` its filter.
In the filter, the left-hand `walletCode` is the stored field and
`balanceRequest.walletCode` is the value supplied by the caller.

Save this as `src/wallet.phy`.

{{ source: src/wallet.phy }}

**PHY** supplies the adapters and database for the local `develop` environment.
The S++ runtime configuration uses H2 in memory for records, balances and
the transfer journal. The Spring target below uses an embedded H2 database
and generates its own table layout.

## Exercise the scenarios

Save this as `tests/wallet.spptest`.

{{ source: tests/wallet.spptest }}

The fixture supplies the two starting balances. The first test checks the
committed transfer, both resulting balances and Bob’s balance through the
read-only scenario. The Spring reply exposes the wallet list as `wallets`.
The second tries to spend one cent more than Alice has
and verifies the rejection and the unchanged balances.

Run the compiler and generate a local Spring/MyBatis project. Maven runs
the tests generated from the `.spptest` file.

```bash
java -jar "$SPP_CLI" check --source src --environment develop
java -jar "$SPP_CLI" build --target spring-mybatis --source src \
    --tests tests --environment develop --out target/wallet
mvn -B -f target/wallet/pom.xml -Dmaven.repo.local="$MAVEN_REPO" test
```

Try changing the successful request to 450 cents. Regenerate and rerun the
tests to see an assertion fail. Update the expected transfer to 450 and
the expected balances to 550 for Alice and 700 for Bob, including Bob’s
query result. The downloaded project also tests an exact-balance transfer,
invalid requests and a lookup for an unknown wallet.
