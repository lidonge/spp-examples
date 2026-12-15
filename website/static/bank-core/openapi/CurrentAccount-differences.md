# Current Account profile differences

This contract is based on the [BIAN 14.0.0 Semantic API](https://raw.githubusercontent.com/bian-official/public/b58bf4c2c300dd018afc084e9bb24b7adaaa3500/release14.0.0/semantic-apis/oas3%20/yamls/CurrentAccount.yaml) (Apache-2.0). It implements **17 of 34** upstream HTTP operations. Paths, HTTP methods, operation IDs, and the base BIAN payload schemas come from the pinned contract. The direct listener uses an installation-specific loopback port.

| Area | BIAN Semantic API | ServPP profile |
| --- | --- | --- |
| Operation scope | 34 operations | 17 operations listed below |
| Request validation | Shared business object schema | Required JSON body on writes with the listed fields and exact nesting. Query parameters and unlisted body fields are rejected. |
| Transport metadata | BIAN path parameters | The X-* headers below carry local keys, dates or execution options in addition to the BIAN path parameters. |
| Response validation | BIAN response envelopes | HTTP 200 responses populate selected BIAN properties. The OpenAPI file records observed statuses and the supported error responses. |

Uses configured USD or CNY accounts, unsigned minor-unit amount strings and decimal point position 2. Cash deposit execution also takes the received amount in X-Received. An amount block is separate from the ledger movement.

| Method and BIAN path | Profile headers | Accepted JSON leaf fields |
| --- | --- | --- |
| `POST /CurrentAccount/Initiate` | `X-As-Of`, `X-Party` | `AccountCurrency.AccountCurrency.Currencycode`, `AccountDetails.AccountDescription`, `CurrentAccountNumber.AccountIdentification.IdentifierValue`, `ProductInstanceReference.ProductAgreementIdentification.IdentifierValue` |
| `PUT /CurrentAccount/{currentaccountid}/Update` | `X-As-Of` (optional) | `AccountDetails.AccountDescription`, `CurrentAccountNumber.AccountIdentification.IdentifierValue` |
| `PUT /CurrentAccount/{currentaccountid}/Control` | `X-As-Of` (optional) | `AccountStatus`, `CurrentAccountNumber.AccountIdentification.IdentifierValue` |
| `GET /CurrentAccount/{currentaccountid}/Retrieve` | — | — |
| `GET /CurrentAccount/{currentaccountid}/Interest/{interestid}/Retrieve` | — | — |
| `GET /CurrentAccount/{currentaccountid}/Charge/{chargeid}/Retrieve` | — | — |
| `PUT /CurrentAccount/{currentaccountid}/Charge/{chargeid}/Execute` | `X-As-Of` | `FeeAmount.AmountCurrency.Currencycode`, `FeeAmount.AmountValue`, `FeeAmount.DecimalPointPosition` |
| `POST /CurrentAccount/{currentaccountid}/DebitandCredit/Initiate` | `X-As-Of` (optional), `X-Record-Key` | `WihdrawalTransactionAmount.AmountCurrency.Currencycode`, `WihdrawalTransactionAmount.AmountValue`, `WihdrawalTransactionAmount.DecimalPointPosition` |
| `GET /CurrentAccount/{currentaccountid}/DebitandCredit/{debitandcreditid}/Retrieve` | — | — |
| `PUT /CurrentAccount/{currentaccountid}/DebitandCredit/{debitandcreditid}/Execute` | `X-As-Of` | `WihdrawalTransactionAmount.AmountCurrency.Currencycode`, `WihdrawalTransactionAmount.AmountValue`, `WihdrawalTransactionAmount.DecimalPointPosition` |
| `PUT /CurrentAccount/{currentaccountid}/Interest/{interestid}/Execute` | `X-As-Of` | `InterestAmount.AmountCurrency.Currencycode`, `InterestAmount.AmountValue`, `InterestAmount.DecimalPointPosition` |
| `PUT /CurrentAccount/{currentaccountid}/Deposit/{depositid}/Execute` | `X-As-Of`, `X-Received` | `DepositTransactionAmount.AmountCurrency.Currencycode`, `DepositTransactionAmount.AmountValue`, `DepositTransactionAmount.DecimalPointPosition` |
| `GET /CurrentAccount/{currentaccountid}/AmountBlock/{amountblockid}/Retrieve` | — | — |
| `PUT /CurrentAccount/{currentaccountid}/AmountBlock/{amountblockid}/Update` | `X-As-Of` (optional) | `AmountBlockAmount.AmountCurrency.Currencycode`, `AmountBlockAmount.AmountValue`, `AmountBlockAmount.DecimalPointPosition` |
| `POST /CurrentAccount/{currentaccountid}/Deposit/Initiate` | `X-As-Of` (optional), `X-Record-Key` | `DepositTransactionAmount.AmountCurrency.Currencycode`, `DepositTransactionAmount.AmountValue`, `DepositTransactionAmount.DecimalPointPosition` |
| `POST /CurrentAccount/{currentaccountid}/AmountBlock/Initiate` | `X-As-Of` (optional), `X-Record-Key` | `AmountBlockAmount.AmountCurrency.Currencycode`, `AmountBlockAmount.AmountValue`, `AmountBlockAmount.DecimalPointPosition` |
| `GET /CurrentAccount/{currentaccountid}/Deposit/{depositid}/Retrieve` | — | — |
