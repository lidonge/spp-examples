# Position Keeping profile differences

This contract is based on the [BIAN 14.0.0 Semantic API](https://raw.githubusercontent.com/bian-official/public/b58bf4c2c300dd018afc084e9bb24b7adaaa3500/release14.0.0/semantic-apis/oas3%20/yamls/PositionKeeping.yaml) (Apache-2.0). It implements **5 of 7** upstream HTTP operations. Paths, HTTP methods, operation IDs, and the base BIAN payload schemas come from the pinned contract. The direct listener uses an installation-specific loopback port.

| Area | BIAN Semantic API | ServPP profile |
| --- | --- | --- |
| Operation scope | 7 operations | 5 operations listed below |
| Request validation | Shared business object schema | Required JSON body on writes with the listed fields and exact nesting. Query parameters and unlisted body fields are rejected. |
| Transport metadata | BIAN path parameters | The X-* headers below carry local keys, dates or execution options in addition to the BIAN path parameters. |
| Response validation | BIAN response envelopes | HTTP 200 responses populate selected BIAN properties. The OpenAPI file records observed statuses and the supported error responses. |

Initiation binds the log to a configured currency. Capture accepts a confirmed transfer reference and requires a projector bearer credential. Retrieval is scoped to the log key.

| Method and BIAN path | Profile headers | Accepted JSON leaf fields |
| --- | --- | --- |
| `POST /PositionKeeping/Initiate` | `X-As-Of` (optional), `X-Record-Key` | `BaseCurrency.Currencycode` |
| `PUT /PositionKeeping/{positionkeepingid}/Control` | `X-As-Of` (optional) | `Status.StatusReason` |
| `GET /PositionKeeping/{positionkeepingid}/Retrieve` | — | — |
| `PUT /PositionKeeping/{positionkeepingid}/FinancialTransactionCapture/{financialtransactioncaptureid}/Capture` | `X-As-Of` (optional), projector bearer | `PostingTransaction.TransactionIdentification.IdentifierValue` |
| `GET /PositionKeeping/{positionkeepingid}/FinancialTransactionCapture/{financialtransactioncaptureid}/Retrieve` | — | — |
