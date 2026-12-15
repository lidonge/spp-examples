# Savings Account profile differences

This contract is based on the [BIAN 14.0.0 Semantic API](https://raw.githubusercontent.com/bian-official/public/b58bf4c2c300dd018afc084e9bb24b7adaaa3500/release14.0.0/semantic-apis/oas3%20/yamls/SavingsAccount.yaml) (Apache-2.0). It implements **17 of 34** upstream HTTP operations. Paths, HTTP methods, operation IDs, and the base BIAN payload schemas come from the pinned contract. The direct listener uses an installation-specific loopback port.

| Area | BIAN Semantic API | ServPP profile |
| --- | --- | --- |
| Operation scope | 34 operations | 17 operations listed below |
| Request validation | Shared business object schema | Required JSON body on writes with the listed fields and exact nesting. Query parameters and unlisted body fields are rejected. |
| Transport metadata | BIAN path parameters | The X-* headers below carry local keys, dates or execution options in addition to the BIAN path parameters. |
| Response validation | BIAN response envelopes | HTTP 200 responses populate selected BIAN properties. The OpenAPI file records observed statuses and the supported error responses. |

Products determine eligibility, limits and interest terms. Money amounts use unsigned minor-unit strings and decimal point position 2. Cash deposit execution takes X-Received. Interest execution uses X-Action with Accrue or Capitalise.

| Method and BIAN path | Profile headers | Accepted JSON leaf fields |
| --- | --- | --- |
| `PUT /SavingsAccount/{savingsaccountid}/Control` | `X-As-Of` (optional), `X-Party` | `AccountDetails.AccountStatus.AccountStatus.StatusReason`, `SavingsAccountNumber.AccountIdentification.IdentifierValue` |
| `PUT /SavingsAccount/{savingsaccountid}/Charge/{chargeid}/Execute` | `X-As-Of`, `X-Party` | `FeeAmount.AmountCurrency.Currencycode`, `FeeAmount.AmountValue`, `FeeAmount.DecimalPointPosition` |
| `PUT /SavingsAccount/{savingsaccountid}/DebitandCredit/{debitandcreditid}/Execute` | `X-As-Of`, `X-Party` | `WihdrawalTransactionAmount.AmountCurrency.Currencycode`, `WihdrawalTransactionAmount.AmountValue`, `WihdrawalTransactionAmount.DecimalPointPosition` |
| `PUT /SavingsAccount/{savingsaccountid}/Deposit/{depositid}/Execute` | `X-As-Of`, `X-Party`, `X-Received` | `DepositTransactionAmount.AmountCurrency.Currencycode`, `DepositTransactionAmount.AmountValue`, `DepositTransactionAmount.DecimalPointPosition` |
| `PUT /SavingsAccount/{savingsaccountid}/Interest/{interestid}/Execute` | `X-Action`, `X-As-Of`, `X-Party` | `InterestAmount.AmountCurrency.Currencycode`, `InterestAmount.AmountValue`, `InterestAmount.DecimalPointPosition` |
| `POST /SavingsAccount/Initiate` | `X-As-Of`, `X-Party` | `AccountCurrency.AccountCurrency.Currencycode`, `AccountDetails.AccountDescription`, `ProductInstanceReference.ProductAgreementIdentification.IdentifierValue`, `SavingsAccountNumber.AccountIdentification.IdentifierValue` |
| `POST /SavingsAccount/{savingsaccountid}/AmountBlock/Initiate` | `X-As-Of` (optional), `X-Party`, `X-Record-Key` | `AmountBlockAmount.AmountCurrency.Currencycode`, `AmountBlockAmount.AmountValue`, `AmountBlockAmount.DecimalPointPosition` |
| `POST /SavingsAccount/{savingsaccountid}/DebitandCredit/Initiate` | `X-As-Of` (optional), `X-Party`, `X-Record-Key` | `WihdrawalTransactionAmount.AmountCurrency.Currencycode`, `WihdrawalTransactionAmount.AmountValue`, `WihdrawalTransactionAmount.DecimalPointPosition` |
| `POST /SavingsAccount/{savingsaccountid}/Deposit/Initiate` | `X-As-Of` (optional), `X-Party`, `X-Record-Key` | `DepositTransactionAmount.AmountCurrency.Currencycode`, `DepositTransactionAmount.AmountValue`, `DepositTransactionAmount.DecimalPointPosition` |
| `GET /SavingsAccount/{savingsaccountid}/Retrieve` | `X-Party` | — |
| `GET /SavingsAccount/{savingsaccountid}/AmountBlock/{amountblockid}/Retrieve` | `X-Party` | — |
| `GET /SavingsAccount/{savingsaccountid}/Charge/{chargeid}/Retrieve` | `X-Party` | — |
| `GET /SavingsAccount/{savingsaccountid}/DebitandCredit/{debitandcreditid}/Retrieve` | `X-Party` | — |
| `GET /SavingsAccount/{savingsaccountid}/Deposit/{depositid}/Retrieve` | `X-Party` | — |
| `GET /SavingsAccount/{savingsaccountid}/Interest/{interestid}/Retrieve` | `X-Party` | — |
| `PUT /SavingsAccount/{savingsaccountid}/Update` | `X-As-Of` (optional), `X-Party` | `AccountDetails.AccountDescription`, `SavingsAccountNumber.AccountIdentification.IdentifierValue` |
| `PUT /SavingsAccount/{savingsaccountid}/AmountBlock/{amountblockid}/Update` | `X-As-Of` (optional), `X-Party` | `AmountBlockAmount.AmountCurrency.Currencycode`, `AmountBlockAmount.AmountValue`, `AmountBlockAmount.DecimalPointPosition` |
