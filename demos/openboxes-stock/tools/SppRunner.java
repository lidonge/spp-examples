import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.BusinessChecks;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import com.servpp.service.transaction.JdbcQuantumJournalStore;
import com.servpp.service.transaction.DeclaredTransactionContext;
import com.servpp.service.transaction.TransactionMode;
import demo.openboxes.inventory.model.Stock;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

/** Drive generated scenarios and observe the settled stock positions in H2. */
public final class SppRunner {
    private static final String STOCK = "Stock.units";
    private final ObjectMapper mapper = new ObjectMapper().registerModule(new JavaTimeModule());
    private final LocalGeneratedServiceRuntime runtime;

    private SppRunner() {
        var dataSource = new DriverManagerJdbcDataSource(
                "org.h2.Driver", "jdbc:h2:mem:openboxes;DB_CLOSE_DELAY=-1", null, null);
        runtime = LocalGeneratedServiceRuntime.jsonSnapshots(dataSource, mapper, ignored -> null);
        GeneratedApplicationDeployment.install(runtime, "openboxesApplication");
    }

    public static void main(String[] args) throws Exception {
        SppRunner runner = new SppRunner();
        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            int index = 0;
            for (String line; (line = input.readLine()) != null; index++) {
                JsonNode spec = runner.mapper.readTree(line);
                ObjectNode request = runner.mapper.createObjectNode();
                request.putObject("AppHeader").put("globalSerialNumber", "case-" + index);
                ObjectNode result = spec.required("unit").asText().equals("availability")
                        ? runner.read(spec, request) : runner.post(spec, request, index);
                System.out.println("@RESULT " + runner.mapper.writeValueAsString(result));
            }
        }
    }

    private ObjectNode execute(String scenario, ObjectNode request) throws Exception {
        String typeName = Character.toUpperCase(scenario.charAt(0)) + scenario.substring(1);
        Class<?> type = Class.forName("demo.openboxes.inventory.model." + typeName + "Request");
        Object dto = mapper.treeToValue(request, type);
        runtime.executeGeneratedService("inventory." + scenario, dto);
        return mapper.valueToTree(dto);
    }

    private ObjectNode post(JsonNode input, ObjectNode request, int index) throws Exception {
        String unit = input.required("unit").asText();
        String scenario = switch (unit) {
            case "posting" -> input.required("operation").asText().equals("receipt") ? "postReceipt" : "postIssue";
            case "transfer" -> "transferStock";
            case "adjustment" -> "adjustStock";
            default -> throw new IllegalArgumentException(unit);
        };
        long primary = input.required("primary").longValue();
        long other = input.required("other").longValue();
        String primaryKey = "case/" + index + "/primary/lot";
        String otherKey = input.path("samePosition").asBoolean() ? primaryKey : "case/" + index + "/other/lot";
        var repository = runtime.getRepository();
        DeclaredTransactionContext.execute(TransactionMode.LOCAL, () -> repository.executeInTransaction(() -> {
            repository.insert("Stock", primaryKey, new Stock().positionCode(primaryKey));
            if (!primaryKey.equals(otherKey)) {
                repository.insert("Stock", otherKey, new Stock().positionCode(otherKey));
            }
        }));
        var journal = runtime.getQuantumJournalStore();
        journal.seedCurrentValue("$state", STOCK, primaryKey, BigDecimal.valueOf(primary));
        if (!primaryKey.equals(otherKey)) {
            journal.seedCurrentValue("$state", STOCK, otherKey, BigDecimal.valueOf(other));
        }
        boolean primaryIsSource = scenario.equals("postIssue")
                || (scenario.equals("transferStock") && input.required("transferOut").asBoolean());
        request.putObject("source").put("positionCode", primaryIsSource ? primaryKey : otherKey);
        request.putObject("destination").put("positionCode", primaryIsSource ? otherKey : primaryKey);

        ObjectNode movement = request.putObject("stockMove");
        movement.put("requestedUnits", input.required("amount").longValue());
        movement.put("currentUnits", input.path("reportedPrimary").asLong(primary));
        for (String field : List.of("hasInventory", "depot", "otherHasInventory", "samePosition", "duplicateTime")) {
            movement.set(field, input.required(field));
        }
        execute(scenario, request);
        long primaryAfter = readStock(journal, primaryKey);
        long otherAfter = readStock(journal, otherKey);
        var outcome = BusinessChecks.scenarioResult();
        ObjectNode result = mapper.createObjectNode()
                .put("accepted", outcome == null || outcome.passed())
                .put("primary", primaryAfter).put("other", otherAfter)
                .put("primaryDelta", primaryAfter - primary).put("otherDelta", otherAfter - other);
        if (input.has("assertCode")) {
            String actual = outcome == null ? "" : outcome.code();
            if (!input.required("assertCode").asText().equals(actual)) {
                throw new AssertionError("Unexpected rejection " + actual + " for " + input);
            }
        }
        return result;
    }

    private static long readStock(JdbcQuantumJournalStore journal, String key) {
        return journal.findCurrentValue(STOCK, key).orElseThrow().longValueExact();
    }

    private ObjectNode read(JsonNode input, ObjectNode request) throws Exception {
        ObjectNode facts = request.putObject("av");
        for (String field : List.of("product", "slots", "picks", "asOf", "policy")) {
            facts.set(field, input.required(field));
        }
        // OpenBoxes orders its transaction log by effective time then creation time.
        // The fixtures assign a common chronological key to the entries of each transaction.
        List<JsonNode> rows = new ArrayList<>();
        input.required("rows").forEach(rows::add);
        rows.sort(Comparator.comparingInt(row -> row.required("transactionNumber").intValue()));
        Collections.reverse(rows);
        ArrayNode entries = facts.putArray("entries");
        rows.forEach(entries::add);

        JsonNode actual = execute("showAvailability", request).required("av");
        ObjectNode result = mapper.createObjectNode();
        ArrayNode slots = result.putArray("slots");
        for (JsonNode slot : actual.required("slots")) {
            if (slot.required("present").asBoolean()) {
                ObjectNode row = slots.addObject();
                for (String key : List.of("lot", "bin", "onHand", "allocated", "held", "available")) {
                    row.set(key, slot.required(key));
                }
            }
        }
        for (String key : List.of("onHand", "available", "afterExpiry", "expired")) {
            result.set(key, actual.required(key));
        }
        return result;
    }
}
