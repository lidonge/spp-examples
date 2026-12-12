import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.BusinessChecks;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;

public final class SppRunner {
    private static final ObjectMapper MAPPER = new ObjectMapper();
    private static final String DOMAIN = "insurance";
    private final LocalGeneratedServiceRuntime runtime;

    private SppRunner() {
        var datasource = new DriverManagerJdbcDataSource("org.h2.Driver",
                "jdbc:h2:mem:claimpilot;DB_CLOSE_DELAY=-1", null, null);
        runtime = LocalGeneratedServiceRuntime.jsonSnapshots(datasource, MAPPER, ignored -> null);
        GeneratedApplicationDeployment.install(runtime, "sppApp");
    }

    private ObjectNode execute(String scenario, String serial, ObjectNode request) throws Exception {
        request.putObject("AppHeader").put("globalSerialNumber", serial);
        Class<?> type = Class.forName("demo.claimpilot.insurance.model."
                + Character.toUpperCase(scenario.charAt(0)) + scenario.substring(1) + "Request");
        Object dto = MAPPER.treeToValue(request, type);
        runtime.executeGeneratedService(DOMAIN + "." + scenario, dto);
        ObjectNode response = MAPPER.valueToTree(dto);
        var check = BusinessChecks.scenarioResult();
        if (check != null && !check.passed()) {
            response.put("runtimeError", check.code());
        }
        return response;
    }

    private ObjectNode runClaim(String serial, ObjectNode request) throws Exception {
        boolean attemptSettlement = request.remove("attemptSettlement").asBoolean();
        boolean repeat = request.remove("repeat").asBoolean();
        JsonNode replay = request.remove("staleReplay");
        boolean staleReplay = replay != null && replay.asBoolean();
        var journal = runtime.getQuantumJournalStore();
        var funds = request.putObject("claimFunds").put("accountId", serial);
        long limit = request.required("claimCase").required("limitMinor").longValue();
        journal.seedCurrentValue("$state", "ClaimFunds.available", serial, BigDecimal.valueOf(limit));
        journal.seedCurrentValue("$state", "ClaimFunds.reserved", serial, BigDecimal.ZERO);
        journal.seedCurrentValue("$state", "ClaimFunds.paid", serial, BigDecimal.ZERO);
        ObjectNode initial = execute("runClaim", serial + "-triage", request);
        ObjectNode claim = (ObjectNode) initial.required("claimCase");
        String initialStatus = claim.required("status").asText();
        ObjectNode result = MAPPER.createObjectNode();
        result.put("preSettlementStatus", initialStatus);
        if (initial.has("runtimeError")) {
            result.set("runtimeError", initial.get("runtimeError"));
        }
        if (attemptSettlement && claim.required("outcome").asText().equals("ACCEPTED")) {
            ObjectNode settle = MAPPER.createObjectNode();
            settle.set("claimFunds", funds);
            settle.set("claimCase", claim);
            ObjectNode stale = settle.deepCopy();
            ObjectNode settled = execute("settleClaim", serial + "-settle", settle);
            claim = (ObjectNode) settled.required("claimCase");
            if (settled.has("runtimeError")) {
                result.set("runtimeError", settled.get("runtimeError"));
            }
            if (staleReplay) {
                ObjectNode rejected = execute("settleClaim", serial + "-stale", stale);
                result.set("staleError", rejected.get("runtimeError"));
            }
            if (repeat) {
                settle.set("claimCase", claim);
                ObjectNode repeated = execute("settleClaim", serial + "-repeat", settle);
                claim = (ObjectNode) repeated.required("claimCase");
                if (repeated.has("runtimeError")) {
                    result.set("runtimeError", repeated.get("runtimeError"));
                }
            }
        }
        for (String field : new String[]{"outcome", "status", "reserveMinor", "approvedMinor",
                "straightThrough", "investigate", "reasons"}) {
            result.set(field, claim.required(field));
        }
        ObjectNode balances = result.putObject("balances");
        for (String field : new String[]{"available", "reserved", "paid"}) {
            balances.put(field, journal.findCurrentValue("ClaimFunds." + field, serial).orElseThrow().longValueExact());
        }
        return result;
    }

    public static void main(String[] args) throws Exception {
        var runner = new SppRunner();
        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            int index = 0;
            for (String line; (line = input.readLine()) != null; index++) {
                ObjectNode request = (ObjectNode) MAPPER.readTree(line);
                String serial = "case-" + index;
                JsonNode result = switch (args[0]) {
                    case "rating" -> runner.execute("runRating", serial, request);
                    case "endorsement" -> runner.execute("runEndorsement", serial, request);
                    case "claim" -> runner.runClaim(serial, request);
                    default -> throw new IllegalArgumentException(args[0]);
                };
                System.out.println("@RESULT " + MAPPER.writeValueAsString(result));
            }
        }
    }
}
