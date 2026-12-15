# Consumer Loan profile differences

This contract is based on the [BIAN 14.0.0 Semantic API](https://raw.githubusercontent.com/bian-official/public/b58bf4c2c300dd018afc084e9bb24b7adaaa3500/release14.0.0/semantic-apis/oas3%20/yamls/ConsumerLoan.yaml) (Apache-2.0). It implements **11 of 29** upstream HTTP operations. Paths, HTTP methods, operation IDs, and the base BIAN payload schemas come from the pinned contract. The direct listener uses an installation-specific loopback port.

| Area | BIAN Semantic API | ServPP profile |
| --- | --- | --- |
| Operation scope | 29 operations | 11 operations listed below |
| Request validation | Shared business object schema | Required JSON body on writes with the listed fields and exact nesting. Query parameters and unlisted body fields are rejected. |
| Transport metadata | BIAN path parameters | The X-* headers below carry local keys, dates or execution options in addition to the BIAN path parameters. |
| Response validation | BIAN response envelopes | HTTP 200 responses populate selected BIAN properties. The OpenAPI file records observed statuses and the supported error responses. |

Opening and repayment are checked against dated loan terms. Disbursement is read-only over HTTP. Interest operations accept X-Action with Interest or Capitalise. Execute Charge requires X-Advance in minor units. Money amounts use unsigned minor-unit strings and decimal point position 2.

| Method and BIAN path | Profile headers | Accepted JSON leaf fields |
| --- | --- | --- |
| `POST /ConsumerLoan/Initiate` | `X-As-Of`, `X-Authority`, `X-Branch`, `X-Line`, `X-Linked`, `X-Party` | `ConsumerLoanNumber.AccountIdentification.IdentifierValue`, `LoanAmount.AmountCurrency.Currencycode`, `LoanAmount.AmountValue`, `LoanAmount.DecimalPointPosition`, `LoanType`, `ProductInstanceReference.LoanProductIdentifier.IdentifierValue` |
| `PUT /ConsumerLoan/{consumerloanid}/Update` | `X-As-Of` (optional), `X-Party` | `ConsumerLoanNumber.AccountIdentification.IdentifierValue`, `CustomerCommentary.CorrespondenceContent` |
| `PUT /ConsumerLoan/{consumerloanid}/Control` | `X-As-Of` (optional), `X-Party` | `ConsumerLoanNumber.AccountIdentification.IdentifierValue`, `RestrictionOptionSetting.AccountRestrictionType` |
| `GET /ConsumerLoan/{consumerloanid}/Retrieve` | `X-Party` | — |
| `GET /ConsumerLoan/{consumerloanid}/Interest/{interestid}/Retrieve` | `X-Action` (optional), `X-Party` | — |
| `PUT /ConsumerLoan/{consumerloanid}/Charge/{chargeid}/Execute` | `X-Advance`, `X-As-Of`, `X-Party` | `FeeAmount.AmountCurrency.Currencycode`, `FeeAmount.AmountValue`, `FeeAmount.DecimalPointPosition` |
| `GET /ConsumerLoan/{consumerloanid}/Charge/{chargeid}/Retrieve` | `X-Party` | — |
| `GET /ConsumerLoan/{consumerloanid}/Disbursement/{disbursementid}/Retrieve` | `X-Party` | — |
| `PUT /ConsumerLoan/{consumerloanid}/Repayment/{repaymentid}/Execute` | `X-As-Of`, `X-Party` | `RepaymentTransactionAmount.AmountCurrency.Currencycode`, `RepaymentTransactionAmount.AmountValue`, `RepaymentTransactionAmount.DecimalPointPosition` |
| `GET /ConsumerLoan/{consumerloanid}/Repayment/{repaymentid}/Retrieve` | `X-Party` | — |
| `PUT /ConsumerLoan/{consumerloanid}/Interest/{interestid}/Execute` | `X-Action` (optional), `X-As-Of`, `X-Party` | `InterestAccrualAmount.AmountCurrency.Currencycode`, `InterestAccrualAmount.AmountValue`, `InterestAccrualAmount.DecimalPointPosition` |
