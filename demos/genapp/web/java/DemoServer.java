package demo.genapp;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.HexFormat;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/** Public GENAPP demo: static front end plus a small JSON API over the generated S++ scenarios. Binds to loopback only. */
public final class DemoServer {
    static final int MAX_BODY = 4096, MAX_FIELD = 200, MAX_SESSIONS = 300;
    static final long IDLE_MS = TimeUnit.MINUTES.toMillis(30), FULL_RESET_HOURS = 6;
    static final Map<String, String> STATIC = Map.of(
            "", "index.html", "index.html", "index.html", "app.js", "app.js", "style.css", "style.css");
    static final Map<String, String> TYPES = Map.of("html", "text/html; charset=utf-8", "js", "text/javascript; charset=utf-8",
            "css", "text/css; charset=utf-8");

    private final Ops ops;
    private final Sources sources;
    private final Map<String, Session> sessions = new ConcurrentHashMap<>();
    private final Map<String, long[]> buckets = new ConcurrentHashMap<>();   // ip -> {tokens*1000, lastNanosMs}
    private final Map<String, long[]> created = new ConcurrentHashMap<>();   // ip -> {windowStart, count}
    private final SecureRandom random = new SecureRandom();
    private final String base;
    private final Object lock = new Object();
    private volatile long lastFullReset = System.currentTimeMillis();

    DemoServer(String base) throws Exception {
        this.base = base;
        this.ops = new Ops();
        this.sources = new Sources();
    }

    public static void main(String[] args) throws Exception {
        int port = Integer.parseInt(System.getProperty("port", System.getenv().getOrDefault("PORT", "18103")));
        String base = System.getProperty("base", System.getenv().getOrDefault("DEMO_BASE", "/demo/genapp"));
        DemoServer demo = new DemoServer(base);
        HttpServer http = HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(), port), 64);
        http.createContext("/", demo::handle);
        http.setExecutor(Executors.newFixedThreadPool(8));
        ScheduledExecutorService sweeper = Executors.newSingleThreadScheduledExecutor(r -> { Thread t = new Thread(r, "sweeper"); t.setDaemon(true); return t; });
        sweeper.scheduleAtFixedRate(demo::sweep, 1, 1, TimeUnit.MINUTES);
        http.start();
        System.out.println("GENAPP S++ demo listening on 127.0.0.1:" + http.getAddress().getPort() + " base=" + base);
    }

    private void sweep() {
        long now = System.currentTimeMillis();
        boolean all = now - lastFullReset > TimeUnit.HOURS.toMillis(FULL_RESET_HOURS);
        if (all) lastFullReset = now;
        for (var e : sessions.entrySet()) {
            if (all || now - e.getValue().lastUsed > IDLE_MS) {
                sessions.remove(e.getKey());
                synchronized (lock) { close(e.getValue()); }
            }
        }
        buckets.values().removeIf(b -> now - b[1] > 120_000);
        created.values().removeIf(b -> now - b[0] > 120_000);
    }

    private static void close(Session s) {
        if (s.db == null) return;
        try (var st = s.db.createStatement()) { st.execute("SHUTDOWN"); } catch (Exception ignored) { }
        try { s.db.close(); } catch (Exception ignored) { }
        s.db = null;
    }

    private String clientIp(HttpExchange ex) {
        String fwd = ex.getRequestHeaders().getFirst("X-Forwarded-For");
        if (fwd != null && !fwd.isBlank()) { String[] p = fwd.split(","); return p[p.length - 1].trim(); }
        String real = ex.getRequestHeaders().getFirst("X-Real-IP");
        return real != null && !real.isBlank() ? real.trim() : ex.getRemoteAddress().getAddress().getHostAddress();
    }

    /** Token bucket: 30 requests burst, 5 per second sustained, per client address. */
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
            if (path.equals(base)) { redirect(ex, base + "/"); return; }
            if (path.startsWith(base + "/")) path = path.substring(base.length());
            if (path.startsWith("/")) path = path.substring(1);
            if (path.startsWith("api/")) { api(ex, path.substring(4)); return; }
            String file = STATIC.get(path);
            String method = ex.getRequestMethod();
            if (file == null || !(method.equals("GET") || method.equals("HEAD"))) { send(ex, 404, "text/plain; charset=utf-8", "Not found"); return; }
            try (InputStream in = DemoServer.class.getResourceAsStream("/web/" + file)) {
                byte[] body = in.readAllBytes();
                ex.getResponseHeaders().set("Cache-Control", "no-cache");
                send(ex, 200, TYPES.get(file.substring(file.lastIndexOf('.') + 1)), body);
            }
        } catch (Exception e) {
            e.printStackTrace();
            send(ex, 500, "application/json", "{\"ok\":false,\"error\":\"internal error\"}");
        }
    }

    private void redirect(HttpExchange ex, String to) throws IOException {
        ex.getResponseHeaders().set("Location", to);
        ex.sendResponseHeaders(301, -1);
        ex.close();
    }

    private ObjectNode err(String message) { return Engine.MAPPER.createObjectNode().put("ok", false).put("error", message); }

    private void newDatabase(Session s) throws Exception {
        if (s.db != null) {
            try (var st = s.db.createStatement()) { st.execute("SHUTDOWN"); } catch (Exception ignored) { }
            try { s.db.close(); } catch (Exception ignored) { }
        }
        s.db = pilot.spp.DemoBridge.newDatabase("s" + s.id);
        ops.seed(s.db);
    }

    private void api(HttpExchange ex, String name) throws Exception {
        String ip = clientIp(ex);
        if (!allow(ip)) { json(ex, 429, err("Rate limit exceeded; slow down.")); return; }
        String method = ex.getRequestMethod();
        if (name.equals("info") && method.equals("GET")) {
            ObjectNode r = Engine.MAPPER.createObjectNode();
            r.put("ok", true).put("limits", "30 requests burst, 5/s; sessions expire after 30 min idle; data resets every 6 h");
            r.put("upstreamPin", Sources.PIN);
            r.set("forms", ops.formsJson());
            r.set("summary", sources.summary());
            ObjectNode chains = r.putObject("chains");
            Sources.CHAINS.forEach((k, v) -> { var a = chains.putArray(k); v.forEach(a::add); });
            ObjectNode programs = r.putObject("programs");
            Sources.TITLES.forEach(programs::put);
            json(ex, 200, r);
            return;
        }
        if (name.startsWith("source/") && method.equals("GET")) {
            ObjectNode r = sources.describe(name.substring(7));
            json(ex, r == null ? 404 : 200, r == null ? err("unknown program") : r);
            return;
        }
        if (!method.equals("POST")) { json(ex, 405, err("method not allowed")); return; }
        JsonNode body = readBody(ex);
        if (body == null) { json(ex, 413, err("request body too large or invalid")); return; }
        if (name.equals("session")) {
            if (sessions.size() >= MAX_SESSIONS) { json(ex, 503, err("The demo is full; try again in a few minutes.")); return; }
            if (!allowNewSession(ip)) { json(ex, 429, err("Too many new sessions from this address.")); return; }
            byte[] raw = new byte[16];
            random.nextBytes(raw);
            String id = HexFormat.of().formatHex(raw);
            Session s = new Session(id);
            synchronized (lock) { newDatabase(s); }
            sessions.put(id, s);
            json(ex, 200, Engine.MAPPER.createObjectNode().put("ok", true).put("session", id));
            return;
        }
        Session s = sessions.get(String.valueOf(ex.getRequestHeaders().getFirst("X-Demo-Session")));
        if (s == null) { json(ex, 401, err("No session; reload the page.").put("code", "NO_SESSION")); return; }
        s.lastUsed = System.currentTimeMillis();
        if (++s.operations > 2000) { json(ex, 429, err("Operation limit for this session reached; reset the session.")); return; }
        if (name.equals("reset")) {
            synchronized (lock) { newDatabase(s); s.operations = 0; }
            json(ex, 200, Engine.MAPPER.createObjectNode().put("ok", true).put("message", "Your sandbox was reset to the seed data."));
            return;
        }
        if (name.equals("state")) {
            ObjectNode r = Engine.MAPPER.createObjectNode().put("ok", true);
            synchronized (lock) { r.set("tables", Ops.tablesJson(Ops.snapshot(s.db))); }
            json(ex, 200, r);
            return;
        }
        if (!name.equals("op")) { json(ex, 404, err("unknown endpoint")); return; }
        String kind = body.path("kind").asText(""), action = body.path("action").asText("");
        JsonNode fieldsIn = body.path("fields");
        if (!Ops.PROGRAMS.containsKey(kind) || !Ops.OPTIONS.containsKey(action) || !fieldsIn.isObject()) { json(ex, 400, err("unknown operation")); return; }
        var fields = fieldsIn.fields();
        while (fields.hasNext()) {
            var f = fields.next();
            if (!f.getValue().isValueNode() || f.getKey().length() > 40 || f.getValue().asText().length() > MAX_FIELD) {
                json(ex, 400, err("Invalid or oversized field " + f.getKey()));
                return;
            }
        }
        ObjectNode out;
        synchronized (lock) {
            try {
                var before = Ops.snapshot(s.db);
                try {
                    ObjectNode result = ops.run(s.db, kind, action, fieldsIn);
                    out = Engine.MAPPER.createObjectNode();
                    out.put("ok", true);
                    out.set("result", result);
                    out.set("input", fieldsIn);
                    out.set("changes", Ops.diff(before, Ops.snapshot(s.db)));
                } catch (IllegalArgumentException e) {
                    s.db.rollback();
                    out = err(e.getMessage());
                }
            } catch (Exception e) {
                e.printStackTrace();
                try { s.db.rollback(); } catch (Exception ignored) { }
                out = err("The operation failed: " + e.getClass().getSimpleName());
            }
        }
        json(ex, 200, out);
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
        if (buf.size() == 0) return Engine.MAPPER.createObjectNode();
        try {
            JsonNode n = Engine.MAPPER.readTree(buf.toByteArray());
            return n != null && n.isObject() ? n : null;
        } catch (Exception e) {
            return null;
        }
    }

    private void json(HttpExchange ex, int status, JsonNode body) throws IOException {
        send(ex, status, "application/json; charset=utf-8", Engine.MAPPER.writeValueAsBytes(body));
    }

    private void send(HttpExchange ex, int status, String type, String body) throws IOException {
        send(ex, status, type, body.getBytes(StandardCharsets.UTF_8));
    }

    private void send(HttpExchange ex, int status, String type, byte[] body) throws IOException {
        var h = ex.getResponseHeaders();
        h.set("Content-Type", type);
        h.set("X-Content-Type-Options", "nosniff");
        h.set("Referrer-Policy", "no-referrer");
        h.set("Content-Security-Policy", "default-src 'self'; frame-ancestors 'self'; base-uri 'none'; form-action 'none'");
        if (type.startsWith("application/json")) h.set("Cache-Control", "no-store");
        ex.sendResponseHeaders(status, ex.getRequestMethod().equals("HEAD") ? -1 : body.length);
        if (!ex.getRequestMethod().equals("HEAD")) try (var out = ex.getResponseBody()) { out.write(body); }
        ex.close();
    }
}
