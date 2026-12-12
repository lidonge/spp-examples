import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.repository.CompositeObjectId;
import com.servpp.service.runtime.BusinessChecks;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import com.servpp.service.runtime.TechnicalHydration;
import com.servpp.service.transaction.BusinessTransactionRejection;
import com.servpp.service.transaction.DeclaredTransactionContext;
import com.servpp.service.transaction.TransactionMode;
import java.io.*;
import java.math.BigDecimal;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Front end of the demo (the role of the exchange's API gateway): it only calls generated S++ scenarios, in the shape of the
 *  original's command stream. stdin: cases/NAME.jsonl (tools/gen-cases.py); stdout: one JSON object per sequence in the oracle's shape
 *  (result code, events, every user's base and quote balance per command; open orders and fees at the end).
 *  Entering an order and closing the books are two calls: placeOrder / moveOrder, then closeBooks. In a deployment the APP schedule
 *  triggers the closing. The test setup (market, accounts, deposits) is written straight into the repository and the quantum store. */
public final class XRunner {
    static final String URL = "jdbc:h2:mem:xcore;DB_CLOSE_DELAY=-1";
    static final String MODEL = "demo.xcore.xcore.model.";
    static final ObjectMapper M = new ObjectMapper().findAndRegisterModules();
    static LocalGeneratedServiceRuntime rt;
    static long next;

    public static void main(String[] a) throws Exception {
        var ds = new DriverManagerJdbcDataSource("org.h2.Driver", URL, null, null);
        var in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        var out = new PrintStream(new BufferedOutputStream(System.out), false, StandardCharsets.UTF_8);
        for (String line; (line = in.readLine()) != null; ) {
            if (line.isBlank()) continue;
            JsonNode c = M.readTree(line);
            try (var con = ds.getConnection(); var st = con.createStatement()) {
                st.execute("DROP ALL OBJECTS");
                            }
            rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, M, ignored -> null);
            GeneratedApplicationDeployment.install(rt, "xcoreApp");
            JsonNode sp = c.get("spec");
            insert("Market", "X", Map.of("symbol", "X", "baseScaleK", sp.get("baseScaleK").asLong(), "quoteScaleK", sp.get("quoteScaleK").asLong(),
                    "takerFee", sp.get("takerFee").asLong(), "makerFee", sp.get("makerFee").asLong()));
            seed("Market.fees", "X", BigDecimal.ZERO);
            List<Long> users = new ArrayList<>();
            for (JsonNode u : c.get("users")) {
                long uid = u.get("uid").asLong();
                users.add(uid);
                open(uid, "BASE", new BigDecimal(u.get("base").asText()));
                open(uid, "QUOTE", new BigDecimal(u.get("quote").asText()));
            }
            next = 0;
            StringBuilder j = new StringBuilder("{\"id\":\"").append(c.get("id").asText()).append("\",\"steps\":[");
            int k = 0;
            for (JsonNode m : c.get("cmds")) {
                String op = m.get("op").asText();
                Map<String, Object> cmd = new HashMap<>(Map.of("symbol", "X", "orderId", m.get("o").asLong(), "uid", m.get("u").asLong(), "seq", ++next, "live", true));
                String code;
                List<String> ev = new ArrayList<>();
                switch (op) {
                    case "P" -> {
                        cmd.putAll(Map.of("side", m.get("side").asText(), "kind", m.get("type").asText(), "price", m.get("price").asLong(),
                                "reserve", m.get("reserve").asLong(), "size", m.get("size").asLong()));
                        var env = envelope("cmd", cmd, "market", Map.of(), "pay", Map.of(), "receive", Map.of(), "placed", List.of());
                        code = run("placeOrder", env);
                        if (code.equals("SUCCESS")) code = close(ev);
                    }
                    case "M" -> {
                        cmd.put("price", m.get("price").asLong());
                        var env = envelope("cmd", cmd, "market", Map.of(), "rest", Map.of(), "placed", List.of());
                        code = run("moveOrder", env);
                        if (code.equals("SUCCESS")) code = close(ev);
                    }
                    case "C" -> {
                        var env = envelope("cmd", cmd, "rest", Map.of(), "report", Map.of());
                        code = run("cancelOrder", env);
                        if (code.equals("SUCCESS")) reduced(env, ev);
                    }
                    default -> {
                        cmd.put("size", m.get("size").asLong());
                        var env = envelope("cmd", cmd, "rest", Map.of(), "report", Map.of());
                        code = run("reduceOrder", env);
                        if (code.equals("SUCCESS")) reduced(env, ev);
                    }
                }
                if (k++ > 0) j.append(',');
                j.append("{\"code\":\"").append(code).append("\",\"ev\":[");
                for (int i = 0; i < ev.size(); i++) j.append(i > 0 ? "," : "").append('"').append(ev.get(i)).append('"');
                j.append("],\"bal\":{");
                for (int i = 0; i < users.size(); i++)
                    j.append(i > 0 ? "," : "").append('"').append(users.get(i)).append("\":[").append(plain(bal(users.get(i), "BASE")))
                            .append(',').append(plain(bal(users.get(i), "QUOTE"))).append(']');
                j.append("}}");
            }
            j.append("],\"orders\":[");
            TreeMap<Long, String> open = new TreeMap<>();
            Class<?> orderType = model("Order");
            for (Object row : TechnicalHydration.run(() -> rt.getRepository().findAll("Order", orderType))) {
                JsonNode r = M.valueToTree(row);
                if (!r.get("live").asBoolean()) continue;
                open.put(r.get("orderId").asLong(), "[" + r.get("uid").asLong() + "," + r.get("orderId").asLong() + ",\"" + r.get("side").asText() + "\","
                        + r.get("price").asLong() + "," + (r.get("left").asLong() + r.get("filled").asLong()) + "," + r.get("filled").asLong() + ","
                        + r.get("reserve").asLong() + "]");
            }
            j.append(String.join(",", open.values()));
            j.append("],\"fees\":[0,").append(plain(value("Market.fees", "X"))).append("]}");
            out.println(j);
            out.flush();
        }
        out.flush();
        System.exit(0);
    }

    /** closing the books: events in the original's order (reject first, then the trades) */
    static String close(List<String> ev) throws Exception {
        var env = envelope("range", Map.of("symbol", "X"), "market", Map.of(), "asks", List.of(), "bids", List.of(), "report", Map.of());
        String code = run("closeBooks", env);
        if (!code.equals("SUCCESS")) return code;
        JsonNode r = M.valueToTree(env.get("report"));
        for (JsonNode x : r.path("rejects")) ev.add("J " + x.get("size").asLong());
        for (JsonNode f : r.path("fills")) {
            boolean bf = f.get("bidFirst").asBoolean(), bd = f.get("bidDone").asBoolean(), ad = f.get("askDone").asBoolean();
            ev.add("T " + f.get(bf ? "bidId" : "askId").asLong() + " " + f.get("size").asLong() + " " + f.get("price").asLong() + " "
                    + ((bf ? bd : ad) ? 1 : 0) + " " + ((bf ? ad : bd) ? 1 : 0));
        }
        return code;
    }

    static void reduced(Map<String, Object> env, List<String> ev) {
        JsonNode r = M.valueToTree(env.get("report"));
        ev.add("R " + r.get("reduced").asLong() + " " + (r.get("done").asBoolean() ? 1 : 0));
    }

    /** request envelope = the scenario's participants; the generated request class is filled from it and the scenario mutates it in place */
    static Map<String, Object> envelope(Object... kv) {
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i < kv.length; i += 2) m.put((String) kv[i], kv[i + 1]);
        return m;
    }

    static String run(String scenario, Map<String, Object> env) throws Exception {
        Object in = M.convertValue(env, model(Character.toUpperCase(scenario.charAt(0)) + scenario.substring(1) + "Request"));
        BusinessChecks.restoreScenarioResult(null);
        String diag = "";
        try {
            rt.executeGeneratedService("xcore." + scenario, in);
        } catch (Exception failure) {
            Throwable cause = failure;
            while (cause != null && !(cause instanceof BusinessTransactionRejection)) cause = cause.getCause();
            if (cause == null) return "RUNTIME_ERROR " + String.valueOf(failure.getMessage()).split("\n")[0];
            diag = cause.getMessage();
        }
        var check = BusinessChecks.scenarioResult();
        if (diag.isEmpty() && check != null && !check.passed()) diag = check.code();
        Map<String, Object> back = M.convertValue(in, new com.fasterxml.jackson.core.type.TypeReference<Map<String, Object>>() { });
        env.putAll(back);
        return diag.isEmpty() ? "SUCCESS" : diag;
    }

    static Class<?> model(String type) throws ClassNotFoundException { return Class.forName(MODEL + type); }

    static void insert(String type, String key, Map<String, ?> fields) throws Exception {
        var row = M.convertValue(fields, model(type));
        var repo = rt.getRepository();
        DeclaredTransactionContext.execute(TransactionMode.LOCAL, () -> repo.executeInTransaction(() -> repo.insert(type, key, row)));
    }

    static void seed(String attribute, String key, BigDecimal v) {
        rt.getQuantumJournalStore().seedCurrentValue("orderPool", attribute, key, v);
    }

    static String pkey(long uid, String currency) { return CompositeObjectId.encode(List.of(uid, currency)); }

    static void open(long uid, String currency, BigDecimal balance) throws Exception {
        insert("Position", pkey(uid, currency), Map.of("uid", uid, "currency", currency));
        seed("Position.balance", pkey(uid, currency), balance);
    }

    static BigDecimal value(String attribute, String key) {
        return rt.getQuantumJournalStore().findCurrentValue(attribute, key).orElse(BigDecimal.ZERO);
    }

    static BigDecimal bal(long uid, String currency) { return value("Position.balance", pkey(uid, currency)); }

    static String plain(BigDecimal v) { return v.stripTrailingZeros().toPlainString(); }
}
