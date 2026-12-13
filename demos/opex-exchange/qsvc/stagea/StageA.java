package stagea;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.servpp.impl.quantum.hosted.QServiceHostMain;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.BusinessChecks;
import com.servpp.service.server.DefaultServiceContainer;
import com.servpp.service.runtime.GeneratedServiceEntry;
import com.servpp.service.runtime.ScheduledServices;
import com.servpp.service.ngr.QuantumStores;
import com.servpp.service.transaction.*;
import com.servpp.service.Service;

import java.lang.reflect.InvocationTargetException;
import java.math.BigDecimal;
import java.net.URI;
import java.net.http.*;
import java.nio.file.Path;
import java.time.Duration;
import java.util.*;

/** Stage A: orders from generated scenarios through the embedded hosted push group. */
public final class StageA {
    static final ObjectMapper JSON = new ObjectMapper();
    static final String PKG = "com.servpp.generated.opexv11.";
    static QuantumJournalStore journal;
    static HttpClient http = HttpClient.newHttpClient();
    static String base;

    static String post(String path, String body) throws Exception {
        var r = http.send(HttpRequest.newBuilder(URI.create(base + path)).header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body)).build(), HttpResponse.BodyHandlers.ofString());
        return r.body();
    }

    static void provision(String key, Map<String, Object> row) throws Exception {
        String reply = post("/hosted/push/provision", JSON.writeValueAsString(Map.of("key", key, "row", row)));
        if (!reply.contains("\"ok\":true")) throw new IllegalStateException(reply);
    }

    static Map<String, Object> bal(String a) { return Map.of("precision", 32, "scale", 14, "amount", a); }

    static void position(String account, String trader, String amount) throws Exception {
        provision("pos|" + account, Map.of("type", "Position", "key", account, "facts", Map.of("account", account, "trader", trader),
                "balances", Map.of("balance", bal(amount))));
    }

    static long qNanos; static long qCount;
    static BigDecimal balance(String account) throws Exception {
        long t=System.nanoTime(); try { return balance0(account); } finally { qNanos+=System.nanoTime()-t; qCount++; }
    }
    static BigDecimal balance0(String account) throws Exception {
        JsonNode n = JSON.readTree(post("/hosted/push/query", JSON.writeValueAsString(Map.of("type", "Position", "key", account))));
        return new BigDecimal(n.path("row").path("balance").asText("0"));
    }

    static Class<?> model(String n) throws Exception { return Class.forName(PKG + n); }
    static Object value(String n, Map<String, Object> f) throws Exception { return JSON.convertValue(f, model("model." + n)); }
    static Object get(Object v, String p) throws Exception { return v.getClass().getMethod("get" + p).invoke(v); }
    static void set(Object v, String p, Object f) throws Exception {
        for (var m : v.getClass().getMethods()) if (m.getName().equals("set" + p) && m.getParameterCount() == 1) { m.invoke(v, f); return; }
        throw new NoSuchMethodException(p);
    }

    static String execute(String service, Object... values) throws Exception {
        Object request = model("model." + Character.toUpperCase(service.charAt(0)) + service.substring(1) + "Request").getDeclaredConstructor().newInstance();
        for (int i = 0; i < values.length; i += 2) {
            String p = values[i].toString();
            set(request, Character.toUpperCase(p.charAt(0)) + p.substring(1), values[i + 1]);
        }
        BusinessChecks.restoreScenarioResult(null);
        try {
            GeneratedServiceEntry.executeHttp(service, request);
        } catch (RuntimeException failure) {
            for (Throwable c = failure; c != null; c = c.getCause()) if (c instanceof BusinessTransactionRejection) return c.getMessage();
            throw failure;
        }
        var check = BusinessChecks.scenarioResult();
        return check == null || check.passed() ? "" : check.code();
    }

    static Map<String, Object> positions = new HashMap<>();
    static Object config, book;
    static long acceptNo = 0;
    static int fills = 0;

    static Map<String, BigDecimal> fresh = new HashMap<>();
    static void prefetch(String... accounts) throws Exception {
        JsonNode n = JSON.readTree(post("/hosted/push/query", JSON.writeValueAsString(Map.of("type", "Position", "keys", List.of(accounts)))));
        int i = 0;
        for (JsonNode r : n.path("rows")) fresh.put(accounts[i++], new BigDecimal(r.path("row").path("balance").asText("0")));
    }
    static Object position(String account, String trader) throws Exception {
        BigDecimal b = fresh.containsKey(account) ? fresh.get(account) : balance(account);
        Object p = positions.computeIfAbsent(account, k -> {
            try { return value("Position", Map.of("account", account, "trader", trader, "balance", b)); } catch (Exception e) { throw new RuntimeException(e); }
        });
        set(p, "Balance", b);
        //noseed
        return p;
    }

    static String order(String user, boolean buy, String price, String qty, String tif) throws Exception {
        String pay = (buy ? "Y" : "X"), rec = (buy ? "X" : "Y");
        var fields = new HashMap<String, Object>();
        long no = ++acceptNo;
        fields.put("orderId", "O" + no);
        fields.put("acceptNo", no);
        fields.put("acceptTs", System.currentTimeMillis());
        fields.put("quantity", new BigDecimal(qty));
        fields.put("orderType", "LIMIT");
        fields.put("tif", tif);
        fields.put("price", new BigDecimal(price));
        qCount++; long qt = System.nanoTime(); prefetch(user + "|" + pay, user + "|" + rec); qNanos += System.nanoTime() - qt;
        var request = value("OrderRequest", fields);
        var settlement = value("Settlement", Map.of());
        set(settlement, "Receive", position(user + "|" + rec, user));
        var rates = value("TraderContract", Map.of("makerRate", BigDecimal.ZERO, "takerRate", BigDecimal.ZERO));
        Object payPos = position(user + "|" + pay, user);
        String diagnostic;
        Object report;
        try (var schedules = ScheduledServices.open()) {
            schedules.bind("opexv11", "OrderBook", (Class) config.getClass(), "X_Y", config);
            diagnostic = execute(buy ? "submitBuy" : "submitSell", "request", request, "rates", rates, "market", book,
                    "config", config, "pay", payPos, "settlement", settlement);
            report = schedules.result("opexv11", "report", model("model.MatchReport"));
        }
        if (diagnostic.isEmpty() && report != null && get(report, "Fills") instanceof List<?> l) fills += l.size();
        return diagnostic;
    }

    public static void main(String[] args) throws Exception {
        var cfg = QServiceHostMain.Config.load(Path.of(args[0]));
        var host = QServiceHostMain.start(cfg);
        base = "http://127.0.0.1:" + host.port();
        int n = Integer.parseInt(args[1]);
        journal = new InMemoryQuantumJournalStore();
        QuantumStores.process().setQuantumJournalStore(journal);
        // NGR: the generated application constructs every service with its callees; register the ones this driver calls.
        var registered = List.of("checkOrderMarket", "checkBuyFunding", "checkSellFunding", "checkOrderTicks", "marketBuyLimit",
                "marketSellLimit", "checkTimeInForce", "checkMarketBuyLimit", "checkCanceled", "checkMarketPrecision", "openMarket",
                "reconcile", "recordBuy", "recordSell", "cancelOrder", "submitBuy", "submitSell", "submitCancel");
        // Typed wiring (no decoration hook): built unwired, as the identity deploy operator did; register what this driver calls.
        for (var entry : new com.servpp.generated.Opexv11AppApplication(new com.servpp.generated.Opexv11AppApplication.DataSources()).services().entrySet()) {
            String name = entry.getKey().substring(entry.getKey().indexOf('.') + 1);
            if (registered.contains(name)) {
                DefaultServiceContainer.getInstance().registerService("opexv11." + name, entry.getValue());
                DefaultServiceContainer.getInstance().registerService(name, entry.getValue());
            }
        }
        QServiceHostedPush.install(StageA.class.getClassLoader(), "opexv11", "OrderBook", URI.create(base), host.release,
                Duration.ofSeconds(10), QServiceClientSecurity.insecure());
        var cfgMap = new HashMap<String, Object>(Map.of("available", true, "baseScale", 14, "quoteScale", 14, "priceTick", new BigDecimal("0.01"),
                "quantityTick", new BigDecimal("0.01"), "minOrder", BigDecimal.ONE, "maxOrder", new BigDecimal("999999999999.999999"),
                "limitEnabled", true, "marketEnabled", true));
        config = value("Market", cfgMap);
        book = value("MarketAccount", Map.of("symbol", "X_Y", "cash", BigDecimal.ZERO));
        position("platform|X", "platform", "0");
        position("platform|Y", "platform", "0");
        provision("mkt", Map.of("type", "Market", "key", "X_Y", "facts", Map.of("baseScale", 14, "quoteScale", 14, "available", true,
                "limitEnabled", true, "marketEnabled", true, "priceTick", "0.01", "quantityTick", "0.01", "minOrder", "1",
                "maxOrder", "999999999999.999999"), "balances", Map.of()));
        provision("acct", Map.of("type", "MarketAccount", "key", "X_Y", "facts", Map.of("symbol", "X_Y"), "balances", Map.of("cash", bal("0")),
                "references", Map.of("baseFee", Map.of("type", "Position", "key", "platform|X"), "quoteFee", Map.of("type", "Position", "key", "platform|Y"))));
        for (String u : List.of("alice", "bob")) { position(u + "|X", u, "1000000"); position(u + "|Y", u, "1000000000"); }
        System.out.println("warm: " + order("bob", false, "100.00", "1", "GTC") + "/" + order("alice", true, "100.00", "1", "GTC"));
        System.out.println("alice X " + balance("alice|X") + " Y " + balance("alice|Y") + " bob X " + balance("bob|X") + " Y " + balance("bob|Y"));
        var rnd = new Random(7);
        var lat = new long[n];
        int rejected = 0;
        long t0 = System.nanoTime();
        for (int i = 0; i < n; i++) {
            boolean buy = rnd.nextBoolean();
            String price = String.format("%d.%02d", 99 + rnd.nextInt(3), rnd.nextInt(100));
            String qty = String.format("%d.%02d", 1 + rnd.nextInt(5), rnd.nextInt(100));
            long s = System.nanoTime();
            String d = order(rnd.nextBoolean() ? "alice" : "bob", buy, price, qty, rnd.nextInt(4) == 0 ? "IOC" : "GTC");
            lat[i] = System.nanoTime() - s;
            if (!d.isEmpty()) rejected++;
        }
        long wall = System.nanoTime() - t0;
        Arrays.sort(lat);
        System.out.printf("orders=%d rejected=%d fills=%d wall=%.0fms rate=%.0f/s p50=%.2fms p99=%.2fms%n", n, rejected, fills,
                wall / 1e6, n / (wall / 1e9), lat[n / 2] / 1e6, lat[(int) (n * 0.99)] / 1e6);
        System.out.println("conservation X " + (balance("alice|X").add(balance("bob|X"))) + " Y " + (balance("alice|Y").add(balance("bob|Y"))));
        System.out.printf("query total %.0fms for %d calls%n", qNanos/1e6, qCount);
        host.close();
        System.exit(0);
    }
}
