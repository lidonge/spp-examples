# S++ in 30 minutes

Build a wallet ledger that moves cents between two wallets and reports the
resulting balance. Start with Alice at 1,000 cents and Bob at 250. After Alice
sends 300 cents, their balances should be 700 and 550. You’ll also check that
an overdraft leaves both balances alone.

Allow 30 minutes for the walkthrough once you have JDK 25, Maven 3.9 or later,
and the S++ Community compiler. The first build downloads dependencies.

## Set up the compiler

From a terminal with JDK 25 on your path, run the following in a directory
where you want to keep the SDK checkout. The commit is the version used to
check this tutorial. If you already have its compiler JAR, set `SPP_CLI` to
the absolute path of that JAR and set `MAVEN_REPO` to your local Maven repository.

```bash
git clone https://github.com/lidonge/spp-basic.git
git -C spp-basic checkout d97f0e6c5eef8ec67a5e5909649383d326555c2e
export MAVEN_REPO="${MAVEN_REPO:-$HOME/.m2/repository}"
mvn -B -f spp-basic/pom.xml -Dmaven.repo.local="$MAVEN_REPO" \
    -pl sdk-tools/basic-cli -am -DskipTests package
export SPP_CLI="$PWD/spp-basic/sdk-tools/basic-cli/target/spp-basic-cli-1.0-SNAPSHOT.jar"
```

Make a folder for your version. Run the rest of the tutorial from that folder
in the same terminal.

```bash
mkdir -p my-wallet/src my-wallet/tests
cd my-wallet
```

## Declare the wallet model

Save this as `src/model.spp`.

{{ source: src/model.spp }}

A **domain** groups business types and services. Every source file in this
project belongs to `walletledger`. Here, `Wallet` is the stored **entity**,
and `Payment` is the **contract** carrying the caller’s instructions.

`quantum long balance` stores whole cents. S++ changes quantum fields by
moving value between positions. `Sender` and `Recipient` are two **roles**
that wallets play in one transfer. The two `take Payment` mappings tell S++
which request field supplies each role’s wallet code.
