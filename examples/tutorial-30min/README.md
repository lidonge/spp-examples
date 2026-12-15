# Wallet ledger in S++

This example is the finished project for the website’s **S++ in 30 minutes**
tutorial. It moves cents between wallets, rejects overdrafts and serves a
read-only balance lookup.

You need JDK 25, Maven 3.9 or later and the
[S++ Community SDK](https://github.com/lidonge/spp-basic). This example was
checked with SDK commit `d97f0e6c5eef8ec67a5e5909649383d326555c2e`.
Build its CLI from the SDK checkout with
`mvn -B -Dmaven.repo.local="$MAVEN_REPO" -pl sdk-tools/basic-cli -am -DskipTests package`.
Set `MAVEN_REPO` to your local Maven repository and `SPP_CLI` to the absolute
path of the resulting `sdk-tools/basic-cli/target/spp-basic-cli-1.0-SNAPSHOT.jar`.

From this directory, compile the model, generate a local Spring/MyBatis
project and run its tests against H2.

```bash
java -jar "$SPP_CLI" check --source src --environment develop
java -jar "$SPP_CLI" build --target spring-mybatis --source src \
    --tests tests --environment develop --out target/wallet
mvn -B -f target/wallet/pom.xml -Dmaven.repo.local="$MAVEN_REPO" test
```

The tests seed Alice and Bob, exercise both scenarios and check the committed
transfer and balances. They also cover the zero-balance boundary, rejected
transfers and an unknown-wallet lookup. The project has no external database
or service dependency at runtime.

- [Business model](src/model.spp), [transfer](src/transfer.spp) and
  [balance lookup](src/balance.spp)
- [Application mapping](src/wallet.app) and [physical environment](src/wallet.phy)
- [Walkthrough tests](tests/wallet.spptest) and [edge cases](tests/edge-cases.spptest)
