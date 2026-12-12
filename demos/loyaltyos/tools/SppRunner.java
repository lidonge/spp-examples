import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.repository.CompositeObjectId;
import com.servpp.service.runtime.BusinessChecks;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import com.servpp.service.transaction.JdbcQuantumJournalStore;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

public final class SppRunner {
    private static final int BANK = 0, DEBT = 1, PENDING = 2, NEW_LOT = 3;
    private static final long BANK_OPEN = 1_000_000_000, POSITION_LIMIT = 2_000_000_000;
    private static final String ATTRIBUTE = "PointPosition.points";
    private static final List<String> RECEIPT_FIELDS = List.of(
        "status", "amount", "multiplier", "reportedBalance", "earned", "redeemed", "audit");
    private static final List<String> ENTRY_FIELDS = List.of(
        "bucketCode", "kind", "amount", "balanceAfter", "settled", "availableOn");
    private final ObjectMapper mapper = new ObjectMapper().registerModule(new JavaTimeModule())
        .disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS);
    private final LocalGeneratedServiceRuntime runtime;
    private final JdbcQuantumJournalStore journal;

    private SppRunner() {
        var database = new DriverManagerJdbcDataSource(
            "org.h2.Driver", "jdbc:h2:mem:loyalty_spp;DB_CLOSE_DELAY=-1", null, null);
        runtime = LocalGeneratedServiceRuntime.jsonSnapshots(database, mapper, ignored -> null);
        GeneratedApplicationDeployment.install(runtime, "sppApp");
        journal = (JdbcQuantumJournalStore) runtime.getQuantumJournalStore();
    }

    private String key(String id, int bucket) {
        return CompositeObjectId.encode(List.of(id, bucket));
    }

    private JsonNode execute(JsonNode fixture, boolean guard) throws Exception {
        String id = fixture.required("id").asText();
        String unit = fixture.required("unit").asText();
        String entryPoint = "run" + Character.toUpperCase(unit.charAt(0)) + unit.substring(1);
        ObjectNode data = fixture.<ObjectNode>required("data").deepCopy();
        var opened = new TreeMap<Integer, Long>();
        opened.put(BANK, guard ? POSITION_LIMIT : BANK_OPEN);
        opened.put(DEBT, data.required("debtBefore").asLong());
        opened.put(PENDING, data.remove("pendingBefore").asLong());
        opened.put(NEW_LOT, 0L);
        for (JsonNode lot : data.required("lots")) {
            opened.put(lot.required("bucketCode").asInt(), lot.required("pointsBefore").asLong());
        }

        var request = mapper.createObjectNode();
        request.putObject("AppHeader").put("globalSerialNumber", id);
        request.set("wallet", data.put("reference", id));
        var positions = request.putArray("pointPositions");
        for (var position : opened.entrySet()) {
            var bucket = position.getKey();
            var points = position.getValue();
            journal.seedCurrentValue("$state", ATTRIBUTE, key(id, bucket), BigDecimal.valueOf(points));
            positions.addObject().put("reference", id).put("bucketCode", bucket).put("points", points);
        }

        Class<?> dtoType = Class.forName("demo.loyaltyos.loyalty.model."
            + Character.toUpperCase(entryPoint.charAt(0)) + entryPoint.substring(1) + "Request");
        Object dto = mapper.treeToValue(request, dtoType);
        runtime.executeGeneratedService("loyalty." + entryPoint, dto);
        var state = BusinessChecks.scenarioResult();
        var closed = new TreeMap<Integer, Long>();
        for (int bucket : opened.keySet()) {
            closed.put(bucket, journal.findCurrentValue(ATTRIBUTE, key(id, bucket)).orElseThrow().longValueExact());
        }
        if (guard) {
            if (state == null || state.passed() || !state.code().equals("QUANTUM_BOUND_REJECTED") || !opened.equals(closed)) {
                throw new IllegalStateException("Expected bound rejection with every opening position preserved");
            }
            return mapper.createObjectNode().put("guard", state.code());
        }
        if (state != null && !state.passed()) throw new IllegalStateException(id + ": " + state.code());
        if (total(opened) != total(closed)) throw new IllegalStateException(id + ": points not conserved");
        JsonNode wallet = mapper.valueToTree(dto).required("wallet");
        var result = mapper.createObjectNode();
        for (String field : RECEIPT_FIELDS) {
            JsonNode value = wallet.required(field);
            result.set(field, value.isNull() ? mapper.getNodeFactory().numberNode(0) : value);
        }
        long debt = closed.get(DEBT);
        long spendable = closed.tailMap(NEW_LOT, true).values().stream().mapToLong(Long::longValue).sum();
        if (debt > 0 && spendable > 0) throw new IllegalStateException(id + ": spendable points coexist with debt");
        result.put("balance", spendable - debt);
        result.put("debt", debt);
        result.put("pending", closed.get(PENDING));

        var decodedLots = new TreeMap<Integer, JsonNode>();
        for (JsonNode lot : wallet.required("lots")) {
            decodedLots.put(lot.required("bucketCode").asInt(), lot.path("expiresOn"));
        }
        if (closed.get(NEW_LOT) > 0) decodedLots.put(NEW_LOT, wallet.path("newExpiry"));
        var lots = result.putArray("lots");
        for (var lot : decodedLots.entrySet()) {
            var row = lots.addObject().put("bucketCode", lot.getKey()).put("points", closed.get(lot.getKey()));
            row.set("expiresOn", lot.getValue().isMissingNode() ? mapper.nullNode() : lot.getValue());
        }

        var entries = new ArrayList<JsonNode>();
        wallet.required("entries").forEach(entries::add);
        entries.sort(Comparator.comparingInt(entry -> entry.path("bucketCode").asInt()));
        var entryArray = result.putArray("entries");
        for (var entry : entries) {
            var row = entryArray.addObject().put("bucketCode", entry.path("bucketCode").asInt());
            for (String field : ENTRY_FIELDS.subList(1, ENTRY_FIELDS.size())) {
                row.set(field, entry.has(field) ? entry.get(field) : mapper.nullNode());
            }
        }
        return mapper.createObjectNode().put("id", id).put("unit", unit).set("result", result);
    }

    private static long total(Map<Integer, Long> positions) {
        return positions.values().stream().mapToLong(Long::longValue).sum();
    }

    public static void main(String[] args) throws Exception {
        boolean guard = args.length == 1 && args[0].equals("--guard");
        var runner = new SppRunner();
        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = input.readLine()) != null;) {
                JsonNode result = runner.execute(runner.mapper.readTree(line), guard);
                System.out.println("@RESULT " + runner.mapper.writeValueAsString(result));
            }
        }
    }
}
