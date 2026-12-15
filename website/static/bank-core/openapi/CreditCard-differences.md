# Credit Card profile differences

This contract is based on the [BIAN 14.0.0 Semantic API](https://raw.githubusercontent.com/bian-official/public/b58bf4c2c300dd018afc084e9bb24b7adaaa3500/release14.0.0/semantic-apis/oas3%20/yamls/CreditCard.yaml) (Apache-2.0). It implements **2 of 28** upstream HTTP operations. Paths, HTTP methods, operation IDs, and the base BIAN payload schemas come from the pinned contract. The direct listener uses an installation-specific loopback port.

| Area | BIAN Semantic API | ServPP profile |
| --- | --- | --- |
| Operation scope | 28 operations | 2 operations listed below |
| Request validation | Shared business object schema | Required JSON body on writes with the listed fields and exact nesting. Query parameters and unlisted body fields are rejected. |
| Transport metadata | BIAN path parameters | The X-* headers below carry local keys, dates or execution options in addition to the BIAN path parameters. |
| Response validation | BIAN response envelopes | HTTP 200 responses populate selected BIAN properties. The OpenAPI file records observed statuses and the supported error responses. |

Only the Repayment behaviour qualifier is exposed. The repayment and receipt are scoped to the party and card. An issuer-side integration must be configured for this feature.

| Method and BIAN path | Profile headers | Accepted JSON leaf fields |
| --- | --- | --- |
| `PUT /CreditCard/{creditcardid}/Repayment/{repaymentid}/Execute` | `X-As-Of`, `X-Party` | `RepaymentTransactionAmount.AmountCurrency.Currencycode`, `RepaymentTransactionAmount.AmountValue`, `RepaymentTransactionAmount.DecimalPointPosition`, `RepaymentTransactionCurrency.Currencycode`, `RepaymentTransactionPayerProductInstanceReference.ProductAgreementIdentification.IdentifierValue`, `RepaymentTransactionType`, `RepaymentTransactionValueDate.DateContent` |
| `GET /CreditCard/{creditcardid}/Repayment/{repaymentid}/Retrieve` | `X-Party` | — |
