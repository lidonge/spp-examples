# Chapter 27 — Observability, Resource Protection and Safe Technical Change

> © 2026 S++ project contributors. All rights reserved. [Book copyright](https://github.com/lidonge/spp-examples/blob/main/book/COPYRIGHT.md).

A running system must show where it is slow or failing, protect its resources when a dependency misbehaves, and accept technical changes without changing business meaning. This chapter covers all three: traces and a custom observer, throttling and degradation, and how to verify a technical change.

## Traces and Metrics Locate Problems

Slow ordering may reflect product queries, stock settlement waiting or ordinary-save conflicts. “Order failed” alone identifies none.

So trace scenarios, calls between domains, transaction phases and recovery. Measure duration, errors, cache hits, version conflicts and pending requests. Keep apart the states that matter after a failure: quantum work that settled, ordinary work that failed, and inverse transactions that are not yet confirmed (Chapter 21).

Contracts and traces answer different questions. Contracts say what was bought, paid and processed. Traces say which path a request took, where it failed and how far recovery has come. A correlation identity links the two, so technical details such as connections or threads never have to appear as business state on a page.

## Add a Slow-Call Observer in Java

Suppose calls over 200 ms need a separate record. Implement `TechnicalService` and read each `TechnicalInvocation` to record the service name, phase and elapsed time. The SDK sample uses the same interfaces in [CallCounter](https://servpp.com/tutorial/files/sdk-tools/samples/custom-services/src/main/java/example/technical/CallCounter.java/).

```java
package example.technical;

import java.util.Map;
import java.util.logging.Logger;
import com.servpp.service.technical.TechnicalInvocation;
import com.servpp.service.technical.TechnicalService;

public final class SlowCallObserver implements TechnicalService {
    private long thresholdNanos;
    private Logger logger;

    public SlowCallObserver() {}

    @Override
    public void configure(Map<String, String> config) {
        long millis = Long.parseLong(config.getOrDefault("thresholdMillis", "200"));
        if (millis < 0) throw new IllegalArgumentException("Negative threshold");
        thresholdNanos = Math.multiplyExact(millis, 1_000_000L);
        logger = Logger.getLogger(config.getOrDefault("logger", "spp.slow"));
    }

    @Override
    public void handle(TechnicalInvocation event) {
        if (event.elapsedNanos() > thresholdNanos) {
            logger.warning("service=" + event.serviceName()
                + " phase=" + event.phase()
                + " elapsedMicros=" + event.elapsedNanos() / 1_000);
        }
    }
}
```

A public no-argument constructor is required. Registration calls configure; execution calls handle. Instances can receive concurrent calls, so do not store a request's start time or identity in shared fields. This example initializes threshold and logger once, and uses each event's data.

Put the class on the runtime classpath, then observe scenarios in APP:

```app
technical services { slowCall; }
intercept scenarios {
    after: slowCall;
    failure: slowCall;
}
```

Bind implementation and parameters in PHY:

```phy
phy {
    technical service slowCall {
        implementation: "example.technical.SlowCallObserver";
        config thresholdMillis = "200";
        config logger = "spp.slow";
    }
}
```

The same structure integrates metrics, traces and alerts; identity-based controls or throttling can choose before. Thread-pool isolation, cancellation and message transformation still need runtime or communication adapters, not observation alone.

## Interception Scope and Failure Meaning

**Scope.** `intercept services` matches only the services of the domain that declares it. When the shop calls the product domain, the shop's proxy call and the product provider's own service are two separate calls; to observe the provider's internals, configure interception in the product domain. Observers run in the order of the declarations and of the stage lists. The same service, stage and technical service matched twice is a compile error.

![Figure 27.1 — Interception is per domain: a cross-domain call is two calls](../figures/part-05-business-and-technology/27-interception-scope.svg)

*Figure 27.1 — Interception is per domain: a cross-domain call is two calls.*

**What a fault in an observer means.**

|Stage|If the technical service fails|
|---|---|
|`before`|The call does not run; this is the one stage that can block|
|`after`|The fault is recorded as a diagnostic; later observers still run; the business result stands|
|`failure`|The fault is attached to the original error without replacing it; later observers still run|

So a broken logger can never change a business result that already returned normally.

**Return is not commit.** `after` fires when a method returns. A quantum update can return before the outer transaction settles, and a scenario with several sequential transactions returns once, after all of them. There is no separate commit callback today. Whether something settled, and what recovery did, is read from the execution records.

Technical services are not registered as SPP atomics, avoiding recursion under all-service matching. Business completes activities; technical services surround calls with facilities.

## Throttling and Isolation Protect Resources

A slow external catalog can occupy connections and threads until other business suffers. Limits, deadlines and isolated pools reduce propagation.

Throttling limits admission rate, isolation separates resources, and circuit breaking pauses access to persistently failing dependencies. These improve handling but cannot interpret unavailable dependencies as missing goods or guarantee whole-business success.

Timeout ending page waiting does not stop background updates. Confirmation and execution status must cooperate with response-time policy.

## Degradation Must Preserve Meaning

Unavailable recommendations can be omitted and failed images replaced. Display adaptation can handle these.

Unavailable price sources cannot silently cause old-price settlement, nor payment faults mark orders paid. Agreements define optional output, acceptable cached facts and mandatory suspension. Technical methods honor business-approved outcomes.

Async notification is similar. Queues may carry notices, but an order-success promise cannot silently precede confirmed stock and funds. If business accepts now and processes later, SPP explicitly defines phases and contract states.

## Operating QService (S++ Enterprise)

A QService space coordinator offers a small operations surface next to its business endpoint:

|Path|Use|
|---|---|
|`GET /health/live`|The process is up|
|`GET /health/ready`|Enough spaces are serving to reach a decision; answers 503 otherwise, with the reason|
|`GET /metrics`|Prometheus metrics: space states, requests in flight, votes, log progress|
|`GET /admin/status`|The state of each space (normal, adjusting, dead) and of the space coordinator|
|`POST /admin/drain`|Stop taking new requests and wait for those in flight to finish|
|`POST /admin/resume`|Take requests again|

On a dedicated space coordinator, the metrics and admin paths need the same client authentication as business calls (mutual TLS and a bearer token). The `qsvc-admin` command calls them. A shared gateway, which serves several applications with their own tokens, is different: it registers only the health and readiness checks. Metrics and admin paths are not available to applications, and an application credential does not open `/admin/drain`. To restart a shared gateway, stop routing requests to it upstream, wait for the requests in flight to finish, then restart it. The generated Spring client cannot use a bearer-protected shared gateway; a Spring application uses a dedicated space coordinator. A planned restart of one dedicated space coordinator process looks like this:

```text
qsvc-admin --url https://qsvc-1:8443 <tls and token options> drain --timeout 60
# restart or upgrade the process
qsvc-admin --url https://qsvc-1:8443 <tls and token options> health
qsvc-admin --url https://qsvc-1:8443 <tls and token options> resume
```

`drain` returns once nothing is in flight; if the timeout passes first, it reports how many requests remain and the command exits with status 1. `health` exits with 0 only when the space coordinator is ready.

### Before restarting an embedded Ledger

In Spring QService, check the account database and the Ledger image together. An account row keeps the number of its position in the space. Empty spaces start numbering again at zero. An old account could then point to a new account's balance.

If the database already holds these numbers, the application refuses to start in either of the following cases.

- `QSERVICE_VOLATILE_ORDINALS` means the spaces would start empty. This happens with `memory` or with `ledger` and no `spp.qservice.file`.
- `QSERVICE_IMAGE_MISSING` means the configured image is missing or empty. Check the file setting or restore the matching image from backup.

In both cases, open intents or saved book members from the previous run can also block startup. Draining requests does not restore the image.

Use the group management endpoint on the separate admin port (`qservice.admin.port`) for space membership. It binds to the local address by default. The administrator signs membership changes locally. The space coordinator relays them.

To scale up a managed space group, start the replacement space on the larger machine. Use `qsvc-admin group op --key <admin-key> add-space <new-space-spec>`, with the group admin URL and token file. Use `qsvc-admin group status` to wait until the new space has finished joining and is serving. Then use `qsvc-admin group op --key <admin-key> remove-space <old-space-id>`. The space coordinator that relays the operation waits for its in-flight commands when switching to the new membership. Other space coordinators refresh their membership when they encounter the new epoch. The deployment configures the space group. The application PHY specifies how to reach QService.

## Conversion and Environment Adaptation

External systems name and format things their own way. Adapters translate their field names, date formats and number representations into the agreed facts. Example: a supplier's catalogue switches from XML with `prodNm` to JSON with `product_name`. Only the adapter changes; the Goods role still receives `name`. Date handling, serialization and compression can be shared by many adapters. Localized text comes from resources (next section).

Be careful with money. Currency conversion and rounding change business amounts; they are business rules in SPP, not formatting in an adapter.

PHY supplies each environment's endpoints, storage, caches and keys. Operators configure capabilities that exist; writing the name of an unimplemented option in PHY does not make it work.

## Localized Text: Identifiers in SPP, Words in Resources

Text shown to people is a technical concern. SPP produces facts and names; APP turns them into words in the reader's language after the scenario completes. A message is declared once with a name and placeholders, and the name is all the code refers to:

```app
i18n {
    defaultLocale "en-US";
    supportedLocales "en-US", "zh-CN";
    presentation "zh-CN" { number: "0.00"; date: "yyyyMMdd"; }
}

template LOAN_ISSUED = "Loan {account} disbursed: {amount}";

@parameter(path="loans", method="POST")
@payload(response="text=receipt.text")
{
    issueLoan;
    format receipt.text = LOAN_ISSUED(account: receipt.accountNumber, amount: receipt.amount);
}
```

PHY names the directory of resource files, `i18n { resources: "i18n"; }`, and each non-default language has one file there. `zh-CN.properties` holds:

```text
LOAN_ISSUED=贷款 {account} 已发放 {amount} 元
```

A request with `Accept-Language: zh-CN` for account A-42 and 1250.00 gets "贷款 A-42 已发放 1250.00 元"; any other request gets "Loan A-42 disbursed: 1250.00". The text in the declaration is the default. Enum labels are localized the same way, keyed by the enum and value name, and a `String` constant can serve as a message without placeholders: `format receipt.text = FORM_TITLE();`.

Every supported language must have every key with the same placeholders, or the build fails (`APP_I18N_MISSING_KEY` names the missing one). `spp-basic i18n extract --locale zh-CN --source src/main/spp` appends the missing keys, with the default text as a comment, and keeps existing translations. A test fixes the language with `locale "zh-CN";` before the request.

Text built by concatenating strings in a calculation cannot be translated, and the lint rule `SPP_DISPLAY_CONCAT` reports it. Join words in a template, not in business code.

## Verify Evolution

Every technical change needs a stated goal and tests that cover what it could break:

|Change|What its tests must cover|
|---|---|
|A new cache|Freshness and invalidation: does a changed price reach settlement?|
|A durable duplicate guard|Concurrent requests and a restart in the middle|
|A new transaction deployment|Commits, inverse transactions and unknown outcomes|
|A security change|Trusted identity and protection of every output, including logs|

Technical tests check the capability's own contract. The unchanged business tests check that calculations, qualifications and agreements still hold (Chapter 23). When both pass, the technical and the business reviews meet at the same requirements. Part VI now connects roles, services, scenarios and integration in the complete Petstore practice.

---

[Part Contents](README.md) · [Full Book Contents](../README.md) · [Previous Chapter](26-reliability-services.md) · [Next Chapter](../part-06-petstore/28-petstore-modeling.md)
