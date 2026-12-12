import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.BusinessChecks;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;

/** Drive the generated front-end entry points and serialize their mutated request facts. */
public final class SppRunner {
    public static void main(String[] args) throws Exception {
        var mapper = new ObjectMapper().registerModule(new JavaTimeModule())
                .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS)
                .disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS);
        var datasource = new DriverManagerJdbcDataSource(
                "org.h2.Driver", "jdbc:h2:mem:insurance;DB_CLOSE_DELAY=-1", null, null);
        var runtime = LocalGeneratedServiceRuntime.jsonSnapshots(datasource, mapper, ignored -> null);
        GeneratedApplicationDeployment.install(runtime, "insuranceApp");

        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = input.readLine()) != null; ) {
                var envelope = mapper.readTree(line);
                String scenario = envelope.required("scenario").asText();
                String requestClass = Character.toUpperCase(scenario.charAt(0)) + scenario.substring(1) + "Request";
                Class<?> type = Class.forName("demo.insure.insurance.model." + requestClass);
                Object request = mapper.treeToValue(envelope.required("request"), type);
                runtime.executeGeneratedService("insurance." + scenario, request);
                var result = BusinessChecks.scenarioResult();
                ObjectNode output = mapper.valueToTree(request);
                if (result != null && !result.passed()) {
                    output.put("_rejected", result.code());
                }
                System.out.println("@RESULT " + mapper.writeValueAsString(output));
            }
        }
    }
}
