package demo.opexweb;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.servpp.impl.quantum.hosted.QServiceHostMain;
import com.servpp.service.Service;
import com.servpp.service.runtime.BusinessChecks;
import com.servpp.service.runtime.GeneratedServiceEntry;
import com.servpp.service.runtime.ScheduledServices;
import com.servpp.service.server.DefaultServiceContainer;
import com.servpp.service.transaction.BusinessTransactionRejection;
import com.servpp.service.ngr.QuantumStores;
import com.servpp.service.transaction.QServiceHostedPush;
import com.servpp.service.transaction.InMemoryQuantumJournalStore;
import com.servpp.service.transaction.QServiceClientSecurity;
import java.io.IOException;
import java.math.BigDecimal;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicLong;

/**
 * The generated S++ OPEX exchange running on QService: the order book, the balances and the custody ledger live in a hosted
 * push group inside an embedded QService host (same JVM, HTTP loopback, store selected by configuration); this class only
 * runs the generated scenarios, reads state through the host's query endpoint and keeps no business state.
 */
final class OpexEngine {
    static final ObjectMapper MAPPER = new ObjectMapper().findAndRegisterModules();
    static final String PKG = "demo.opex.opexv11.";
    static final String DOMAIN = "opexv11", GROUP = "OrderBook";
    private static final List<String> SERVICES = List.of("checkOrderMarket", "checkBuyFunding", "checkSellFunding", "checkOrderTicks",
            "marketBuyLimit", "marketSellLimit", "checkTimeInForce", "checkMarketBuyLimit", "checkCanceled", "checkMarketPrecision",
            "openMarket", "matchBooks", "settleBooks", "closeOrders", "recordBuy", "recordSell", "cancelOrder", "submitBuy", "submitSell", "submitCancel", "checkMove",
            "checkNetOut", "checkGrant", "checkDeposit", "checkMoveOutcome", "checkGrantOutcome", "checkDepositOutcome", "creditIn", "creditOut", "grantJoy",
            "recordMove", "moveCreditIn", "moveCreditOut", "enrollGrant", "depositHouse");

    /** Result of one scenario call. */
    record Outcome(boolean accepted, String diagnostic, JsonNode request, JsonNode response) {}

    /** One QService host with its HTTP client. */
    static final class Host implements AutoCloseable {
        final QServiceHostMain.Running running;
        final String base;
        final HttpClient http = HttpClient.newHttpClient();

        /** A host whose state lives in memory only. */
        Host(Path dir, Path archive) throws Exception { this(dir, archive, QServiceHostMain.Store.MEMORY, null); }

        Host(Path dir, Path archive, QServiceHostMain.Store store, Path storePath) throws Exception {
            var config = new QServiceHostMain.Config(DOMAIN, GROUP, dir.resolve("group.jar"), dir.resolve("public.der"), archive,
                    store, storePath, 1, "127.0.0.1", 0, 10_000);
            running = QServiceHostMain.start(config);
            base = "http://127.0.0.1:" + running.port();
        }

        String post(String path, Object body) {
            try {
                var response = http.send(HttpRequest.newBuilder(URI.create(base + path)).header("Content-Type", "application/json")
                        .POST(HttpRequest.BodyPublishers.ofString(MAPPER.writeValueAsString(body))).build(), HttpResponse.BodyHandlers.ofString());
                return response.body();
            } catch (IOException | InterruptedException failure) {
                throw new IllegalStateException(failure);
            }
        }

        JsonNode query(String type, Object key) throws IOException {
            return MAPPER.readTree(post("/hosted/push/query", Map.of("type", type, "key", key)));
        }

        JsonNode queryAll(String type, List<String> keys) throws IOException {
            return MAPPER.readTree(post("/hosted/push/query", Map.of("type", type, "keys", keys))).path("rows");
        }

        boolean provision(String key, Map<String, Object> row) {
            String reply = post("/hosted/push/provision", Map.of("key", key, "row", row));
            if (reply.contains("\"ok\":true")) return true;
            if (reply.contains("PUSH_PARTICIPANT_ALREADY_EXISTS")) return false;
            throw new IllegalStateException(reply);
        }

        @Override public void close() { running.close(); }
    }

    static Map<String, Object> amount(String value) { return Map.of("precision", 32, "scale", 14, "amount", value); }

    final Path dir;
    Host host;
    AutoCloseable binding;
    final AtomicLong acceptNo = new AtomicLong();
    final Map<String, Object> positions = new HashMap<>();
    Object config, book;
    String symbol;

    OpexEngine() throws Exception {
        String path = System.getProperty("QSVC_DIR");
        dir = Path.of(path != null ? path : Path.of(System.getProperty("user.dir"), "qsvc").toString());
        Path data = System.getProperty("DATA_DIR") == null ? Files.createTempDirectory("opex-qsvc") : Path.of(System.getProperty("DATA_DIR"));
        QuantumStores.process().setQuantumJournalStore(new InMemoryQuantumJournalStore());
        // NGR: the generated application constructs every service with its callees; register the ones this driver calls.
        var registered = SERVICES;
        var application = new demo.opex.Opexv11AppApplication(new demo.opex.Opexv11AppApplication.DataSources());
        application.services().forEach((qualified, service) -> {
            String name = qualified.substring(qualified.indexOf('.') + 1);
            if (registered.contains(name)) {
                DefaultServiceContainer.getInstance().registerService(DOMAIN + "." + name, service);
                DefaultServiceContainer.getInstance().registerService(name, service);
            }
        });
        var store = QServiceHostMain.Store.valueOf(System.getProperty("QSVC_STORE", "MEMORY"));
        useHost(new Host(dir, data.resolve("archive"), store, store == QServiceHostMain.Store.MEMORY ? null : data.resolve("qsvc-store")));
    }

    /** Points the generated scenarios at one host (the shared one, or a throw-away host of the load test). */
    synchronized void useHost(Host next) throws Exception {
        if (binding != null) binding.close();
        host = next;
        positions.clear();
        binding = QServiceHostedPush.install(OpexEngine.class.getClassLoader(), DOMAIN, GROUP, URI.create(next.base),
                next.running.release, Duration.ofSeconds(10), QServiceClientSecurity.insecure());
    }

    /** Opens the one market of this host: the config row, the fee positions, the market account. */
    void openMarket(String symbol, String base, String quote, Map<String, Object> facts, String feeOwner) throws Exception {
        this.symbol = symbol;
        host.provision("market|" + symbol, Map.of("type", "Market", "key", symbol, "facts", facts, "balances", Map.of()));
        openPosition(feeOwner + "|" + base, feeOwner, BigDecimal.ZERO);
        openPosition(feeOwner + "|" + quote, feeOwner, BigDecimal.ZERO);
        host.provision("account|" + symbol, Map.of("type", "MarketAccount", "key", symbol, "facts", Map.of("symbol", symbol),
                "balances", Map.of("cash", amount("0")), "references", Map.of("baseFee", Map.of("type", "Position", "key", feeOwner + "|" + base),
                        "quoteFee", Map.of("type", "Position", "key", feeOwner + "|" + quote))));
        var cfg = new HashMap<String, Object>();
        facts.forEach((k, v) -> cfg.put(k, v instanceof String s && !k.equals("symbol") ? new BigDecimal(s) : v));
        try {
            config = value("Market", cfg);
            book = value("MarketAccount", Map.of("symbol", symbol, "cash", BigDecimal.ZERO));
        } catch (Exception failure) {
            throw new IllegalStateException(failure);
        }
        recoverAcceptNo();
    }

    /** Order sequence numbers continue from the highest accepted number still in the book (no extra storage). */
    void recoverAcceptNo() throws IOException {
        long max = 0;
        JsonNode row = host.query("MarketAccount", symbol).path("row");
        for (String side : List.of("bids", "asks"))
            for (JsonNode level : row.path(side)) for (JsonNode item : level.path("items")) max = Math.max(max, item.path("acceptNo").asLong());
        acceptNo.set(max);
    }

    long nextAcceptNo() { return acceptNo.incrementAndGet(); }

    boolean openPosition(String account, String trader, BigDecimal balance) {
        return host.provision("pos|" + account, Map.of("type", "Position", "key", account, "facts", Map.of("account", account, "trader", trader),
                "balances", Map.of("balance", amount(balance.toPlainString()))));
    }

    boolean openLedger(String trader) {
        return host.provision("ledger|" + trader, Map.of("type", "CreditLedger", "key", trader, "facts", Map.of("trader", trader),
                "balances", Map.of("allowance", amount("0"))));
    }

    /** The gateway of one asset and its mirror position (the counter leg of the trader allowances). */
    boolean openGateway(String asset) {
        openPosition(mirrorAccount(asset), "gateway", BigDecimal.ZERO);
        return host.provision("gateway|" + asset, Map.of("type", "Gateway", "key", asset, "facts", Map.of("asset", asset),
                "balances", Map.of("balance", amount("0")), "references", Map.of("mirror", Map.of("type", "Position", "key", mirrorAccount(asset)))));
    }

    static String mirrorAccount(String asset) { return "gateway|" + asset; }

    /** The generated Gateway object of a custody call; the host holds its balances. */
    Object gateway(String asset) throws Exception {
        Object gateway = value("Gateway", Map.of("asset", asset, "balance", BigDecimal.ZERO));
        set(gateway, "Mirror", position(mirrorAccount(asset), "gateway", BigDecimal.ZERO));
        return gateway;
    }

    BigDecimal balance(String account) {
        try {
            JsonNode n = host.query("Position", account);
            return new BigDecimal(n.path("row").path("balance").asText("0"));
        } catch (IOException failure) {
            throw new IllegalStateException(failure);
        }
    }

    Map<String, BigDecimal> balances(List<String> accounts) throws IOException {
        var result = new HashMap<String, BigDecimal>();
        if (accounts.isEmpty()) return result;
        int i = 0;
        for (JsonNode row : host.queryAll("Position", accounts))
            result.put(accounts.get(i++), new BigDecimal(row.path("row").path("balance").asText("0")));
        return result;
    }

    BigDecimal ledgerAllowance(String trader) throws IOException {
        return new BigDecimal(host.query("CreditLedger", trader).path("row").path("allowance").asText("0"));
    }

    /** The generated Position object of this call: the balance is read from the host just before the scenario runs. */
    Object position(String account, String trader, BigDecimal balance) throws Exception {
        Object p = positions.computeIfAbsent(account, k -> {
            try { return value("Position", Map.of("account", account, "trader", trader, "balance", balance)); } catch (Exception e) { throw new IllegalStateException(e); }
        });
        set(p, "Balance", balance);
        return p;
    }

    /** Live book, derived from the host's typed state; each row carries what the web layer shows. */
    List<ObjectNode> book() throws IOException {
        List<ObjectNode> rows = new ArrayList<>();
        JsonNode row = host.query("MarketAccount", symbol).path("row");
        for (String side : List.of("bids", "asks")) {
            boolean buy = side.equals("bids");
            for (JsonNode level : row.path(side)) {
                BigDecimal price = new BigDecimal(level.path("price").asText());
                for (JsonNode item : level.path("items")) {
                    BigDecimal qty = new BigDecimal(item.path("qty").asText("0")).abs();
                    if (qty.signum() == 0) continue;
                    BigDecimal improvement = new BigDecimal(item.path("improvement").asText("0"));
                    ObjectNode o = MAPPER.createObjectNode();
                    o.put("orderid", item.path("orderId").asText()).put("seq", item.path("acceptNo").asLong())
                            .put("owner", item.path("pay").path("trader").asText()).put("side", buy ? "BUY" : "SELL")
                            .put("price", price.toPlainString()).put("remaining", qty.toPlainString())
                            .put("held", (buy ? qty.multiply(price).add(improvement) : qty).toPlainString());
                    rows.add(o);
                }
            }
        }
        rows.sort((a, b) -> Long.compare(a.path("seq").asLong(), b.path("seq").asLong()));
        return rows;
    }

    // ---- running the generated scenarios

    static Class<?> model(String type) throws ClassNotFoundException { return Class.forName(PKG + "model." + type); }
    static Object value(String name, Map<String, Object> fields) throws Exception { return MAPPER.convertValue(fields, model(name)); }
    static Object get(Object value, String property) throws Exception { return value.getClass().getMethod("get" + property).invoke(value); }
    static void set(Object value, String property, Object field) throws Exception {
        for (var method : value.getClass().getMethods())
            if (method.getName().equals("set" + property) && method.getParameterCount() == 1) { method.invoke(value, field); return; }
        throw new NoSuchMethodException(value.getClass().getName() + ".set" + property);
    }

    /** Runs one scenario; business rejections come back as the diagnostic, not as exceptions. */
    String execute(String service, Object... values) throws Exception {
        Object request = model(Character.toUpperCase(service.charAt(0)) + service.substring(1) + "Request").getDeclaredConstructor().newInstance();
        for (int i = 0; i < values.length; i += 2) {
            String p = values[i].toString();
            set(request, Character.toUpperCase(p.charAt(0)) + p.substring(1), values[i + 1]);
        }
        BusinessChecks.restoreScenarioResult(null);
        try {
            GeneratedServiceEntry.executeHttp(service, request);
        } catch (RuntimeException failure) {
            for (Throwable c = failure; c != null; c = c.getCause()) if (c instanceof BusinessTransactionRejection) return c.getMessage();
            Throwable root = failure;
            while (root.getCause() != null) root = root.getCause();
            if (String.valueOf(root.getMessage()).contains("QUANTUM_BOUND")) return "QUANTUM_BOUND_REJECTED";
            throw failure;
        }
        var check = BusinessChecks.scenarioResult();
        return check == null || check.passed() ? "" : check.code();
    }

    ScheduledServices.Scope schedules() throws Exception {
        var scope = ScheduledServices.open();
        @SuppressWarnings("unchecked")
        Class<Object> type = (Class<Object>) config.getClass();
        scope.bind(DOMAIN, GROUP, type, symbol, config);
        return scope;
    }

    static List<?> members(Object value, String property) throws Exception {
        return value != null && get(value, property) instanceof List<?> list ? list : List.of();
    }

    void trimClosed(String symbol, int keep) { }
    void trimJournals() { }

    static String plain(BigDecimal v) { return v.stripTrailingZeros().toPlainString(); }
    static BigDecimal num(JsonNode n, String f) { return new BigDecimal(n.path(f).asText("0")); }
}
