import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.BufferedReader;
import java.io.InputStreamReader;

/** Reads one JSON case per line and prints the result of the unmodified ASC Lab domain classes. */
public final class OracleMain {
    public static void main(String[] args) throws Exception {
        var mapper = new ObjectMapper();
        try (var input = new BufferedReader(new InputStreamReader(System.in))) {
            for (String line; (line = input.readLine()) != null; ) {
                JsonNode in = mapper.readTree(line);
                Object out;
                switch (in.required("unit").asText()) {
                    case "price" -> out = pl.altkom.asc.lab.micronaut.poc.pricing.init.PricingOracle.run(mapper, in);
                    case "terminate", "expired" -> out = pl.altkom.asc.lab.micronaut.poc.policy.domain.PolicyOracle.run(mapper, in);
                    case "balance" -> out = pl.altkom.asc.lab.micronaut.poc.payment.domain.PaymentOracle.run(mapper, in);
                    default -> throw new IllegalArgumentException(in.toString());
                }
                System.out.println(mapper.writeValueAsString(out));
            }
        }
    }
}
