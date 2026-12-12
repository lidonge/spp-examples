package pl.altkom.asc.lab.micronaut.poc.policy.domain;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import pl.altkom.asc.lab.micronaut.poc.policy.shared.exceptions.BusinessException;

public final class PolicyOracle {
    public static Object run(ObjectMapper mapper, JsonNode in) {
        if (in.required("unit").asText().equals("expired")) {
            Offer offer = new Offer(null, "O", "TRI", null, null, Map.of(), BigDecimal.ZERO, Map.of(), OfferStatus.NEW,
                    LocalDate.parse(in.required("created").asText()));
            return Map.of("expired", offer.isExpired(LocalDate.parse(in.required("at").asText())));
        }
        Map<String, BigDecimal> prices = new TreeMap<>();
        BigDecimal total = BigDecimal.ZERO;
        for (var it = in.required("covers").fields(); it.hasNext(); ) {
            var e = it.next();
            BigDecimal price = new BigDecimal(e.getValue().asText());
            prices.put(e.getKey(), price);
            total = total.add(price);
        }
        Offer offer = new Offer(null, "O", "TRI", LocalDate.parse(in.required("from").asText()),
                LocalDate.parse(in.required("to").asText()), Map.of(), total, prices, OfferStatus.NEW, LocalDate.of(2018, 1, 1));
        Policy policy = new Policy("P", AgentRef.of("agent"));
        policy.addVersion(offer, Person.builder().firstName("A").lastName("B").pesel("1").build());
        List<Object> steps = new ArrayList<>();
        for (JsonNode date : in.required("terminations")) {
            Map<String, Object> step = new LinkedHashMap<>();
            try {
                policy.terminate(LocalDate.parse(date.asText()));
                step.put("error", null);
            } catch (BusinessException e) {
                step.put("error", e.getCode());
            }
            List<Object> versions = new ArrayList<>();
            policy.getVersions().stream().sorted(Comparator.comparing(PolicyVersion::getVersionNumber)).forEach(v -> {
                Map<String, Object> row = new LinkedHashMap<>();
                row.put("number", v.getVersionNumber());
                row.put("coverFrom", v.getCoverPeriod().getFrom().toString());
                row.put("coverTo", v.getCoverPeriod().getTo().toString());
                row.put("validFrom", v.getVersionValidityPeriod().getFrom().toString());
                row.put("validTo", v.getVersionValidityPeriod().getTo().toString());
                row.put("total", v.getTotalPremiumAmount().toPlainString());
                Map<String, String> covers = new TreeMap<>();
                v.getCovers().forEach(c -> covers.put(c.getCode(), c.getPrice().toPlainString()));
                row.put("covers", covers);
                versions.add(row);
            });
            step.put("versions", versions);
            steps.add(step);
        }
        return Map.of("steps", steps);
    }
}
