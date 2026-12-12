import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import com.servpp.service.transaction.DeclaredTransactionContext;
import com.servpp.service.transaction.JdbcQuantumJournalStore;
import com.servpp.service.transaction.TransactionMode;
import java.io.*;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Runs the generated settlePostings scenario (quantum update settleLegs on the H2 quantum store).
 *  stdin lines: {"id","start":[{"address","asset","amount"}],"between":[..],"issued":[..],"burned":[..],"floor"}  (legs: source,destination,asset,amount)
 *  stdout: "@RESULT {"id","rejected","message","balances":[{"address","asset","amount"}],"journal":n}".
 *  Account addresses are namespaced per command (id + ":") except world, so commands never meet; the world position carries over (its change is reported as a delta). */
public final class QRunner {
    static final String URL = "jdbc:h2:mem:ledgerq;DB_CLOSE_DELAY=-1";
    static String id(String address, String asset) { return com.servpp.service.repository.CompositeObjectId.encode(List.of(address, asset)); }

    public static void main(String[] a) throws Exception {
        var mapper = new ObjectMapper().findAndRegisterModules();
        var ds = new DriverManagerJdbcDataSource("org.h2.Driver", URL, null, null);
        var rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, mapper, ignored -> null);
        GeneratedApplicationDeployment.install(rt, "ledgerqApp");
        var repo = rt.getRepository();
        var store = rt.getQuantumJournalStore();
        var observer = new JdbcQuantumJournalStore(ds, "ledgerq_journal", "ledgerq_value");
        Class<?> account = Class.forName("demo.ledgerq.ledgerq.model.Account");
        Set<String> known = new HashSet<>();
        try (var in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                JsonNode c = mapper.readTree(line);
                String ns = c.get("id").asText() + ":";
                // positions of this command: starting balances, every account of a leg, world per asset
                Map<String, BigDecimal> start = new LinkedHashMap<>();
                for (JsonNode s : c.get("start")) start.put(ns + s.get("address").asText() + "|" + s.get("asset").asText(), new BigDecimal(s.get("amount").asText()));
                List<String[]> positions = new ArrayList<>();
                for (String k : start.keySet()) positions.add(k.split("\\|"));
                for (String kind : new String[]{"between", "issued", "burned"}) for (JsonNode l : c.get(kind)) {
                    for (String f : new String[]{"source", "destination"}) {
                        String ad = l.get(f).asText(); String as = l.get("asset").asText();
                        String key = (ad.equals("world") ? "world" : ns + ad) + "|" + as;
                        if (!start.containsKey(key) && positions.stream().noneMatch(p -> (p[0] + "|" + p[1]).equals(key))) positions.add(key.split("\\|"));
                    }
                }
                List<String[]> fresh = new ArrayList<>();
                for (String[] p : positions) if (known.add(p[0] + "|" + p[1])) fresh.add(p);
                DeclaredTransactionContext.execute(TransactionMode.LOCAL, () -> repo.executeInTransaction(() -> {
                    try {
                        for (String[] p : fresh) {
                            var row = account.getDeclaredConstructor().newInstance();
                            account.getMethod("setAddress", String.class).invoke(row, p[0]);
                            account.getMethod("setAsset", String.class).invoke(row, p[1]);
                            repo.insert("Account", id(p[0], p[1]), row);
                        }
                    } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); }
                }));
                for (String[] p : fresh) store.seedCurrentValue("$state", "Account.balance", id(p[0], p[1]), start.getOrDefault(p[0] + "|" + p[1], BigDecimal.ZERO));
                Map<String, BigDecimal> before = new LinkedHashMap<>();
                for (String[] p : positions) before.put(p[0] + "|" + p[1], observer.findCurrentValue("Account.balance", id(p[0], p[1])).orElse(BigDecimal.ZERO));
                long journalBefore = observer.findAll().size();
                ObjectNode body = mapper.createObjectNode();
                ObjectNode st = body.putObject("settlement");
                st.put("floor", c.get("floor").asText());
                for (String kind : new String[]{"between", "issued", "burned"}) {
                    ArrayNode arr = st.putArray(kind);
                    for (JsonNode l : c.get(kind)) {
                        ObjectNode o = arr.addObject();
                        o.put("source", prefix(ns, l.get("source").asText())); o.put("destination", prefix(ns, l.get("destination").asText()));
                        o.put("asset", l.get("asset").asText()); o.put("amount", l.get("amount").asText());
                    }
                }
                body.putArray("ordinaries"); body.putArray("reserves");
                boolean rejected = false; String message = "";
                try {
                    var request = mapper.convertValue(body, Class.forName("demo.ledgerq.ledgerq.model.SettlePostingsRequest"));
                    rt.executeGeneratedService("ledgerq.settlePostings", request);
                } catch (RuntimeException e) { rejected = true; message = String.valueOf(e); if (message.length() > 300) message = message.substring(0, 300); }
                ObjectNode out = mapper.createObjectNode();
                out.put("id", c.get("id").asText()); out.put("rejected", rejected); out.put("message", message);
                ArrayNode bal = out.putArray("balances");
                for (String[] p : positions) {
                    BigDecimal now = observer.findCurrentValue("Account.balance", id(p[0], p[1])).orElse(BigDecimal.ZERO);
                    ObjectNode o = bal.addObject();
                    boolean world = p[0].equals("world");
                    o.put("address", world ? "world" : p[0].substring(ns.length())); o.put("asset", p[1]);
                    o.put("amount", (world ? now.subtract(before.get(p[0] + "|" + p[1])) : now).toPlainString());   // world: delta
                    o.put("before", before.get(p[0] + "|" + p[1]).toPlainString());
                }
                out.put("journal", observer.findAll().size() - journalBefore);
                System.out.println("@RESULT " + mapper.writeValueAsString(out));
            }
        }
    }
    static String prefix(String ns, String ad) { return ad.equals("world") ? ad : ns + ad; }
}
