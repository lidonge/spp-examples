import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.BusinessChecks;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import com.servpp.service.transaction.JdbcQuantumJournalStore;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.util.Set;

/** Invoke the generated scenario and independently read its journaled state. */
public final class SppRunner {
    private static final BigDecimal POOL = BigDecimal.valueOf(1_000_000);
    private static final Set<String> LIVE_STATUSES = Set.of("CONFIRMED", "CHECKED_IN", "HELD", "PENDING_PAYMENT");

    private final ObjectMapper mapper = new ObjectMapper()
            .registerModule(new JavaTimeModule()).disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS);
    private final LocalGeneratedServiceRuntime runtime = LocalGeneratedServiceRuntime.jsonSnapshots(
            new DriverManagerJdbcDataSource("org.h2.Driver", "jdbc:h2:mem:kamra;DB_CLOSE_DELAY=-1", null, null),
            mapper, ignored -> null);
    private final JdbcQuantumJournalStore journal;

    private SppRunner() {
        GeneratedApplicationDeployment.install(runtime, "hotel");
        journal = runtime.getQuantumJournalStore();
    }

    public static void main(String[] args) throws Exception {
        var runner = new SppRunner();
        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            int sequence = 0;
            for (String line; (line = input.readLine()) != null; sequence++) {
                ObjectNode inputCase = (ObjectNode) runner.mapper.readTree(line);
                ObjectNode result = runner.run(args[0], inputCase, "case" + sequence);
                System.out.println("@RESULT " + runner.mapper.writeValueAsString(result));
            }
        }
    }

    private ObjectNode run(String unit, ObjectNode input, String key) throws Exception {
        ObjectNode facts = mapper.createObjectNode();
        String scenario = switch (unit) {
            case "inventory" -> {
                ObjectNode stay = ((ObjectNode) input.required("stay")).deepCopy();
                var existing = stay.putArray("existing");
                for (JsonNode booking : input.required("stay").required("existing")) {
                    if (LIVE_STATUSES.contains(booking.required("status").asText())) {
                        var live = ((ObjectNode) booking).deepCopy();
                        live.remove("status");
                        existing.add(live);
                    }
                }
                facts.set("stay", stay);
                facts.set("roomNights", input.required("roomNights"));
                seedInventory(facts, input.path("staleNight").asInt(-1), key);
                yield "bookStay";
            }
            case "pricing" -> {
                facts.set("quote", input);
                yield "quoteStay";
            }
            case "cancellation" -> {
                facts.set("cancel", input);
                yield "quoteCancellation";
            }
            case "folio" -> {
                facts.set("folio", input);
                facts.putObject("book").put("folioKey", key);
                seed("FolioBook.chargePool", key, POOL);
                seed("FolioBook.paymentPool", key, POOL);
                seed("FolioBook.balance", key, BigDecimal.ZERO);
                yield "repriceFolio";
            }
            default -> throw new IllegalArgumentException(unit);
        };
        facts.putObject("AppHeader").put("globalSerialNumber", key);
        String model = "demo.wave3.hospitality.model." + Character.toUpperCase(scenario.charAt(0))
                + scenario.substring(1) + "Request";
        Object dto = mapper.treeToValue(facts, Class.forName(model));
        runtime.executeGeneratedService("hospitality." + scenario, dto);
        ObjectNode result = mapper.valueToTree(dto);
        var outcome = BusinessChecks.scenarioResult();
        if (outcome != null && !outcome.passed()) {
            result.put("runtimeError", outcome.code());
        }
        if (unit.equals("inventory")) {
            readInventory(result);
        } else if (unit.equals("folio")) {
            readFolio(result, key);
        }
        return result;
    }

    private void seedInventory(ObjectNode facts, int staleNight, String key) {
        int index = 0;
        for (JsonNode node : facts.required("roomNights")) {
            var position = (ObjectNode) node;
            String positionKey = key + "night" + index;
            position.put("nightKey", positionKey);
            LocalDate day = date(position, "night");
            long occupied = 0;
            for (JsonNode stay : facts.required("stay").required("existing")) {
                LocalDate arrival = date(stay, "arrival");
                LocalDate departure = date(stay, "departure");
                if (!departure.isAfter(arrival)) {
                    departure = arrival.plusDays(1);
                }
                if (!day.isBefore(arrival) && day.isBefore(departure)) {
                    occupied++;
                }
            }
            long capacity = position.required("capacity").longValue();
            long held = position.required("groupHeld").longValue();
            long available = index == staleNight ? 0 : Math.max(0, capacity - occupied - held);
            seed("RoomNight.free", positionKey, BigDecimal.valueOf(available));
            seed("RoomNight.committed", positionKey, BigDecimal.valueOf(capacity - available));
            index++;
        }
    }

    private void readInventory(ObjectNode result) {
        for (JsonNode node : result.required("roomNights")) {
            var position = (ObjectNode) node;
            String key = position.required("nightKey").asText();
            long free = value("RoomNight.free", key).longValueExact();
            long committed = value("RoomNight.committed", key).longValueExact();
            if (free + committed != position.required("capacity").longValue()) {
                throw new AssertionError("Room-night not conserved: " + key);
            }
            position.put("free", free);
            position.put("committed", committed);
        }
    }

    private void readFolio(ObjectNode result, String key) {
        BigDecimal chargePool = value("FolioBook.chargePool", key);
        BigDecimal paymentPool = value("FolioBook.paymentPool", key);
        BigDecimal balance = value("FolioBook.balance", key);
        if (chargePool.add(paymentPool).add(balance).compareTo(POOL.add(POOL)) != 0) {
            throw new AssertionError("Folio not conserved: " + key);
        }
        result.put("chargePosted", POOL.subtract(chargePool));
        result.put("paymentPosted", paymentPool.subtract(POOL));
        result.put("balance", balance);
    }

    private static LocalDate date(JsonNode record, String field) {
        return LocalDate.parse(record.required(field).asText());
    }

    private void seed(String field, String key, BigDecimal amount) {
        journal.seedCurrentValue("$state", field, key, amount);
    }

    private BigDecimal value(String field, String key) {
        return journal.findCurrentValue(field, key).orElseThrow();
    }
}
