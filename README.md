# S++: the language of value

S++ is a language for business software in any industry: you write the business rules, and the compiler generates the rest. The rules are short enough for people to review line by line again, balances change only by arrow transfers that debit and credit together or not at all, and converted legacy programs are checked against a reference implementation.

- **Concise:** AWS CardDemo bill payment (`COBIL00C`) is 572 COBOL lines and 74 lines of S++ (the book's counting rule); redundancy is treated as a defect and the compiler reports it.
- **Transfers only:** `a.balance -> b.clearing : amount;` is the only way to change a balance.
- **Comparison results:** AWS CardDemo, 44 programs, 3,558 comparison cases, 0 differences. IBM GENAPP, 31 programs. 746 operations compared with a Java translation of the COBOL in a simulated CICS/Db2 environment; 0 differences on these fixtures. The tests cover the generated cases, not all possible inputs.

**Try it now:** [CardDemo](https://servpp.com/demo/carddemo/) · [GENAPP](https://servpp.com/demo/genapp/) · [Exchange](https://servpp.com/demo/exchange/), in the browser. CardDemo, GENAPP and the Exchange walkthrough open without signing in. Trading requires a platform account.

**[Live demos](https://servpp.com/demos/)** · **[Get started](https://servpp.com/get-started/)** · **[Read the book](https://servpp.com/book/)** · **[S++ Community (spp-basic)](https://github.com/lidonge/spp-basic)**

S++ describes business systems through participants, roles, atomic services, scenarios and explicit consistency boundaries. APP and PHY select how those business descriptions run.

**[Read the English book](https://servpp.com/book/)** · **[Browse demo source](https://servpp.com/sources/)** · **[Project website](https://servpp.com/)** · **[Report an issue](https://github.com/lidonge/spp-examples/issues)**

Petstore and bank demos use the S++ Community compiler/runtime (the open-source
edition, formerly called basic) by default. The Petstore `testing` environment
deploys domains as separate processes, which needs S++ Enterprise; the `develop`
environment runs in one process with S++ Community.
Missing optional official enhancements produce compilation warnings rather than
blocking generation. Ordinary full-field persistence and optimistic revision
checks remain enabled; replay, duplicate suppression and other absent enhanced
services are not promised by the fallback. Use `-Penhanced` only when the separately
supplied `generator-enhanced` and `appframe-enhanced` artifacts are installed.
No commercial implementation source is copied here. See [toolchain setup](docs/toolchain.md).

## Start here

| Material | What it contains |
| --- | --- |
| [English book](book/en/README.md) | Seven parts, 39 chapters and six appendices; modeling, language mechanisms and engineering practice |
| [Petstore](demos/petstore/README.md) | Customer and product domains, cart, ordering, payment, fulfillment, returns and reservations |
| [Bank deposits](demos/bank-deposit/README.md) | Zero-balance opening, conserved cash deposits, repayment allocation, postings and reversals |
| [Website tools](website/README.md) | Static book rendering, source browsing, downloads and link checks |

The current demonstrations are English-first and use US dollars (USD). Bank currency-specific legacy rules remain intact. All demo production business Java is generated from SPP/APP/PHY sources; Java acceptance tests prepare participants, invoke generated services and assert results.

## License boundaries

**Demo and website code: MIT. Book: all rights reserved.**

The book is publicly published for reading, with no open-source or Creative Commons license. Its manuscripts, publications and companion references under `book/` are governed by [the book copyright notice](book/COPYRIGHT.md). The [repository license](LICENSE) explains which code is MIT-licensed. Publishing the book alongside the demos does not apply MIT to the book.

## Run a demonstration

Requirements: JDK 25 and Maven 3.9+. The compiler is open source: build it once from [S++ Community (spp-basic)](https://github.com/lidonge/spp-basic) with `mvn -Pbasic -DskipTests install` (the command in its README), which installs `com.servpp:generator` and `com.servpp:appframe` (default version `1.0-SNAPSHOT`) into your local Maven repository. See [toolchain setup](docs/toolchain.md).

Then, from this repository:

```bash
mvn -pl :petstore-demo -am package -DskipTests
./demos/petstore/run-demo.sh web
# http://127.0.0.1:8086/

mvn -pl :bank-deposit-demo -am package -DskipTests
./demos/bank-deposit/run-demo.sh web
# http://127.0.0.1:8089/
```

Use fresh, isolated demonstration databases to see English seed facts. Existing order names and prices are historical snapshots and are not overwritten by a language or catalogue change. These demonstrations are not connected to real payment providers.

## Build the public website

This path needs Python and Markdown, and does not need the S++ SDK:

```bash
python3 -m venv .venv
.venv/bin/pip install -r website/requirements.txt
.venv/bin/python website/build_book.py
python3 website/check_site.py
python3 -m http.server 18777 --directory website/dist
```

Generated pages are not separately maintained or committed. The book, demo files and website tools in this repository are the authoritative inputs. The production site is `https://servpp.com/`.

## Contributing and verification

Use [Issues](https://github.com/lidonge/spp-examples/issues) for questions, corrections and reproducible problems. Read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes; book corrections do not change the book's reserved-rights status.

[Migration and maintenance](docs/migration.md) describes the split from the compiler workspace, checks and remaining toolchain requirements. Older experimental samples remain in the compiler workspace and are not presented here as current implementations.
