import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import com.servpp.service.trace.ExecutionTrace;
import com.servpp.service.transaction.JdbcQuantumJournalStore;
import java.io.*;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Front end of the demo (the role of the ledger's HTTP handlers): it only calls generated S++ scenarios.
 *  stdin: one session per line {"session","txs":[{"request":{PostTransactionRequest}}],"queries":{"prefixes":[..],"meta":[[k,v]],"groups":[..],"txMeta":[[k,v]]}}
 *  Each session is its own ledger (ledger = session id). Per transaction: ledger.postTransaction; after the session: the read scenarios,
 *  plus the balance of every position read back from the quantum store (technical check, not business code).
 *  stdout: "@RESULT {...}" per session. */
public final class SessionRunner {
    static final String URL = "jdbc:h2:mem:ledger;DB_CLOSE_DELAY=-1";
    static final ObjectMapper M = new ObjectMapper().findAndRegisterModules().configure(com.fasterxml.jackson.databind.DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false).configure(com.fasterxml.jackson.core.JsonGenerator.Feature.WRITE_BIGDECIMAL_AS_PLAIN, true);
    static LocalGeneratedServiceRuntime rt;
    static final String P = "demo.ledger.ledger.model.";

    public static void main(String[] a) throws Exception {
        var ds = new DriverManagerJdbcDataSource("org.h2.Driver", URL, null, null);
        rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, M, ignored -> null);
        GeneratedApplicationDeployment.install(rt, "ledgerApp");
        var observer = new JdbcQuantumJournalStore(ds, "ledger_journal", "ledger_value");
        try (var in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                if (line.isBlank()) continue;
                JsonNode s = M.readTree(line);
                String ledger = s.get("session").asText();
                ObjectNode out = M.createObjectNode();
                out.put("session", ledger);
                ArrayNode txs = out.putArray("txs");
                long nextId = 1;
                long t0 = System.nanoTime();
                for (JsonNode tx : s.get("txs")) {
                    ObjectNode req = tx.get("request").deepCopy();
                    ((ObjectNode) req.get("settlement")).put("ledger", ledger).put("txId", nextId);
                    ((ObjectNode) req.get("volumeFilter")).put("ledger", ledger);
                    for (String k : new String[]{"txMetas", "accountMetas"})
                        for (JsonNode m : req.get(k)) { ((ObjectNode) m).put("ledger", ledger); if (k.equals("txMetas")) ((ObjectNode) m).put("txId", nextId); }
                    JsonNode r = call("postTransaction", "PostTransactionRequest", req);
                    ObjectNode o = txs.addObject();
                    String failure = r.path("run").path("failure").asText();
                    o.put("failure", r.has("_rejected") ? "REJECTED" : failure);
                    if (r.has("_rejected")) o.put("message", r.get("_rejected").asText());
                    o.set("needed", r.path("run").path("needed")); o.set("available", r.path("run").path("available"));
                    ArrayNode ps = o.putArray("postings");
                    for (JsonNode p : r.path("postings")) ps.addObject().put("source", p.get("source").asText()).put("destination", p.get("destination").asText())
                            .put("asset", p.get("asset").asText()).put("amount", new BigDecimal(p.get("amount").asText()).toPlainString());
                    if (!r.has("_rejected") && "NONE".equals(failure)) { o.put("id", nextId); nextId++; }
                }
                out.put("postMicros", (System.nanoTime() - t0) / 1000);
                JsonNode q = s.get("queries");
                out.set("accounts", call("listAccountVolumes", "ListAccountVolumesRequest", filter(ledger, "", "", "")).get("volumes"));
                ObjectNode agg = out.putObject("aggregate");
                agg.set("all", call("readAggregateVolumes", "ReadAggregateVolumesRequest", filter(ledger, "", "", "")).get("assetVolumes"));
                for (JsonNode p : q.get("prefixes"))
                    agg.set("prefix:" + p.asText(), call("readAggregateVolumes", "ReadAggregateVolumesRequest", filter(ledger, p.asText(), "", "")).get("assetVolumes"));
                for (JsonNode m : q.get("meta"))
                    agg.set("meta:" + m.get(0).asText() + "=" + m.get(1).asText(), call("readAggregateVolumes", "ReadAggregateVolumesRequest", filter(ledger, "", m.get(0).asText(), m.get(1).asText())).get("assetVolumes"));
                ObjectNode g = filter(ledger, "", "", "");
                ArrayNode pre = g.putArray("prefixes"); int rank = 0;
                for (JsonNode p : q.get("groups")) pre.addObject().put("rank", rank++).put("text", p.asText());
                out.set("grouped", call("readGroupedVolumes", "ReadGroupedVolumesRequest", g).get("assetVolumes"));
                ObjectNode byMeta = out.putObject("txByMeta");
                for (JsonNode m : q.get("txMeta")) {
                    ObjectNode f = M.createObjectNode(); f.putObject("txFilter").put("ledger", ledger).put("metaKey", m.get(0).asText()).put("metaValue", m.get(1).asText());
                    f.putArray("txRefs");
                    ArrayNode ids = byMeta.putArray(m.get(0).asText() + "=" + m.get(1).asText());
                    for (JsonNode t : call("listTransactionsByMeta", "ListTransactionsByMetaRequest", f).get("txRefs")) ids.add(t.get("txId").asLong());
                }
                ArrayNode qs = out.putArray("quantum");
                for (JsonNode v : out.get("accounts")) {
                    String id = com.servpp.service.repository.CompositeObjectId.encode(List.of(ledger, v.get("address").asText(), v.get("asset").asText()));
                    qs.addObject().put("address", v.get("address").asText()).put("asset", v.get("asset").asText())
                            .put("balance", observer.findCurrentValue("Account.balance", id).map(BigDecimal::toPlainString).orElse("none"));
                }
                System.out.println("@RESULT " + M.writeValueAsString(out));
            }
        }
    }

    static ObjectNode filter(String ledger, String prefix, String key, String value) {
        ObjectNode f = M.createObjectNode();
        f.putObject("volumeFilter").put("ledger", ledger).put("prefix", prefix).put("metaKey", key).put("metaValue", value);
        f.putArray("volumes"); f.putArray("assetVolumes");
        return f;
    }

    static JsonNode call(String scenario, String type, JsonNode body) throws Exception {
        Class<?> c = Class.forName(P + type);
        Object request = M.convertValue(body, c);
        Object rejected = null;
        try (var capture = ExecutionTrace.capture()) {
            rt.executeGeneratedService("ledger." + scenario, request);
            var f = capture.failure();
            if (f != null) rejected = f.summary();
        } catch (RuntimeException e) { rejected = String.valueOf(e); }
        ObjectNode r = M.valueToTree(request);
        if (rejected != null) r.put("_rejected", rejected.toString());
        return r;
    }
}
