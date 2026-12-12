import com.claimpilot.claim.application.ClaimRepository;
import com.claimpilot.claim.application.ClaimService;
import com.claimpilot.claim.domain.Claim;
import com.claimpilot.claim.domain.ClaimStatus;
import com.claimpilot.claim.domain.Settlement;
import com.claimpilot.claim.domain.Triage;
import com.claimpilot.fraud.domain.FraudScore;
import com.claimpilot.payment.application.PaymentGateway;
import com.claimpilot.payment.application.PaymentService;
import com.claimpilot.policy.domain.CoverageSnapshot;
import com.claimpilot.policy.domain.EndorsementChange;
import com.claimpilot.policy.domain.EndorsementPlan;
import com.claimpilot.policy.domain.PolicyRuleException;
import com.claimpilot.policy.domain.PolicyVersion;
import com.claimpilot.policy.domain.Reprice;
import com.claimpilot.product.domain.ClaimRules;
import com.claimpilot.product.domain.Coverage;
import com.claimpilot.product.domain.ProductVersion;
import com.claimpilot.product.domain.RatingException;
import com.claimpilot.product.domain.rating.RatingEngine;
import com.claimpilot.product.domain.rating.RatingInput;
import com.claimpilot.shared.domain.DomainRuleException;
import com.claimpilot.shared.error.ApiException;
import com.claimpilot.shared.security.Caller;
import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;
import org.springframework.transaction.support.SimpleTransactionStatus;
import org.springframework.transaction.support.TransactionCallback;
import org.springframework.transaction.support.TransactionTemplate;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.lang.reflect.Proxy;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

public final class Original {
    private static final ObjectMapper JSON = new ObjectMapper().findAndRegisterModules()
            .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);
    private static final RatingEngine ENGINE = RatingEngine.standard();
    private static final Instant EPOCH = Instant.parse("2026-01-01T00:00:00Z");
    private static final UUID CLAIM_ID = new UUID(0, 1);
    private static final UUID POLICY_ID = new UUID(0, 2);

    private final Map<String, ProductVersion> catalog = new HashMap<>();

    private Original() throws Exception {
        try (var input = Original.class.getResourceAsStream("/seed/products.json")) {
            List<ProductVersion> products = JSON.readValue(input, new TypeReference<>() {});
            for (var product : products) {
                catalog.put(product.productId(), product);
            }
        }
    }

    private Object rate(JsonNode in) {
        try {
            var facts = new RatingInput(number(in, "sumInsuredMinor"),
                    JSON.convertValue(in.required("numeric"), new TypeReference<>() {}),
                    JSON.convertValue(in.required("categorical"), new TypeReference<>() {}),
                    JSON.convertValue(in.required("riders"), new TypeReference<>() {}));
            var result = ENGINE.price(catalog.get(text(in, "productId")), facts);
            return Map.of("outcome", "PRICED", "netMinor", result.netMinor(), "taxMinor", result.taxMinor(),
                    "totalMinor", result.totalMinor(), "breakdown", result.breakdown().stream()
                            .map(line -> Map.of("step", line.step(), "runningMinor", line.runningMinor())).toList());
        } catch (RatingException error) {
            String message = error.getMessage();
            String outcome;
            if (message.startsWith("sum insured")) outcome = "INVALID_SUM";
            else if (message.startsWith("health cover needs")) outcome = "INVALID_AGE";
            else if (message.startsWith("missing numeric")) outcome = "MISSING_NUMERIC";
            else if (message.contains("is above the highest band")) outcome = "BAND_NOT_FOUND";
            else if (message.startsWith("missing input")) outcome = "MISSING_CATEGORY";
            else if (message.contains("is not a known")) outcome = "UNKNOWN_CATEGORY";
            else if (message.startsWith("motor cover needs")) outcome = "INVALID_YEARS";
            else if (message.startsWith("rider ")) outcome = "UNKNOWN_RIDER";
            else throw error;
            return Map.of("outcome", outcome);
        }
    }

    private Object endorse(JsonNode in) {
        try {
            long insured = number(in, "newSumInsuredMinor");
            boolean cancel = in.required("cancel").booleanValue();
            var change = new EndorsementChange(in.required("insuredChange").booleanValue() ? insured : null,
                    null, null, null, null, cancel);
            var rows = new ArrayList<PolicyVersion>();
            var reprices = new HashMap<Integer, Long>();
            ProductVersion product = catalog.get("motor-secure");
            for (JsonNode row : in.required("rows")) {
                int version = row.required("productVersion").intValue();
                var snapshot = CoverageSnapshot.of(product.withVersion(version, EPOCH),
                        inputs(number(row, "sumInsuredMinor")));
                Instant recorded = atMicros(number(row, "recordedFrom"));
                String ref = text(row, "endorsementRef");
                rows.add(new PolicyVersion(number(row, "rowId"), atMicros(number(row, "validFrom")),
                        atMicros(number(row, "validTo")), recorded,
                        row.required("current").booleanValue() ? null : recorded.plusSeconds(1), snapshot,
                        number(row, "annualPremiumMinor"), text(row, "reason"), uuidOrNull(ref)));
                reprices.put(version, number(row, "repricedMinor"));
            }
            Reprice reprice = (version, facts) -> new Reprice.Priced(
                    CoverageSnapshot.of(product.withVersion(version, EPOCH), facts), reprices.get(version));
            var plan = EndorsementPlan.plan(rows, atMicros(number(in, "effective")), atMicros(number(in, "now")),
                    change, reprice, UUID.fromString(text(in, "endorsementRef")));
            return Map.of("outcome", "PLANNED", "recordedAt", micros(plan.recordedAt()), "closeIds", plan.close(),
                    "premiumDeltaMinor", plan.premiumDeltaMinor(), "segments", plan.insert().stream().map(row ->
                            Map.of("validFrom", micros(row.validFrom()), "validTo", micros(row.validTo()),
                                    "recordedFrom", micros(row.recordedFrom()), "productVersion", row.coverage().productVersion(),
                                    "sumInsuredMinor", row.coverage().inputs().sumInsuredMinor(), "reason", row.reason(),
                                    "annualPremiumMinor", row.annualPremiumMinor(), "endorsementRef",
                                    row.endorsementId() == null ? "" : row.endorsementId().toString())).toList());
        } catch (PolicyRuleException error) {
            return Map.of("outcome", semantic(error.code()));
        }
    }

    private static RatingInput inputs(long insured) {
        return new RatingInput(insured, Map.of(), Map.of(), Set.of());
    }

    private static Object claim(JsonNode request) {
        JsonNode in = request.required("claimCase");
        long claimed = number(in, "claimedMinor");
        long limit = number(in, "limitMinor");
        Instant loss = EPOCH.plus(number(in, "ageDays"), ChronoUnit.DAYS);
        Instant report = loss.plus(number(in, "delayDays"), ChronoUnit.DAYS);
        var coverage = new Coverage("FIXTURE", "Fixture", limit, number(in, "deductibleMinor"));
        var fraud = new FraudScore(in.required("fraudScore").doubleValue(), List.of());
        var rules = new ClaimRules(number(in, "stpLimitMinor"), in.required("minPolicyAgeDays").intValue(),
                in.required("maxReportDelayDays").intValue(), 90, in.required("documentsRequired").intValue(),
                in.required("stpMaxFraudScore").doubleValue(), in.required("investigateFraudScore").doubleValue());
        var result = Triage.decide(new Triage.Facts(claimed, coverage, loss, report, EPOCH,
                number(in, "priorClaimsInWindow"), number(in, "documentsUploaded"), fraud), rules);
        var claim = new Claim(CLAIM_ID, "FIXTURE", POLICY_ID, coverage.code(), 1L, loss, report, claimed, 0,
                null, null, ClaimStatus.FNOL, null, List.of(), null, List.of(), null, "fixture-token",
                "Fixture", rules.documentsRequired(), "fixture", null, null, 0)
                .startTriage().triaged(result, fraud, report);
        if (result.investigate()) {
            claim = claim.investigate();
        }
        String outcome = "ACCEPTED";
        try {
            if (!result.stp() && in.required("assess").booleanValue()) {
                claim = claim.assessed(number(in, "assessmentMinor"), "fixture").approved(report);
            }
        } catch (DomainRuleException error) {
            outcome = semantic(error.code());
        }
        String preSettlementStatus = claim.status().name();
        var settlement = new SettlementFixture(claim);
        if (outcome.equals("ACCEPTED") && request.required("attemptSettlement").booleanValue()) {
            boolean approved = in.required("gatewayApproved").booleanValue();
            var meters = new SimpleMeterRegistry();
            try {
                var service = settlement.service(approved, report, meters);
                outcome = settle(service);
                if (request.required("repeat").booleanValue()) {
                    int calls = settlement.gatewayCalls;
                    outcome = settle(service);
                    if (settlement.claim.status() == ClaimStatus.SETTLED && settlement.gatewayCalls != calls) {
                        throw new AssertionError("duplicate payout gateway call for already settled claim");
                    }
                }
            } finally {
                meters.close();
            }
        }
        long paid = settlement.payment == null ? 0 : settlement.payment.amountMinor();
        Map<String, Object> reply = new LinkedHashMap<>();
        reply.put("outcome", outcome);
        reply.put("preSettlementStatus", preSettlementStatus);
        reply.put("status", settlement.claim.status().name());
        reply.put("reserveMinor", result.reserveMinor());
        reply.put("approvedMinor", settlement.claim.approvedMinor());
        reply.put("straightThrough", result.stp());
        reply.put("investigate", result.investigate());
        reply.put("reasons", result.reasons().stream().map(Original::reason).toList());
        reply.put("balances", Map.of("available", limit - result.reserveMinor(), "reserved", result.reserveMinor() - paid,
                "paid", paid));
        return reply;
    }

    private static String settle(ClaimService service) {
        try {
            service.settle(Caller.system("fixture"), CLAIM_ID, null);
            return "ACCEPTED";
        } catch (ApiException error) {
            if (!Set.of("not-payable", "payout-declined").contains(error.code())) throw error;
            return semantic(error.code());
        }
    }

    private static String reason(String description) {
        if (description.startsWith("nothing payable")) return "DEDUCTIBLE";
        if (description.startsWith("claimed amount")) return "COVERAGE_LIMIT";
        if (description.startsWith("claimed ")) return "STP_LIMIT";
        if (description.startsWith("loss ")) return "WAITING_PERIOD";
        if (description.startsWith("reported ")) return "REPORT_DELAY";
        if (description.contains(" other claim(s) ")) return "PRIOR_CLAIMS";
        if (description.endsWith(" required documents uploaded")) return "DOCUMENTS";
        if (description.startsWith("fraud score ")) return "FRAUD";
        if (description.equals("all straight-through rules passed")) return "ALL_PASSED";
        throw new IllegalArgumentException("unknown triage reason " + description);
    }

    private static final class SettlementFixture {
        private Claim claim;
        private Settlement payment;
        private int gatewayCalls;
        private Long gatewayAmount;

        private SettlementFixture(Claim claim) {
            this.claim = claim;
        }

        private ClaimService service(boolean approved, Instant at, SimpleMeterRegistry meters) {
            var repo = (ClaimRepository) Proxy.newProxyInstance(ClaimRepository.class.getClassLoader(),
                    new Class<?>[]{ClaimRepository.class}, (proxy, method, args) -> switch (method.getName()) {
                        case "find", "lock" -> Optional.of(claim);
                        case "save" -> claim = (Claim) args[0];
                        case "documents", "transitions", "approvals" -> List.of();
                        case "transition" -> null;
                        case "settlement" -> Optional.ofNullable(payment);
                        case "insertSettlement" -> {
                            if (payment != null) yield false;
                            payment = (Settlement) args[0];
                            if (!Long.valueOf(payment.amountMinor()).equals(gatewayAmount)) {
                                throw new AssertionError("recorded payout differs from gateway request");
                            }
                            yield true;
                        }
                        default -> throw new UnsupportedOperationException(method.getName());
                    });
            PaymentGateway gateway = new PaymentGateway() {
                @Override
                public Result charge(String key, String token, long amount) {
                    throw new UnsupportedOperationException("charge");
                }

                @Override
                public Result payout(String key, String token, long amount) {
                    if (!key.equals("settle:" + CLAIM_ID)) throw new AssertionError("payout key: " + key);
                    gatewayCalls++;
                    gatewayAmount = amount;
                    return new Result(approved, "fixture-reference", approved ? null : "fixture decline");
                }
            };
            var transactions = new TransactionTemplate() {
                @Override
                public <T> T execute(TransactionCallback<T> action) {
                    return action.doInTransaction(new SimpleTransactionStatus());
                }
            };
            Clock clock = Clock.fixed(at, ZoneOffset.UTC);
            return new ClaimService(repo, null, null, null, null, null, null, null,
                    new PaymentService(gateway, null, clock), null, (topic, key, name, payload) -> {}, transactions,
                    clock, null, meters);
        }
    }

    private static Instant atMicros(long value) { return EPOCH.plus(value, ChronoUnit.MICROS); }
    private static long micros(Instant time) { return ChronoUnit.MICROS.between(EPOCH, time); }
    private static UUID uuidOrNull(String value) { return value.isEmpty() ? null : UUID.fromString(value); }
    private static long number(JsonNode value, String key) { return value.required(key).longValue(); }
    private static String text(JsonNode value, String key) { return value.required(key).textValue(); }
    private static String semantic(String code) { return code.replace('-', '_').toUpperCase(java.util.Locale.ROOT); }

    public static void main(String[] args) throws Exception {
        var oracle = new Original();
        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = input.readLine()) != null;) {
                JsonNode facts = JSON.readTree(line);
                Object result = switch (args[0]) {
                    case "rating" -> oracle.rate(facts);
                    case "endorsement" -> oracle.endorse(facts);
                    case "claim" -> claim(facts);
                    default -> throw new IllegalArgumentException(args[0]);
                };
                System.out.println("@RESULT " + JSON.writeValueAsString(result));
            }
        }
    }
}
