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

/** Drive the generated front end; plot quantities are seeded in, and read back from, the quantum journal. */
public final class SppRunner {
    static final String[] FIELDS = {"qty", "harvested", "dumped"};

    public static void main(String[] args) throws Exception {
        var json = new ObjectMapper().enable(com.fasterxml.jackson.databind.DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS);
        var datasource = new DriverManagerJdbcDataSource("org.h2.Driver", "jdbc:h2:mem:farm;DB_CLOSE_DELAY=-1", null, null);
        var runtime = LocalGeneratedServiceRuntime.jsonSnapshots(datasource, json, ignored -> null);
        GeneratedApplicationDeployment.install(runtime, "farmApp");
        var journal = runtime.getQuantumJournalStore();

        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            int caseNumber = 0;
            for (String line; (line = input.readLine()) != null; caseNumber++) {
                var envelope = json.readTree(line);
                String scenario = envelope.required("scenario").asText();
                var facts = (ObjectNode) envelope.required("request");
                for (JsonNode plot : facts.path("plots")) {
                    String key = plot.required("area").asText();
                    for (String field : FIELDS) {
                        journal.seedCurrentValue("$state", "Plot." + field, key, BigDecimal.valueOf(plot.path(field).asLong()));
                    }
                }
                String requestType = Character.toUpperCase(scenario.charAt(0)) + scenario.substring(1) + "Request";
                Class<?> type = Class.forName("demo.tania.farm.model." + requestType);
                Object request = json.treeToValue(facts, type);
                runtime.executeGeneratedService("farm." + scenario, request);
                ObjectNode output = json.valueToTree(request);
                var outcome = BusinessChecks.scenarioResult();
                if (outcome != null && !outcome.passed()) output.put("_rejected", outcome.code());
                for (JsonNode plot : output.path("plots")) {
                    String key = plot.required("area").asText();
                    for (String field : FIELDS) {
                        journal.findCurrentValue("Plot." + field, key)
                                .ifPresent(v -> ((ObjectNode) plot).put(field, v.longValueExact()));
                    }
                }
                System.out.println("@RESULT " + json.writeValueAsString(output));
            }
        }
    }
}
