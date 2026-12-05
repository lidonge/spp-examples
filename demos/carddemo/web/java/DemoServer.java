package demo.carddemo;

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

/** Public CardDemo demo: static front end plus a small JSON API over the generated S++ scenarios. Binds to loopback only. */
public final class DemoServer {
    static final int MAX_BODY = 4096, MAX_FIELD = 200, MAX_SESSIONS = 300;
    static final long IDLE_MS = TimeUnit.MINUTES.toMillis(30), FULL_RESET_HOURS = 6;
    static final Map<String, String> STATIC = Map.of(
            "", "index.html", "index.html", "index.html", "app.js", "app.js", "style.css", "style.css");
    static final Map<String, String> TYPES = Map.of("html", "text/html; charset=utf-8", "js", "text/javascript; charset=utf-8",
            "css", "text/css; charset=utf-8");

    private final Engine engine = new Engine();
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
        this.ops = new Ops(engine);
        this.sources = new Sources();
    }

    public static void main(String[] args) throws Exception {
        int port = Integer.parseInt(System.getProperty("port", System.getenv().getOrDefault("PORT", "18101")));
        String base = System.getProperty("base", System.getenv().getOrDefault("DEMO_BASE", "/demo/carddemo"));
        DemoServer demo = new DemoServer(base);
        HttpServer http = HttpServer.create(new InetSocketAddress(InetAddress.getLoopbackAddress(), port), 64);
        http.createContext("/", demo::handle);
        http.setExecutor(Executors.newFixedThreadPool(8));
        ScheduledExecutorService sweeper = Executors.newSingleThreadScheduledExecutor(r -> { Thread t = new Thread(r, "sweeper"); t.setDaemon(true); return t; });
        sweeper.scheduleAtFixedRate(demo::sweep, 1, 1, TimeUnit.MINUTES);
        http.start();
        System.out.println("CardDemo S++ demo listening on 127.0.0.1:" + http.getAddress().getPort() + " base=" + base);
    }

    private void sweep() {
        long now = System.currentTimeMillis();
        if (now - lastFullReset > TimeUnit.HOURS.toMillis(FULL_RESET_HOURS)) { sessions.clear(); lastFullReset = now; }
        sessions.values().removeIf(s -> now - s.lastUsed > IDLE_MS);
        buckets.values().removeIf(b -> now - b[1] > 120_000);
        created.values().removeIf(b -> now - b[0] > 120_000);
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

    private void api(HttpExchange ex, String name) throws Exception {
        String ip = clientIp(ex);
        if (!allow(ip)) { json(ex, 429, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "Rate limit exceeded; slow down.")); return; }
        String method = ex.getRequestMethod();
        if (name.equals("info") && method.equals("GET")) {
            ObjectNode r = Engine.MAPPER.createObjectNode();
            r.put("ok", true).put("limits", "30 requests burst, 5/s; sessions expire after 30 min idle; data resets every 6 h");
            r.put("upstreamPin", Sources.PIN);
            var users = r.putArray("demoUsers");
            users.addObject().put("user", "USER0001").put("password", "PASSWORD").put("role", "regular user");
            users.addObject().put("user", "ADMIN001").put("password", "PASSWORD").put("role", "administrator");
            var list = r.putArray("operations");
            Sources.OPS.forEach((k, v) -> list.addObject().put("id", k).put("title", v.title()));
            json(ex, 200, r);
            return;
        }
        if (name.startsWith("source/") && method.equals("GET")) {
            ObjectNode r = sources.describe(name.substring(7));
            if (r == null) json(ex, 404, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "unknown operation"));
            else json(ex, 200, r);
            return;
        }
        if (name.startsWith("listing/") && (method.equals("GET") || method.equals("HEAD"))) {
            byte[] page = sources.listing(name.substring(8));
            if (page == null) send(ex, 404, "text/plain; charset=utf-8", "Not found");
            else send(ex, 200, TYPES.get("html"), page);
            return;
        }
        if (!method.equals("POST")) { json(ex, 405, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "method not allowed")); return; }
        JsonNode body = readBody(ex);
        if (body == null) { json(ex, 413, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "request body too large or invalid")); return; }
        if (name.equals("session")) {
            if (sessions.size() >= MAX_SESSIONS) { json(ex, 503, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "The demo is full; try again in a few minutes.")); return; }
            if (!allowNewSession(ip)) { json(ex, 429, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "Too many new sessions from this address.")); return; }
            byte[] raw = new byte[16];
            random.nextBytes(raw);
            String id = HexFormat.of().formatHex(raw);
            sessions.put(id, new Session(id));
            json(ex, 200, Engine.MAPPER.createObjectNode().put("ok", true).put("session", id));
            return;
        }
        Session s = sessions.get(String.valueOf(ex.getRequestHeaders().getFirst("X-Demo-Session")));
        if (s == null) { json(ex, 401, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "No session; reload the page.").put("code", "NO_SESSION")); return; }
        s.lastUsed = System.currentTimeMillis();
        if (++s.operations > 2000) { json(ex, 429, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "Operation limit for this session reached; reset the session.")); return; }
        if (name.equals("reset")) {
            synchronized (lock) { s.data.reset(); s.user = null; s.userType = null; s.operations = 0; }
            json(ex, 200, Engine.MAPPER.createObjectNode().put("ok", true).put("message", "Your sandbox was reset to the seed data."));
            return;
        }
        if (name.equals("state")) {
            ObjectNode r = Engine.MAPPER.createObjectNode().put("ok", true);
            synchronized (lock) {
                r.put("user", s.user);
                ObjectNode t = r.putObject("tables");
                s.data.tables.forEach((k, v) -> { var arr = t.putArray(k); v.forEach(row -> arr.add(Data.trimmed(row))); });
            }
            json(ex, 200, r);
            return;
        }
        if (!name.startsWith("op/")) { json(ex, 404, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "unknown endpoint")); return; }
        String op = name.substring(3);
        if (!Sources.OPS.containsKey(op)) { json(ex, 404, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "unknown operation")); return; }
        if (!op.equals("signon") && s.user == null) { json(ex, 403, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "Sign on first.")); return; }
        var fields = body.fields();
        while (fields.hasNext()) {
            var f = fields.next();
            if (!f.getValue().isValueNode() || f.getKey().length() > 40 || f.getValue().asText().length() > MAX_FIELD) {
                json(ex, 400, Engine.MAPPER.createObjectNode().put("ok", false).put("error", "Invalid or oversized field " + f.getKey()));
                return;
            }
        }
        ObjectNode out;
        synchronized (lock) {
            engine.trace.clear();
            var before = s.data.snapshot();
            try {
                ObjectNode result = switch (op) {
                    case "signon" -> ops.signOn(s.data, body, s);
                    case "account" -> ops.accountView(s.data, body);
                    case "cardlist" -> ops.cardList(s.data, body);
                    case "cardview" -> ops.cardView(s.data, body);
                    case "cardupdate" -> ops.cardUpdate(s.data, body);
                    case "txnlist" -> ops.txnList(s.data, body);
                    case "txnview" -> ops.txnView(s.data, body);
                    case "txnadd" -> ops.txnAdd(s.data, body);
                    case "billpay" -> ops.billPay(s.data, body);
                    default -> ops.typeBrowse(s.data, body);
                };
                out = Engine.MAPPER.createObjectNode();
                out.put("ok", true).put("user", s.user);
                out.set("result", result);
                out.set("input", body);
                out.set("calls", Engine.MAPPER.valueToTree(engine.trace));
                out.set("changes", Data.diff(before, s.data.snapshot()));
            } catch (Exception e) {
                e.printStackTrace();
                out = Engine.MAPPER.createObjectNode().put("ok", false).put("error", "The operation failed: " + e.getClass().getSimpleName());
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
