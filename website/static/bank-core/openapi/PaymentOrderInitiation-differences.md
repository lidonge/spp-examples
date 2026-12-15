# Payment Order Initiation profile differences

This contract is based on the [BIAN 14.0.0 Semantic API](https://raw.githubusercontent.com/bian-official/public/b58bf4c2c300dd018afc084e9bb24b7adaaa3500/release14.0.0/semantic-apis/oas3%20/yamls/PaymentOrderInitiation.yaml) (Apache-2.0). It implements **4 of 7** upstream HTTP operations. Paths, HTTP methods, operation IDs, and the base BIAN payload schemas come from the pinned contract. The direct listener uses an installation-specific loopback port.

| Area | BIAN Semantic API | ServPP profile |
| --- | --- | --- |
| Operation scope | 7 operations | 4 operations listed below |
| Request validation | Shared business object schema | Required JSON body on writes with the listed fields and exact nesting. Query parameters and unlisted body fields are rejected. |
| Transport metadata | BIAN path parameters | The X-* headers below carry local keys, dates or execution options in addition to the BIAN path parameters. |
| Response validation | BIAN response envelopes | HTTP 200 responses populate selected BIAN properties. The OpenAPI file records observed statuses and the supported error responses. |

Supports same-entity, same-currency internal transfers. Initiation records the proposal. Exchange takes AGREED or CANCELLED and returns order status. A confirmed transfer reference identifies settlement. No external clearing is exposed.

| Method and BIAN path | Profile headers | Accepted JSON leaf fields |
| --- | --- | --- |
| `POST /PaymentOrderInitiation/Initiate` | `X-As-Of`, `X-Party`, `X-Record-Key` | `Amount.AmountCurrency.Currencycode`, `Amount.AmountValue`, `Amount.DecimalPointPosition`, `CustomerReference.PartyReference`, `Date.DateTimeContent`, `PayeeProductInstanceReference.ProductAgreementIdentification.IdentifierValue`, `PayerProductInstanceReference.ProductAgreementIdentification.IdentifierValue` |
| `GET /PaymentOrderInitiation/{paymentorderinitiationid}/Retrieve` | — | — |
| `PUT /PaymentOrderInitiation/{paymentorderinitiationid}/OrderInitiation/{orderinitiationid}/Exchange` | `X-As-Of`, `X-Party` | `PaymentOrderProcedureInstanceStatus.StatusReason` |
| `GET /PaymentOrderInitiation/{paymentorderinitiationid}/OrderInitiation/{orderinitiationid}/Retrieve` | — | — |
