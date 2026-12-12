package pl.altkom.asc.lab.micronaut.poc.payment.domain;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

public final class PaymentOracle {
    public static Object run(ObjectMapper mapper, JsonNode in) {
        PolicyAccount account = new PolicyAccount("P", "A");
        for (JsonNode entry : in.required("entries")) {
            BigDecimal amount = new BigDecimal(entry.required("amount").asText());
            LocalDate date = LocalDate.parse(entry.required("date").asText());
            switch (entry.required("kind").asText()) {
                case "expected" -> account.expectedPayment(amount, date);
                case "in" -> account.inPayment(amount, date);
                default -> account.outPayment(amount, date);
            }
        }
        List<String> balances = new ArrayList<>();
        for (JsonNode at : in.required("at")) {
            balances.add(account.balanceAt(LocalDate.parse(at.asText())).toPlainString());
        }
        return Map.of("balances", balances);
    }
}
