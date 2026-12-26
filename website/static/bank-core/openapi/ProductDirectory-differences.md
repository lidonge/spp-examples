# Product Directory profile differences

This contract is based on the [BIAN 14.0.0 Semantic API](https://raw.githubusercontent.com/bian-official/public/b58bf4c2c300dd018afc084e9bb24b7adaaa3500/release14.0.0/semantic-apis/oas3%20/yamls/ProductDirectory.yaml) (Apache-2.0). It implements **7 of 16** upstream HTTP operations. Paths, HTTP methods, operation IDs, and the base BIAN payload schemas come from the pinned contract. The direct listener uses an installation-specific loopback port.

| Area | BIAN Semantic API | ServPP profile |
| --- | --- | --- |
| Operation scope | 16 operations | 7 operations listed below |
| Request validation | Shared business object schema | Required JSON body on writes with the listed fields and exact nesting. Query parameters and unlisted body fields are rejected. |
| Transport metadata | BIAN path parameters | The X-* headers below carry local keys, dates or execution options in addition to the BIAN path parameters. |
| Response validation | BIAN response envelopes | HTTP 200 responses populate selected BIAN properties. The OpenAPI file records observed statuses and the supported error responses. |

One legal entity is configured per listener. Publication freezes a dated version and its servicing and operations rules. Update publishes a new effective version. Rule references and product terms are resolved at X-As-Of.

| Method and BIAN path | Profile headers | Accepted JSON leaf fields |
| --- | --- | --- |
| `PUT /ProductDirectory/{productdirectoryid}/Update` | `X-As-Of` (optional), `X-Currency`, `X-Operations`, `X-Record-Key` (optional), `X-Servicing` | `DirectoryEntryDate.DateContent`, `DirectoryEntryStatus.StatusValidityPeriod.ToDateTime.DateTimeContent`, `ProductVersion` |
| `POST /ProductDirectory/Register` | `X-As-Of` (optional), `X-Currency`, `X-Operations`, `X-Record-Key`, `X-Servicing` | `DirectoryEntryDate.DateContent`, `DirectoryEntryStatus.StatusValidityPeriod.ToDateTime.DateTimeContent`, `ProductVersion` |
| `POST /ProductDirectory/{productdirectoryid}/Operations/Register` | `X-As-Of`, `X-Currency` | `ProductandServiceConfigurationParameterDescription` |
| `GET /ProductDirectory/{productdirectoryid}/Operations/{operationsid}/Retrieve` | `X-As-Of`, `X-Currency` | — |
| `GET /ProductDirectory/{productdirectoryid}/Retrieve` | `X-As-Of`, `X-Currency` | — |
| `POST /ProductDirectory/{productdirectoryid}/Servicing/Register` | `X-As-Of`, `X-Currency` | `ProductandServiceFeature.ProductFeatureSpecification` |
| `GET /ProductDirectory/{productdirectoryid}/Servicing/{servicingid}/Retrieve` | `X-As-Of`, `X-Currency` | — |
