# Party Reference Data Directory profile differences

This contract is based on the [BIAN 14.0.0 Semantic API](https://raw.githubusercontent.com/bian-official/public/b58bf4c2c300dd018afc084e9bb24b7adaaa3500/release14.0.0/semantic-apis/oas3%20/yamls/PartyReferenceDataDirectory.yaml) (Apache-2.0). It implements **6 of 17** upstream HTTP operations. Paths, HTTP methods, operation IDs, and the base BIAN payload schemas come from the pinned contract. The direct listener uses an installation-specific loopback port.

| Area | BIAN Semantic API | ServPP profile |
| --- | --- | --- |
| Operation scope | 17 operations | 6 operations listed below |
| Request validation | Shared business object schema | Required JSON body on writes with the listed fields and exact nesting. Query parameters and unlisted body fields are rejected. |
| Transport metadata | BIAN path parameters | The X-* headers below carry local keys, dates or execution options in addition to the BIAN path parameters. |
| Response validation | BIAN response envelopes | HTTP 200 responses populate selected BIAN properties. The OpenAPI file records observed statuses and the supported error responses. |

A party has one primary identifier and one maintained reference in this profile. Control takes OPEN or CLOSED in X-Control. Update uses the same primary identifier as the route.

| Method and BIAN path | Profile headers | Accepted JSON leaf fields |
| --- | --- | --- |
| `POST /PartyReferenceDataDirectory/Register` | `X-As-Of` (optional) | `PartyReference.PartyIdentification.PartyIdentification.IdentifierValue`, `PartyReference.PartyName.Name`, `PartyType` |
| `PUT /PartyReferenceDataDirectory/{partyreferencedatadirectoryid}/Control` | `X-As-Of` (optional), `X-Control` | `PartyReference.PartyIdentification.PartyIdentification.IdentifierValue` |
| `PUT /PartyReferenceDataDirectory/{partyreferencedatadirectoryid}/Update` | `X-As-Of` (optional) | `PartyReference.PartyIdentification.PartyIdentification.IdentifierValue`, `PartyReference.PartyName.Name`, `PartyType` |
| `GET /PartyReferenceDataDirectory/{partyreferencedatadirectoryid}/Retrieve` | — | — |
| `PUT /PartyReferenceDataDirectory/{partyreferencedatadirectoryid}/Reference/{referenceid}/Update` | `X-As-Of` (optional) | `PartyFullLegalName.Name` |
| `GET /PartyReferenceDataDirectory/{partyreferencedatadirectoryid}/Reference/{referenceid}/Retrieve` | — | — |
