# Privacy Policy

Last updated: 2026-12-16

AetherHome LLC, United States, is the controller of personal data for the ServPP platform and SDK. Contact us at [privacy@servpp.top](mailto:privacy@servpp.top).

## What we collect

- **Account and sign-in data.** We use your account email, the phone number you provide if you use phone verification, and your Google account identifier and email if you choose Google sign-in.
- **SDK and conversion data.** We use SDK device tokens and installation identifiers, usage counters and source hashes to authorize the SDK and count conversions. Usage reports can also contain program identifiers, effective line counts, test counts and acceptance results. Source code and test data stay on your device. We never collect your source code through the SDK or conversion tooling.
- **Project and connection data.** If you register a conversion project, we receive the project details and source inventory summary you submit. We also process IP address information to enforce request limits and protect the service.
- **Order and support data.** We receive order and subscription references and payment status from Paddle to activate and manage plans and credits. We also receive the information you send us when contacting support. Paddle handles payment details and we never see your card numbers.

## Why we use the data

- **To carry out our contract with you.** We use account, sign-in, device and usage data to run your account, verify access, enforce plan entitlements, record credit usage and provide support.
- **For our legitimate interests.** We protect the service and accounts, prevent fraud and duplicate claims, troubleshoot errors and keep transaction records accurate.
- **To comply with legal obligations.** We keep or disclose records where required by accounting, tax or other applicable law.
- **With your consent where required.** You may withdraw consent at any time for processing that relies on it. This does not affect processing that took place before you withdrew consent.

## Payments and service providers

Paddle.com is the reseller and merchant of record. Paddle handles checkout, billing, taxes and refunds and processes payment data under its own [Privacy Policy](https://www.paddle.com/legal/privacy) and [Buyer Terms](https://www.paddle.com/legal/checkout-buyer-terms).

Google provides optional sign-in. We use our ServPP mail service to deliver verification and account emails. Google also hosts the public Gmail support inbox. Twilio Verify delivers SMS verification when you use that option. We share the information each service needs to perform its function.

## Retention

We keep account and device information while needed to provide and secure your account. We keep usage and order records as long as needed to administer credits and entitlements, resolve disputes or meet legal obligations. After account closure we remove account data when it is no longer needed for these purposes. We may retain a protected digest of a previously verified phone number for up to 12 months after account erasure to prevent duplicate registrations from claiming the same benefits. Managed encrypted backups have a 30-day retention period.

## International transfers

AetherHome LLC is based in the United States. Our service providers may process data in the United States or other countries outside your own. Where the law requires safeguards for a transfer, we use a recognized mechanism such as applicable standard contractual clauses. Contact us for information about the safeguards for your data.

## Cookies

ServPP uses only an essential session cookie to keep your platform session secure and signed in. We use no advertising or analytics trackers. Google sign-in and Paddle checkout are subject to those providers’ own privacy practices.

<h2 id="ai-chat">Ask S++ chat assistant</h2>

The "Ask S++" chat on this website answers questions from the published site and book. It is separate from the platform and SDK.

- **What the chat logs.** For each question we store the time, the question text (up to 500 characters, with e-mail addresses, card-like numbers and long key-like strings masked before it is written), a hash of your IP address, which answer path was used (local model, Claude, refused or busy), the pages cited, the cost of any Claude call and the response time. The IP hash is salted with a random value that changes every day and is not kept, so hashes from different days cannot be linked. We do not ask for or store your name or e-mail address. Please do not type personal or confidential data into the chat.
- **How long.** Logs are kept for 7 days and then deleted automatically. They are stored in daily files, so the oldest entries can stay up to one extra day. Daily question counters used for rate limits hold only hashed identifiers and are reset every day.
- **Where the question goes.** Questions are first answered by a language model that runs on our own servers. If that model cannot answer well, the question, with the relevant public site and book excerpts, may be sent to Anthropic's API so that Claude can answer. Under Anthropic's commercial terms, Anthropic does not train its models on data sent through its API. Anthropic processes API data under its own terms and privacy policy. We send a question to Anthropic only after the bot check below has passed.
- **Bot check and cookies.** To keep automated traffic out, the chat uses Cloudflare Turnstile. When you ask a question, your browser loads Cloudflare's script, and Cloudflare receives the technical information it needs to run the check, including your IP address, under [Cloudflare's privacy policy](https://www.cloudflare.com/privacypolicy/). The chat sets no cookies of its own; it keeps a random session identifier in your browser's session storage until you close the tab. Turnstile may set or read its own cookies or browser storage. If the check does not complete, the chat still answers from the local model but never uses Claude and applies a lower daily question limit.
- **Contact.** To ask about or request deletion of chat data, write to [privacy@servpp.com](mailto:privacy@servpp.com). Because the log holds only a salted hash, we can usually find an entry only if you tell us the approximate time and the exact question.

## Your rights

Depending on where you live, you may have the right to access, correct or delete your data, request a portable copy, restrict or object to processing, or withdraw consent. To make a request, email [privacy@servpp.top](mailto:privacy@servpp.top). We may verify your identity before acting on your request. You can also complain to your local data protection authority.
