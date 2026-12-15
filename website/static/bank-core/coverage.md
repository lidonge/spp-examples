# Bank-core coverage

This bank-core capability demonstration was built with S++ on the Ledger Core and mapped to BIAN Service Landscape 14.0. It implements 87 of 214 HTTP operations across 10 mapped service domains. Two additional payment domains are internal workflow components.

The 2026-12-15 build `94f677fa5dc2b613f7b96e4b996bf4fbc8caabbb` passed 673 LOCAL and 719 central QService HTTP contract checks.

| Service domain | Implemented / BIAN 14.0 | Status | LOCAL + / − | Centralized QService + / − | Contract | Profile differences |
| --- | ---: | --- | ---: | ---: | --- | --- |
| Party Reference Data Directory | 6 / 17 | tested | 16 / 9 | 17 / 9 | [YAML](openapi/PartyReferenceDataDirectory.yaml) | [Differences](openapi/PartyReferenceDataDirectory-differences.md) |
| Product Directory | 7 / 16 | tested | 71 / 11 | 74 / 11 | [YAML](openapi/ProductDirectory.yaml) | [Differences](openapi/ProductDirectory-differences.md) |
| Position Keeping | 5 / 7 | tested | 51 / 45 | 55 / 48 | [YAML](openapi/PositionKeeping.yaml) | [Differences](openapi/PositionKeeping-differences.md) |
| Financial Accounting | 5 / 7 | tested | 53 / 47 | 57 / 50 | [YAML](openapi/FinancialAccounting.yaml) | [Differences](openapi/FinancialAccounting-differences.md) |
| Current Account | 17 / 34 | tested | 72 / 27 | 85 / 32 | [YAML](openapi/CurrentAccount.yaml) | [Differences](openapi/CurrentAccount-differences.md) |
| Payment Order Initiation | 4 / 7 | tested | 20 / 9 | 24 / 9 | [YAML](openapi/PaymentOrderInitiation.yaml) | [Differences](openapi/PaymentOrderInitiation-differences.md) |
| Savings Account | 17 / 34 | tested | 69 / 29 | 70 / 29 | [YAML](openapi/SavingsAccount.yaml) | [Differences](openapi/SavingsAccount-differences.md) |
| Term Deposit | 13 / 35 | tested | 46 / 22 | 46 / 22 | [YAML](openapi/TermDeposit.yaml) | [Differences](openapi/TermDeposit-differences.md) |
| Consumer Loan | 11 / 29 | tested | 36 / 19 | 37 / 21 | [YAML](openapi/ConsumerLoan.yaml) | [Differences](openapi/ConsumerLoan-differences.md) |
| Credit Card | 2 / 28 | tested | 6 / 15 | 6 / 17 | [YAML](openapi/CreditCard.yaml) | [Differences](openapi/CreditCard-differences.md) |
| Payment Order | 0 / — | internal | — | — | — | [Differences](openapi/PaymentOrder-differences.md) |
| Payment Execution | 0 / — | internal | — | — | — | [Differences](openapi/PaymentExecution-differences.md) |

The test columns count positive and negative HTTP checks in each mode.

See the [conformance report](conformance-report.md).

[Explore the Ledger Core (QService)](https://servpp.com/product/qservice/) · [Contact sales](mailto:sales@servpp.com?subject=Ledger%20Core)

BIAN is a trademark of its owner. This demonstration is not affiliated with or endorsed by BIAN.
