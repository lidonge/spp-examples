# Term Deposit profile differences

This contract is based on the [BIAN 14.0.0 Semantic API](https://raw.githubusercontent.com/bian-official/public/b58bf4c2c300dd018afc084e9bb24b7adaaa3500/release14.0.0/semantic-apis/oas3%20/yamls/TermDeposit.yaml) (Apache-2.0). It implements **13 of 35** upstream HTTP operations. Paths, HTTP methods, operation IDs, and the base BIAN payload schemas come from the pinned contract. The direct listener uses an installation-specific loopback port.

| Area | BIAN Semantic API | ServPP profile |
| --- | --- | --- |
| Operation scope | 35 operations | 13 operations listed below |
| Request validation | Shared business object schema | Required JSON body on writes with the listed fields and exact nesting. Query parameters and unlisted body fields are rejected. |
| Transport metadata | BIAN path parameters | The X-* headers below carry local keys, dates or execution options in addition to the BIAN path parameters. |
| Response validation | BIAN response envelopes | HTTP 200 responses populate selected BIAN properties. The OpenAPI file records observed statuses and the supported error responses. |

Money amounts use unsigned minor-unit strings and decimal point position 2. X-Months selects a permitted term on opening. Interest execution uses X-Action with Accrue or Capitalise. Debit and credit execution uses Early or Maturity. Rollover updates an instruction.

| Method and BIAN path | Profile headers | Accepted JSON leaf fields |
| --- | --- | --- |
| `PUT /TermDeposit/{termdepositid}/Control` | `X-As-Of` (optional), `X-Party` | `AccountDetails.AccountStatus.AccountStatus.StatusReason`, `AccountNumber.AccountIdentification.IdentifierValue` |
| `PUT /TermDeposit/{termdepositid}/DebitandCredit/{debitandcreditid}/Execute` | `X-Action`, `X-As-Of`, `X-Party` | `WihdrawalTransactionAmount.AmountCurrency.Currencycode`, `WihdrawalTransactionAmount.AmountValue`, `WihdrawalTransactionAmount.DecimalPointPosition` |
| `PUT /TermDeposit/{termdepositid}/Deposit/{depositid}/Execute` | `X-As-Of`, `X-Party` | `DepositTransactionAmount.AmountCurrency.Currencycode`, `DepositTransactionAmount.AmountValue`, `DepositTransactionAmount.DecimalPointPosition` |
| `PUT /TermDeposit/{termdepositid}/Interest/{interestid}/Execute` | `X-Action`, `X-As-Of`, `X-Party` | `InterestAmount.AmountCurrency.Currencycode`, `InterestAmount.AmountValue`, `InterestAmount.DecimalPointPosition` |
| `POST /TermDeposit/Initiate` | `X-As-Of`, `X-Months` (optional), `X-Party` | `AccountCurrency.AccountCurrency.Currencycode`, `AccountDetails.AccountDescription`, `AccountNumber.AccountIdentification.IdentifierValue`, `InitialDepositPayerAccountReference.AccountIdentification.AccountIdentification.IdentifierValue`, `ProductInstanceReference.ProductAgreementIdentification.IdentifierValue` |
| `POST /TermDeposit/{termdepositid}/DebitandCredit/Initiate` | `X-As-Of` (optional), `X-Party`, `X-Record-Key` | `WihdrawalTransactionAmount.AmountCurrency.Currencycode`, `WihdrawalTransactionAmount.AmountValue`, `WihdrawalTransactionAmount.DecimalPointPosition` |
| `POST /TermDeposit/{termdepositid}/Deposit/Initiate` | `X-As-Of` (optional), `X-Party`, `X-Record-Key` | `DepositTransactionAmount.AmountCurrency.Currencycode`, `DepositTransactionAmount.AmountValue`, `DepositTransactionAmount.DecimalPointPosition` |
| `GET /TermDeposit/{termdepositid}/Retrieve` | `X-Party` | — |
| `GET /TermDeposit/{termdepositid}/DebitandCredit/{debitandcreditid}/Retrieve` | `X-Party` | — |
| `GET /TermDeposit/{termdepositid}/Deposit/{depositid}/Retrieve` | `X-Party` | — |
| `GET /TermDeposit/{termdepositid}/Interest/{interestid}/Retrieve` | `X-Party` | — |
| `PUT /TermDeposit/{termdepositid}/Update` | `X-As-Of` (optional), `X-Party` | `AccountDetails.AccountDescription`, `AccountNumber.AccountIdentification.IdentifierValue` |
| `PUT /TermDeposit/{termdepositid}/Rollover/{rolloverid}/Update` | `X-As-Of` (optional), `X-Party` | `RenewalDocumentSummary` |
