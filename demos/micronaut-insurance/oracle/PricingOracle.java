package pl.altkom.asc.lab.micronaut.poc.pricing.init;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import pl.altkom.asc.lab.micronaut.poc.pricing.domain.Calculation;
import pl.altkom.asc.lab.micronaut.poc.pricing.domain.Tariff;

public final class PricingOracle {
    public static Object run(ObjectMapper mapper, JsonNode in) {
        Tariff tariff = switch (in.required("product").asText()) {
            case "TRI" -> DemoTariffsFactory.travel();
            case "HSI" -> DemoTariffsFactory.house();
            case "FAI" -> DemoTariffsFactory.farm();
            default -> DemoTariffsFactory.car();
        };
        List<String> covers = new ArrayList<>();
        in.required("covers").forEach(c -> covers.add(c.asText()));
        Map<String, Object> answers = new LinkedHashMap<>();
        in.required("answers").fields().forEachRemaining(e ->
                answers.put(e.getKey(), e.getValue().isNumber() ? new BigDecimal(e.getValue().asText()) : e.getValue().asText()));
        Map<String, Object> out = new LinkedHashMap<>();
        try {
            Calculation calculation = tariff.calculatePrice(new Calculation(in.required("product").asText(),
                    LocalDate.parse(in.required("from").asText()), LocalDate.parse(in.required("to").asText()), covers, answers));
            Map<String, Object> prices = new LinkedHashMap<>();
            calculation.getCovers().forEach((code, cover) ->
                    prices.put(code, cover.getPrice() == null ? null : cover.getPrice().toPlainString()));
            out.put("total", calculation.getTotalPremium().toPlainString());
            out.put("covers", prices);
        } catch (NullPointerException npe) {
            out.put("crash", "NPE");
        }
        return out;
    }
}
