package demo.opexweb;

import static demo.opexweb.OpexEngine.MAPPER;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.math.BigDecimal;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/** Public OPEX desktop-exchange demo: static page plus a JSON API over the generated S++ exchange. Binds to loopback only. */
public final class OpexServer {
    static final int MAX_BODY = 2048, MAX_SESSIONS = 200;
    static final long IDLE_MS = TimeUnit.MINUTES.toMillis(30);
    static final Map<String, String> STATIC = Map.of("", "index.html", "index.html", "index.html", "app.js", "app.js", "style.css", "style.css");
    static final Map<String, String> TYPES = Map.of("html", "text/html; charset=utf-8", "js", "text/javascript; charset=utf-8", "css", "text/css; charset=utf-8");

    private final OpexEngine engine;
    private final Map<String, Exchange> sessions = new ConcurrentHashMap<>();
    private final Map<String, long[]> buckets = new ConcurrentHashMap<>();
    private final Map<String, long[]> created = new ConcurrentHashMap<>();
    private final SecureRandom random = new SecureRandom();
    private final String base;
    private final Object lock = new Object();
    private volatile long lastFullReset = System.currentTimeMillis();

    OpexServer(String base) throws Exception {
        this.base = base;
        this.engine = new OpexEngine();
    }

    public static void main(String[] args) throws Exception {
        int port = Integer.parseInt(System.getProperty("port", System.getenv().getOrDefault("PORT", "18102")));
        String base = System.getProperty("base", System.getenv().getOrDefault("DEMO_BASE", "/demo/exchange"));
        OpexServer s = new OpexServer(base);
        HttpServer http = HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(), port), 64);
        http.createContext("/", s::handle);
        http.setExecutor(Executors.newFixedThreadPool(8));
        var sweeper = Executors.newSingleThreadScheduledExecutor(r -> { Thread t = new Thread(r, "sweeper"); t.setDaemon(true); return t; });
        sweeper.scheduleAtFixedRate(s::sweep, 1, 1, TimeUnit.MINUTES);
        http.start();
        System.out.println("OPEX S++ exchange demo listening on 127.0.0.1:" + port + " base=" + base);
    }

    private void sweep() {
        long now = System.currentTimeMillis();
        try {
            synchronized (lock) {
                boolean full = now - lastFullReset > TimeUnit.HOURS.toMillis(6);
                for (var en : sessions.entrySet()) {
                    if (full || now - en.getValue().lastUsed > IDLE_MS) {
                        sessions.remove(en.getKey());
                        engine.purge(en.getKey());
                    }
                }
                if (full) lastFullReset = now;
                engine.trimJournals();
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        buckets.values().removeIf(b -> now - b[1] > 120_000);
        created.values().removeIf(b -> now - b[0] > 120_000);
    }

    private String clientIp(HttpExchange ex) {
        String fwd = ex.getRequestHeaders().getFirst("X-Forwarded-For");
        if (fwd != null && !fwd.isBlank()) { String[] p = fwd.split(","); return p[p.length - 1].trim(); }
        String real = ex.getRequestHeaders().getFirst("X-Real-IP");
        return real != null && !real.isBlank() ? real.trim() : ex.getRemoteAddress().getAddress().getHostAddress();
    }

    private boolean allow(String ip) {
        long now = System.currentTimeMillis();
        long[] b = buckets.computeIfAbsent(ip, k -> new long[] {30_000, now});
        synchronized (b) {
            b[0] = Math.min(30_000, b[0] + (now - b[1]) * 5);
            b[1] = now;
            if (b[0] < 1000) return false;
            b[0] -= 1000;
            return true;
        }
    }

    private boolean allowNewSession(String ip) {
        long now = System.currentTimeMillis();
        long[] w = created.computeIfAbsent(ip, k -> new long[] {now, 0});
        synchronized (w) {
            if (now - w[0] > 60_000) { w[0] = now; w[1] = 0; }
            return ++w[1] <= 6;
        }
    }

    private void handle(HttpExchange ex) throws IOException {
        try {
            String path = ex.getRequestURI().getPath();
            if (path.equals(base)) { ex.getResponseHeaders().set("Location", base + "/"); ex.sendResponseHeaders(301, -1); ex.close(); return; }
            if (path.startsWith(base + "/")) path = path.substring(base.length());
            if (path.startsWith("/")) path = path.substring(1);
            if (path.startsWith("api/")) { api(ex, path.substring(4)); return; }
            String file = STATIC.get(path);
            String method = ex.getRequestMethod();
            if (file == null || !(method.equals("GET") || method.equals("HEAD"))) { send(ex, 404, "text/plain; charset=utf-8", "Not found".getBytes(StandardCharsets.UTF_8)); return; }
            try (InputStream in = OpexServer.class.getResourceAsStream("/web/" + file)) {
                ex.getResponseHeaders().set("Cache-Control", "no-cache");
                send(ex, 200, TYPES.get(file.substring(file.lastIndexOf('.') + 1)), in.readAllBytes());
            }
        } catch (Exception e) {
            e.printStackTrace();
            send(ex, 500, "application/json", "{\"ok\":false,\"error\":\"internal error\"}".getBytes(StandardCharsets.UTF_8));
        }
    }

    private ObjectNode err(String m) { return MAPPER.createObjectNode().put("ok", false).put("error", m); }

    private static BigDecimal dec(JsonNode body, String f, BigDecimal max) {
        String t = body.path(f).asText("").trim();
        if (!t.matches("[0-9]{1,12}(\\.[0-9]{1,8})?")) throw new IllegalArgumentException("Invalid number in " + f);
        BigDecimal v = new BigDecimal(t);
        if (v.compareTo(max) > 0) throw new IllegalArgumentException(f + " is too large for the demo");
        return v;
    }

    private static String choice(JsonNode body, String f, List<String> allowed) {
        String v = body.path(f).asText("");
        if (!allowed.contains(v)) throw new IllegalArgumentException("Invalid " + f);
        return v;
    }

    private void api(HttpExchange ex, String name) throws Exception {
        String ip = clientIp(ex);
        if (!allow(ip)) { json(ex, 429, err("Rate limit exceeded; slow down.")); return; }
        String method = ex.getRequestMethod();
        if (name.equals("info") && method.equals("GET")) {
            ObjectNode r = MAPPER.createObjectNode().put("ok", true).put("pair", "BTC/USDT").put("priceTick", "0.01").put("quantityTick", "0.001");
            r.put("loadTest", !"off".equals(System.getenv("LOAD_TEST")));
            r.put("javaVersion", System.getProperty("java.version")).put("cores", Runtime.getRuntime().availableProcessors())
                    .put("os", System.getProperty("os.name") + " " + System.getProperty("os.arch"));
            r.put("limits", "5 requests/s per address; sessions expire after 30 min idle; data resets every 6 h");
            json(ex, 200, r);
            return;
        }
        if (name.equals("source") && method.equals("GET")) {
            ObjectNode r = MAPPER.createObjectNode().put("ok", true);
            for (String f : List.of("opex.spp", "opex.app", "opex.phy")) {
                try (InputStream in = OpexServer.class.getResourceAsStream("/spp/" + f)) {
                    String[] lines = new String(in.readAllBytes(), StandardCharsets.UTF_8).split("\n", -1);
                    StringBuilder sb = new StringBuilder();
                    for (int i = 0; i < lines.length; i++) sb.append(String.format("%4d  %s%n", i + 1, lines[i]));
                    r.putObject(f).put("text", sb.toString());
                }
            }
            json(ex, 200, r);
            return;
        }
        if (!method.equals("POST")) { json(ex, 405, err("method not allowed")); return; }
        JsonNode body = readBody(ex);
        if (body == null) { json(ex, 413, err("request body too large or invalid")); return; }
        if (name.equals("session")) {
            if (sessions.size() >= MAX_SESSIONS) { json(ex, 503, err("The demo is full; try again in a few minutes.")); return; }
            if (!allowNewSession(ip)) { json(ex, 429, err("Too many new sessions from this address.")); return; }
            byte[] raw = new byte[3];
            random.nextBytes(raw);
            String id = ("x" + HexFormat.of().formatHex(raw)).substring(0, 6);
            Exchange x = new Exchange(id);
            synchronized (lock) {
                if (sessions.containsKey(id)) { json(ex, 503, err("Try again.")); return; }
                x.setup(engine);
                sessions.put(id, x);
            }
            json(ex, 200, MAPPER.createObjectNode().put("ok", true).put("session", id));
            return;
        }
        Exchange x = sessions.get(String.valueOf(ex.getRequestHeaders().getFirst("X-Demo-Session")));
        if (x == null) { json(ex, 401, err("No session; reload the page.").put("code", "NO_SESSION")); return; }
        x.lastUsed = System.currentTimeMillis();
        if (++x.operations > 3000) { json(ex, 429, err("Operation limit for this session reached; reset it.")); return; }
        ObjectNode out;
        try {
            synchronized (lock) {
                out = switch (name) {
                    case "reset" -> { x.setup(engine); x.operations = 0; yield MAPPER.createObjectNode().put("ok", true).put("message", "Exchange reset."); }
                    case "state" -> stateOf(x);
                    case "order" -> order(x, body);
                    case "cancel" -> {
                        ObjectNode r = x.cancel(engine, choice(body, "trader", List.of("alice", "bob")), safeId(body.path("orderId").asText("")));
                        r.put("ok", true);
                        r.set("state", x.state(engine));
                        yield r;
                    }
                    case "funds" -> {
                        BigDecimal amt = dec(body, "amount", new BigDecimal("1000000"));
                        ObjectNode r = x.funds(engine, choice(body, "trader", List.of("alice", "bob")), choice(body, "asset", List.of("BTC", "USDT")),
                                OpexEngine.plain(amt), choice(body, "kind", List.of("deposit", "withdraw")).equals("deposit"));
                        r.put("ok", true);
                        r.set("state", x.state(engine));
                        yield r;
                    }
                    case "load" -> load(x, body);
                    default -> null;
                };
            }
            if (out == null) { json(ex, 404, err("unknown endpoint")); return; }
        } catch (IllegalArgumentException e) {
            json(ex, 400, err(e.getMessage()));
            return;
        }
        json(ex, 200, out);
    }

    private ObjectNode stateOf(Exchange x) throws Exception {
        ObjectNode r = MAPPER.createObjectNode().put("ok", true);
        r.set("state", x.state(engine));
        return r;
    }

    private static String safeId(String id) {
        if (!id.matches("[A-Za-z0-9_-]{1,40}")) throw new IllegalArgumentException("Invalid order id");
        return id;
    }

    private ObjectNode order(Exchange x, JsonNode body) throws Exception {
        String trader = choice(body, "trader", List.of("alice", "bob"));
        String side = choice(body, "side", List.of("BUY", "SELL"));
        String type = choice(body, "type", List.of("LIMIT", "MARKET"));
        String tif = type.equals("MARKET") ? "IOC" : choice(body, "tif", List.of("GTC", "IOC"));
        BigDecimal qty = dec(body, "quantity", new BigDecimal("1000"));
        if (x.liveCount(engine) >= Exchange.MAX_LIVE_ORDERS) return err("Your book is full (150 open orders); cancel some or reset.");
        BigDecimal price;
        String note = null;
        if (type.equals("MARKET")) {
            BigDecimal slip = dec(body, "protection", new BigDecimal("50")).movePointLeft(2);
            BigDecimal best = x.best(engine, side.equals("SELL"));
            if (best == null) return err("No resting orders on the other side; a market order has nothing to match.");
            price = Exchange.tick(side.equals("BUY") ? best.multiply(BigDecimal.ONE.add(slip)) : best.multiply(BigDecimal.ONE.subtract(slip)));
            note = "This S++ profile has no market-order type: the order is sent as an IOC limit order at the protection price " + OpexEngine.plain(price) + ".";
        } else {
            price = dec(body, "price", new BigDecimal("10000000"));
        }
        OpexEngine.Outcome o = x.place(engine, trader, side, price, qty, tif, false);
        ObjectNode r = x.outcome(o);
        r.put("ok", true);
        if (note != null) r.put("note", note);
        r.set("state", x.state(engine));
        return r;
    }

    /** Bounded local burst through the same generated scenario; reports what this machine measured. */
    private ObjectNode load(Exchange owner, JsonNode body) throws Exception {
        if ("off".equals(System.getenv("LOAD_TEST"))) return err("The load test is disabled on this instance.");
        int n = (int) dec(body, "orders", new BigDecimal(1000)).longValue();
        if (n < 100) throw new IllegalArgumentException("Use at least 100 orders");
        long now = System.currentTimeMillis();
        if (now - owner.lastLoad < 30_000) return err("One load test per 30 seconds per session.");
        owner.lastLoad = now;
        Exchange x = new Exchange(owner.sid + "Z");
        x.setup(engine);
        for (String t : List.of("alice", "bob")) {
            x.funds(engine, t, "BTC", "100000", true);
            x.funds(engine, t, "USDT", "1000000000", true);
        }
        Random rnd = new Random(42);
        int warm = 100;
        long[] nanos = new long[n];
        int accepted = 0, rejected = 0, done = 0;
        long tradesBefore = 0;
        long budgetEnd = System.nanoTime() + TimeUnit.SECONDS.toNanos(12);
        long start = 0;
        for (int i = 0; i < warm + n; i++) {
            if (i == warm) { start = System.nanoTime(); tradesBefore = x.tradeCount; }
            if (i >= warm && System.nanoTime() > budgetEnd) break;
            String t = (i % 2 == 0) ? "alice" : "bob";
            String side = rnd.nextBoolean() ? "BUY" : "SELL";
            BigDecimal px = new BigDecimal("50000").add(BigDecimal.valueOf(rnd.nextInt(6001) - 3000, 2));
            BigDecimal q = BigDecimal.valueOf(1 + rnd.nextInt(200), 3);
            long t0 = System.nanoTime();
            var o = x.place(engine, t, side, px, q, rnd.nextInt(5) == 0 ? "IOC" : "GTC", false);
            long dt = System.nanoTime() - t0;
            if (i >= warm) {
                nanos[done++] = dt;
                if (o.accepted()) accepted++; else rejected++;
            }
        }
        long elapsed = System.nanoTime() - start;
        long trades = x.tradeCount - tradesBefore;
        long[] sorted = java.util.Arrays.copyOf(nanos, done);
        java.util.Arrays.sort(sorted);
        engine.purge(x.sid);
        engine.trimJournals();
        ObjectNode r = MAPPER.createObjectNode().put("ok", true);
        ObjectNode m = r.putObject("load");
        m.put("orders", done).put("accepted", accepted).put("rejected", rejected).put("trades", trades)
                .put("seconds", Math.round(elapsed / 1e7) / 100.0).put("ordersPerSecond", Math.round(done / (elapsed / 1e9)))
                .put("p50ms", Math.round(sorted[done / 2] / 1e4) / 100.0).put("p99ms", Math.round(sorted[Math.min(done - 1, (int) (done * 0.99))] / 1e4) / 100.0)
                .put("warmupOrders", warm).put("cores", Runtime.getRuntime().availableProcessors())
                .put("java", System.getProperty("java.version")).put("os", System.getProperty("os.name") + " " + System.getProperty("os.arch"));
        m.put("note", "Sequential single-thread burst of random limit orders through the generated placeLimitOrder scenario, "
                + "including validation, fee calculation, matching and the quantum transfers, on an embedded H2 database in this JVM, "
                + "on the maker's Mac mini shared with other demos. It is not a throughput claim for the platform.");
        return r;
    }

    private JsonNode readBody(HttpExchange ex) throws IOException {
        ByteArrayOutputStream buf = new ByteArrayOutputStream();
        try (InputStream in = ex.getRequestBody()) {
            byte[] chunk = new byte[1024];
            for (int n; (n = in.read(chunk)) > 0; ) {
                buf.write(chunk, 0, n);
                if (buf.size() > MAX_BODY) return null;
            }
        }
        if (buf.size() == 0) return MAPPER.createObjectNode();
        try {
            JsonNode n = MAPPER.readTree(buf.toByteArray());
            if (n == null || !n.isObject()) return null;
            var f = n.fields();
            while (f.hasNext()) { var e = f.next(); if (!e.getValue().isValueNode() || e.getValue().asText().length() > 60) return null; }
            return n;
        } catch (Exception e) {
            return null;
        }
    }

    private void json(HttpExchange ex, int status, JsonNode body) throws IOException {
        send(ex, status, "application/json; charset=utf-8", MAPPER.writeValueAsBytes(body));
    }

    private void send(HttpExchange ex, int status, String type, byte[] body) throws IOException {
        var h = ex.getResponseHeaders();
        h.set("Content-Type", type);
        h.set("X-Content-Type-Options", "nosniff");
        h.set("Referrer-Policy", "no-referrer");
        h.set("Content-Security-Policy", "default-src 'self'; frame-ancestors 'self'; base-uri 'none'; form-action 'none'");
        if (type.startsWith("application/json")) h.set("Cache-Control", "no-store");
        boolean head = ex.getRequestMethod().equals("HEAD");
        ex.sendResponseHeaders(status, head ? -1 : body.length);
        if (!head) try (var out = ex.getResponseBody()) { out.write(body); }
        ex.close();
    }
}
