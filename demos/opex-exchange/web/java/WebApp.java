package demo.opexweb;

import static demo.opexweb.OpexEngine.MAPPER;
import static demo.opexweb.OpexEngine.plain;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.nimbusds.jwt.JWTClaimsSet;
import com.sun.net.httpserver.HttpExchange;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.math.BigDecimal;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.sql.ResultSet;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import com.nimbusds.jwt.JWTClaimsSet;

/**
 * Adapter between the official OPEX web client (opexdev/web-app) and the generated S++ exchange.
 *
 * <p>Everything here is protocol work: it parses the Binance-compatible HTTP calls the web client makes, calls the generated
 * {@code placeLimitOrder} / {@code cancelOrder} scenarios, and formats stored rows (orders, balances, fills) in the JSON the
 * client expects. Admission rules, matching, fees and balance movements all stay in S++. The sign-in is a DEMO SHIM: two
 * preset users and a standard HS256 JWT (Nimbus JOSE) that carries the claims the client reads; there is no identity service.
 */
final class WebApp {
    static final String REALM = "/auth/realms/opex";
    static final List<String> PREFIXES = List.of("api/", "auth/", "config/", "binance/", "sapi/", "wallet/", "market/", "storage/", "captcha/", "ipg/", "platform/");
    static final Map<String, Long> INTERVALS = Map.ofEntries(Map.entry("1m", 60_000L), Map.entry("3m", 180_000L), Map.entry("5m", 300_000L),
            Map.entry("15m", 900_000L), Map.entry("30m", 1_800_000L), Map.entry("1h", 3_600_000L), Map.entry("2h", 7_200_000L),
            Map.entry("4h", 14_400_000L), Map.entry("6h", 21_600_000L), Map.entry("8h", 28_800_000L), Map.entry("12h", 43_200_000L),
            Map.entry("24h", 86_400_000L), Map.entry("1d", 86_400_000L), Map.entry("3d", 259_200_000L), Map.entry("7d", 604_800_000L),
            Map.entry("1w", 604_800_000L), Map.entry("1M", 2_592_000_000L), Map.entry("3M", 7_776_000_000L), Map.entry("1y", 31_536_000_000L));
    static final String SYMBOL = "CREDIT_JOY";
    static final List<String> ASSETS = List.of("CREDIT", "CONV", "JOY");
    static final int MAX_USERS = Integer.parseInt(System.getenv().getOrDefault("MAX_USERS", "10000"));

    private final OpexServer server;
    private final OpexEngine engine;
    private final Identity identity;
    private final Identity.Demo demo; // non-null only in demo identity mode
    private final Identity.PlatformSso sso; // non-null only in platform identity mode
    private final String platformKey = System.getenv("PLATFORM_API_KEY");
    private final String issuer;
    /** The one shared public market (CREDIT/JOY) that every signed-in user trades in. */
    final Exchange lobby;
    final MarketMaker marketMaker;

    /** Thrown for a Binance-style error response. */
    static final class ApiError extends RuntimeException {
        final int status, code;
        String diag;
        ApiError(int status, int code, String msg) { super(msg); this.status = status; this.code = code; }
    }

    WebApp(OpexServer server, OpexEngine engine, String base) throws Exception {
        this.server = server;
        this.engine = engine;
        this.issuer = base + REALM;
        this.identity = Identity.fromEnvironment(issuer);
        this.demo = identity instanceof Identity.Demo d ? d : null;
        this.sso = identity instanceof Identity.PlatformSso p ? p : null;
        this.lobby = new Exchange("w");
        synchronized (server.lock) {
            lobby.setup(engine);
            marketMaker = new MarketMaker(lobby, engine, server.lock, MarketMaker.Config.fromEnvironment());
            if (lobby.fresh) lobby.fundMarketMaker(engine, marketMaker.config().startCredit().toPlainString(), marketMaker.config().startJoy().toPlainString());
        }
        marketMaker.refreshSafely();
        marketMaker.start();
    }

    /** True in platform identity mode: the site then serves the sign-in hand-off page {@code /sso}. */
    boolean platformMode() { return sso != null; }

    static boolean owns(String path) {
        for (String p : PREFIXES) if (path.startsWith(p)) return true;
        return false;
    }

    static byte[] randomBytes(int n) { byte[] b = new byte[n]; new SecureRandom().nextBytes(b); return b; }

    // ---------------------------------------------------------------- request plumbing

    private static Map<String, String> query(HttpExchange ex) {
        Map<String, String> m = new HashMap<>();
        String q = ex.getRequestURI().getRawQuery();
        if (q != null) formInto(q, m);
        return m;
    }

    private static void formInto(String s, Map<String, String> m) {
        for (String kv : s.split("&")) {
            if (kv.isEmpty()) continue;
            int i = kv.indexOf('=');
            String k = URLDecoder.decode(i < 0 ? kv : kv.substring(0, i), StandardCharsets.UTF_8);
            String v = i < 0 ? "" : URLDecoder.decode(kv.substring(i + 1), StandardCharsets.UTF_8);
            m.put(k, v);
        }
    }

    private static byte[] rawBody(HttpExchange ex) throws IOException {
        ByteArrayOutputStream buf = new ByteArrayOutputStream();
        try (InputStream in = ex.getRequestBody()) {
            byte[] chunk = new byte[1024];
            for (int n; (n = in.read(chunk)) > 0; ) {
                buf.write(chunk, 0, n);
                if (buf.size() > 8192) throw new ApiError(413, -1000, "request body too large");
            }
        }
        return buf.toByteArray();
    }

    private ObjectNode obj() { return MAPPER.createObjectNode(); }

    /** Entry point; the caller has already applied the per-address rate limit. */
    void handle(HttpExchange ex, String path) throws Exception {
        String method = ex.getRequestMethod();
        try {
            Map<String, String> p = query(ex);
            byte[] body = method.equals("POST") || method.equals("PUT") || method.equals("DELETE") ? rawBody(ex) : new byte[0];
            if (body.length > 0 && String.valueOf(ex.getRequestHeaders().getFirst("Content-Type")).startsWith("application/x-www-form-urlencoded"))
                formInto(new String(body, StandardCharsets.UTF_8), p);
            JsonNode out = route(ex, method, path, p, body);
            server.json(ex, 200, out);
        } catch (ApiError e) {
            ObjectNode err = obj();
            if (e.code != 0) err.put("code", e.code);
            err.put("msg", e.getMessage()).put("message", e.getMessage());
            if (e.diag != null) err.put("diagnostic", e.diag);
            server.json(ex, e.status, err);
        } catch (IllegalArgumentException e) {
            server.json(ex, 400, obj().put("code", -1100).put("msg", e.getMessage()).put("message", e.getMessage()));
        }
    }

    private static ApiError unavailable() { return new ApiError(404, 0, "Not available in the demo"); }

    private JsonNode route(HttpExchange ex, String method, String path, Map<String, String> p, byte[] body) throws Exception {
        if (path.startsWith("platform/v1/")) return platform(ex, method, path.substring("platform/v1/".length()), body);
        // ---- identity: the demo shim issues tokens; in platform mode the platform does and these calls are not offered
        if (path.equals("auth/realms/opex/protocol/openid-connect/token") && method.equals("POST")) return token(p);
        if (path.equals("auth/realms/opex/user-management/user/logout") && method.equals("POST")) return obj();
        if (path.equals("auth/realms/opex/user-management/user") && method.equals("POST"))
            throw new ApiError(501, 0, "Registration is on the website. In this demo sign in with the website account (or alice@demo.local / password demo in demo mode).");
        if (path.equals("auth/realms/opex/.well-known/openid-configuration")) return obj().put("issuer", issuer).put("token_endpoint", issuer + "/protocol/openid-connect/token");
        if (path.equals("config/web/v1") && method.equals("GET")) return webConfig();

        // ---- public market data (open to everyone; a token, when sent, must be valid so the client can refresh it)
        Exchange x = lobby;
        String bearer = bearer(ex);
        Identity.User user = bearer == null ? null : identity.authenticate(bearer);
        if (bearer != null && user == null) throw new ApiError(401, -2015, "Token expired or invalid");
        if (method.equals("GET")) {
            switch (path) {
                case "api/v3/exchangeInfo": return exchangeInfo();
                case "api/v3/ticker/price": return lastPrices(x);
                case "api/v3/depth": return depth(x, p);
                case "api/v3/trades": return recentTrades(x, p);
                case "api/v3/klines", "binance/api/v3/klines": return klines(x, p);
                case "binance/api/v1/exchangeInfo": return exchangeInfo();
                case "api/v3/currencyInfo/quotes": return MAPPER.createArrayNode().add("JOY");
                case "api/v3/currencyInfo": return MAPPER.createArrayNode();
                case "api/v1/landing/marketStats": return marketStats(x);
                case "api/v1/landing/exchangeInfo": return landingInfo(x);
                case "api/v1/landing/globalPrices": return obj().put("irtUSDPrice", 1).set("globalPrices", MAPPER.createArrayNode());
                default: break;
            }
            if (path.startsWith("api/v3/ticker/")) return tickers(x, path.substring("api/v3/ticker/".length()), p);
        }
        if (path.equals("market/v1/chart/spark-line") && method.equals("POST")) return MAPPER.createArrayNode();

        // ---- everything below needs a signed-in user
        if (user == null) throw new ApiError(401, -2015, "Sign in");
        String trader = enroll(user);
        switch (method + " " + path) {
            case "POST api/v3/order": return newOrder(x, trader, p);
            case "DELETE api/v3/order": return cancelOrder(x, trader, p);
            case "GET api/v3/openOrders": return orders(x, trader, p, true);
            case "GET api/v3/allOrders": return orders(x, trader, p, false);
            case "GET api/v3/myTrades": return myTrades(x, trader, p);
            case "GET api/v3/account": return account(x, trader);
            case "GET api/v1/asset/getUserAsset": return userAssets(x, trader);
            case "GET api/v1/asset/estimatedValue": return estimatedValue(x, trader, p);
            case "GET api/v1/asset/tradeFee": return tradeFee(x, trader);
            case "GET config/user/v1": return obj().put("theme", "DARK").put("language", "en").set("favoritePairs", MAPPER.createArrayNode());
            case "POST config/user/v1": return obj();
            case "GET auth/realms/opex/user-profile/kyc/status": return obj().put("status", "NOT_REQUIRED");
            case "GET auth/realms/opex/user-profile": return profile(user);
            case "GET api/v1/api-key", "GET auth/realms/opex/user-management/user/sessions", "GET sapi/v1/capital/deposit/hisrec",
                 "GET sapi/v1/capital/withdraw/history", "POST wallet/v2/transaction", "POST wallet/v1/deposit/history",
                 "POST wallet/withdraw/history", "GET ipg/v1/invoice", "GET ipg/v1/invoice/open":
                return MAPPER.createArrayNode();
            default: break;
        }
        if (method.equals("POST") && path.startsWith("market/v1/user/tx/")) return MAPPER.createArrayNode();
        if (path.equals("auth/realms/opex/user-management/user/security/check")) return obj().put("otp", false);
        if (path.equals("auth/realms/opex/user-management/user/security/otp") && method.equals("GET")) return obj().put("otp", false);
        throw unavailable();
    }

    private ObjectNode webConfig() {
        ObjectNode r = obj();
        r.put("logoUrl", "").put("title", "S++ exchange (OPEX web client)").put("description", "OPEX web client on an S++ exchange engine")
                .put("defaultLanguage", "en").put("language", "en").put("defaultTheme", "DARK").put("supportEmail", "support@servpp.top")
                .put("baseCurrency", "JOY").put("dateType", "Hijri");
        r.putArray("supportedLanguages").add("en");
        return r;
    }

    // ---------------------------------------------------------------- identity glue

    /** The trader name for an identity provider subject: a short stable hash, so it fits the S++ account key sizes. */
    static String traderName(String subject) {
        try {
            byte[] h = java.security.MessageDigest.getInstance("SHA-256").digest(subject.getBytes(StandardCharsets.UTF_8));
            return "u" + HexFormat.of().formatHex(h).substring(0, 10);
        } catch (java.security.NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    /**
     * First sight of a user: open the three accounts and apply the one-time JOY grant. The grant is an S++ scenario with a per-user
     * reference, so repeating it is a no-op decided by S++ (CR002), not by this code.
     */
    private String enroll(Identity.User user) throws Exception {
        String t = traderName(user.subject());
        if (lobby.users.contains(t)) return t;
        synchronized (server.lock) { enrollLocked(t); }
        return t;
    }

    /** Caller holds the lock. The cap bounds the number of demo users; the platform's registration is the real gate. */
    private void enrollLocked(String t) throws Exception {
        if (lobby.users.contains(t)) return;
        if (lobby.users.size() >= MAX_USERS) throw new ApiError(503, 0, "The demo has reached its user limit");
        OpexEngine.Outcome o = lobby.enroll(engine, t);
        if (!o.accepted() && !o.diagnostic().equals("CR010")) throw new ApiError(500, 0, "Could not open the accounts: " + o.diagnostic());
    }

    private static String bearer(HttpExchange ex) {
        String h = ex.getRequestHeaders().getFirst("Authorization");
        if (h == null || h.isBlank()) return null;
        return h.regionMatches(true, 0, "Bearer ", 0, 7) ? h.substring(7).trim() : "invalid";
    }

    /** Local session tokens for {@code subject} (null: anonymous service token); the demo shim and the platform mode share the shape. */
    private ObjectNode tokenResponse(String subject, String user) throws Exception {
        Identity.Demo issuer = demo != null ? demo : sso.local;
        ObjectNode r = obj();
        r.put("access_token", issuer.issueFor("Bearer", Identity.Demo.ACCESS_MS, subject, user)).put("expires_in", Identity.Demo.ACCESS_MS / 1000)
                .put("refresh_expires_in", Identity.Demo.REFRESH_MS / 1000).put("token_type", "Bearer").put("not-before-policy", 0)
                .put("session_state", "demo").put("scope", "openid profile email");
        if (subject != null) r.put("refresh_token", issuer.issueFor("Refresh", Identity.Demo.REFRESH_MS, subject, user));
        return r;
    }

    private ObjectNode token(Map<String, String> p) throws Exception {
        Identity.Demo issuer = demo != null ? demo : sso.local;
        switch (p.getOrDefault("grant_type", "")) {
            case "client_credentials":
                return tokenResponse(null, null);
            case "password": {
                if (demo == null) throw new ApiError(401, 0, "Sign in on the website platform");
                String user = demo.check(p.get("username"), p.get("password"));
                if (user == null) throw new ApiError(401, 0, "Invalid user credentials");
                return tokenResponse("demo-" + user, user);
            }
            case "refresh_token": {
                JWTClaimsSet c = issuer.verify(p.getOrDefault("refresh_token", ""), "Refresh");
                if (c == null || c.getSubject() == null || c.getSubject().startsWith("service-account")) throw new ApiError(400, 0, "Token is not active");
                String sub = c.getSubject();
                return tokenResponse(sub, demo != null ? sub.substring(5) : "Platform");
            }
            case "platform_token": { // the one-time hand-off from the website platform (platform identity mode only)
                String sub = sso == null ? null : sso.verifyPlatformToken(p.getOrDefault("platform_token", ""));
                if (sub == null) throw new ApiError(400, 0, "Platform token is not valid");
                return tokenResponse(sub, "Platform");
            }
            default:
                throw new ApiError(400, 0, "unsupported_grant_type");
        }
    }

    private ObjectNode profile(Identity.User u) {
        String name = u.name() == null ? "" : u.name();
        int sp = name.indexOf(' ');
        return obj().put("firstName", sp < 0 ? name : name.substring(0, sp)).put("lastName", sp < 0 ? "" : name.substring(sp + 1))
                .put("email", u.email() == null ? "" : u.email()).put("mobile", "").put("nationality", "").put("identifier", "").put("gender", "")
                .put("birthDate", "").put("kycLevel", "NOT_REQUIRED").put("accountType", "DEMO");
    }

    // ---------------------------------------------------------------- platform-facing credit transfers

    /**
     * Calls the platform makes to move website credits in and out. Authenticated with the shared key in X-Platform-Key
     * (PLATFORM_API_KEY; the endpoints are disabled when it is unset). The server must not expose this path publicly.
     * Both calls are idempotent by transferId; the net-out rule is enforced by S++.
     */
    private JsonNode platform(HttpExchange ex, String method, String name, byte[] body) throws Exception {
        if (platformKey == null || platformKey.isBlank()) throw new ApiError(503, 0, "Platform transfers are not configured");
        String given = String.valueOf(ex.getRequestHeaders().getFirst("X-Platform-Key"));
        if (!java.security.MessageDigest.isEqual(given.getBytes(StandardCharsets.UTF_8), platformKey.getBytes(StandardCharsets.UTF_8)))
            throw new ApiError(401, 0, "Bad platform key");
        if (!method.equals("POST") || !(name.equals("credit-in") || name.equals("credit-out"))) throw unavailable();
        JsonNode b;
        try { b = MAPPER.readTree(body); } catch (Exception e) { throw new ApiError(400, 0, "JSON body expected"); }
        String id = b.path("transferId").asText(""), user = b.path("user").asText(""), amount = b.path("amount").asText("");
        if (!id.matches("[A-Za-z0-9_.-]{1,48}") || user.isEmpty() || user.length() > 128 || !amount.matches("[0-9]{1,15}(\\.[0-9]{1,2})?"))
            throw new ApiError(400, 0, "transferId (1-48 chars of A-Z a-z 0-9 _ . -), user and amount (max 2 decimals) are required");
        String t = traderName(user);
        boolean in = name.equals("credit-in");
        synchronized (server.lock) {
            enrollLocked(t);
            OpexEngine.Outcome o = lobby.move(engine, in ? "moveCreditIn" : "moveCreditOut", t, "CREDIT", amount, (in ? "in|" : "out|") + id);
            ObjectNode r = obj().put("transferId", id).put("direction", name);
            if (o.accepted() || o.diagnostic().equals("CR002")) {
                r.put("ok", true).put("duplicate", !o.accepted()).put("trader", t);
                r.put("credit", plain(engine.balance(lobby.account(t, "CREDIT"))));
                return r;
            }
            ApiError err = new ApiError(o.diagnostic().equals("CR007") || o.diagnostic().equals("CR009") ? 409 : 400, 0, Exchange.DIAGNOSTICS.getOrDefault(o.diagnostic(), o.diagnostic()));
            err.diag = o.diagnostic();
            throw err;
        }
    }

    // ---------------------------------------------------------------- reads (formatting of S++ state)

    private ObjectNode exchangeInfo() {
        ObjectNode r = obj().put("timezone", "UTC").put("serverTime", System.currentTimeMillis());
        r.putArray("rateLimits");
        r.putArray("exchangeFilters");
        r.putArray("fees");
        ObjectNode s = r.putArray("symbols").addObject();
        s.put("symbol", SYMBOL).put("status", "TRADING").put("baseAsset", "CREDIT").put("baseAssetPrecision", 2).put("quoteAsset", "JOY")
                .put("quoteAssetPrecision", 2).put("icebergAllowed", false).put("ocoAllowed", false).put("isSpotTradingAllowed", true)
                .put("isMarginTradingAllowed", false);
        s.putArray("orderTypes").add("LIMIT");
        s.putArray("filters");
        s.putArray("permissions").add("SPOT");
        return r;
    }

    private static void checkSymbol(Map<String, String> p) {
        String s = p.get("symbol");
        if (s != null && !s.isEmpty() && !s.equals(SYMBOL)) throw new ApiError(400, -1121, "Invalid symbol.");
    }

    private ArrayNode lastPrices(Exchange x) {
        ArrayNode a = MAPPER.createArrayNode();
        a.addObject().put("symbol", SYMBOL).put("price", plain(lastPrice(x)));
        return a;
    }

    /** Last traded price; before the first trade the market's reference price (the seeded mid) is shown. */
    private BigDecimal lastPrice(Exchange x) {
        synchronized (server.lock) {
            ObjectNode t = x.trades.peekLast();
            return t == null ? marketMaker.mid().setScale(2, java.math.RoundingMode.HALF_UP) : new BigDecimal(t.path("price").asText());
        }
    }

    private ObjectNode depth(Exchange x, Map<String, String> p) throws Exception {
        checkSymbol(p);
        int limit = limit(p, 20, 1000);
        ObjectNode s;
        synchronized (server.lock) { s = x.state(engine); }
        ObjectNode r = obj().put("lastUpdateId", s.path("orderCount").asLong() + s.path("tradeCount").asLong());
        for (String side : List.of("bids", "asks")) {
            ArrayNode out = r.putArray(side);
            for (JsonNode l : s.path(side)) {
                if (out.size() >= limit) break;
                out.add(MAPPER.createArrayNode().add(new BigDecimal(l.path("price").asText())).add(new BigDecimal(l.path("quantity").asText())));
            }
        }
        return r;
    }

    private static int limit(Map<String, String> p, int dflt, int max) {
        String l = p.get("limit");
        if (l == null || l.isEmpty()) return dflt;
        try {
            int v = Integer.parseInt(l);
            if (v < 1 || v > max) throw new ApiError(400, -1128, "Invalid limit.");
            return v;
        } catch (NumberFormatException e) {
            throw new ApiError(400, -1100, "Illegal characters found in parameter 'limit'");
        }
    }

    private List<ObjectNode> tradeList(Exchange x) {
        synchronized (server.lock) { return new ArrayList<>(x.trades); }
    }

    private ArrayNode recentTrades(Exchange x, Map<String, String> p) {
        checkSymbol(p);
        int limit = limit(p, 25, 1000);
        List<ObjectNode> list = tradeList(x);
        ArrayNode a = MAPPER.createArrayNode();
        for (int i = list.size() - 1; i >= 0 && a.size() < limit; i--) {
            ObjectNode t = list.get(i);
            a.addObject().put("id", t.path("seq").asLong()).put("price", new BigDecimal(t.path("price").asText())).put("qty", new BigDecimal(t.path("quantity").asText()))
                    .put("quoteQty", new BigDecimal(t.path("amount").asText())).put("time", t.path("timeMs").asLong())
                    .put("isBuyerMaker", t.path("takerSide").asText().equals("SELL")).put("isBestMatch", true);
        }
        return a;
    }

    private ArrayNode klines(Exchange x, Map<String, String> p) {
        checkSymbol(p);
        Long step = INTERVALS.get(p.getOrDefault("interval", ""));
        if (step == null) throw new ApiError(400, -1120, "Invalid interval.");
        int limit = limit(p, 500, 1000);
        TreeMap<Long, BigDecimal[]> bars = new TreeMap<>(); // open, high, low, close, volume, quoteVolume, count
        for (ObjectNode t : tradeList(x)) {
            long open = t.path("timeMs").asLong() / step * step;
            BigDecimal px = new BigDecimal(t.path("price").asText()), q = new BigDecimal(t.path("quantity").asText()), amt = new BigDecimal(t.path("amount").asText());
            BigDecimal[] b = bars.get(open);
            if (b == null) bars.put(open, new BigDecimal[] {px, px, px, px, q, amt, BigDecimal.ONE});
            else {
                b[1] = b[1].max(px); b[2] = b[2].min(px); b[3] = px; b[4] = b[4].add(q); b[5] = b[5].add(amt); b[6] = b[6].add(BigDecimal.ONE);
            }
        }
        ArrayNode a = MAPPER.createArrayNode();
        List<Map.Entry<Long, BigDecimal[]>> es = new ArrayList<>(bars.entrySet());
        for (int i = Math.max(0, es.size() - limit); i < es.size(); i++) {
            BigDecimal[] b = es.get(i).getValue();
            long open = es.get(i).getKey();
            ArrayNode k = a.addArray();
            k.add(open).add(plain(b[0])).add(plain(b[1])).add(plain(b[2])).add(plain(b[3])).add(plain(b[4])).add(open + step - 1).add(plain(b[5]))
                    .add(b[6].intValue()).add("0").add("0").add("0.0");
        }
        return a;
    }

    private ObjectNode statsOf(Exchange x) throws Exception {
        List<ObjectNode> list = tradeList(x);
        ObjectNode s;
        synchronized (server.lock) { s = x.state(engine); }
        ObjectNode r = obj().put("symbol", SYMBOL).put("base", "CREDIT").put("quote", "JOY");
        BigDecimal last = lastPrice(x), open = last, high = last, low = last, vol = BigDecimal.ZERO, quoteVol = BigDecimal.ZERO;
        if (!list.isEmpty()) {
            open = high = low = new BigDecimal(list.get(0).path("price").asText());
            for (ObjectNode t : list) {
                BigDecimal px = new BigDecimal(t.path("price").asText());
                high = high.max(px); low = low.min(px);
                vol = vol.add(new BigDecimal(t.path("quantity").asText())); quoteVol = quoteVol.add(new BigDecimal(t.path("amount").asText()));
            }
        }
        BigDecimal change = last.subtract(open);
        BigDecimal pct = open.signum() == 0 ? BigDecimal.ZERO : change.multiply(BigDecimal.valueOf(100)).divide(open, 2, java.math.RoundingMode.HALF_UP);
        BigDecimal wavg = vol.signum() == 0 ? last : quoteVol.divide(vol, 2, java.math.RoundingMode.HALF_UP);
        JsonNode lastTrade = list.isEmpty() ? null : list.get(list.size() - 1);
        r.put("priceChange", change).put("priceChangePercent", pct).put("weightedAvgPrice", wavg).put("lastPrice", last)
                .put("lastQty", lastTrade == null ? BigDecimal.ZERO : new BigDecimal(lastTrade.path("quantity").asText()))
                .put("bidPrice", s.path("bids").isEmpty() ? BigDecimal.ZERO : new BigDecimal(s.path("bids").get(0).path("price").asText()))
                .put("askPrice", s.path("asks").isEmpty() ? BigDecimal.ZERO : new BigDecimal(s.path("asks").get(0).path("price").asText()))
                .put("openPrice", open).put("highPrice", high).put("lowPrice", low).put("volume", vol)
                .put("openTime", list.isEmpty() ? 0 : list.get(0).path("timeMs").asLong()).put("closeTime", lastTrade == null ? 0 : lastTrade.path("timeMs").asLong())
                .put("firstId", list.isEmpty() ? 0 : list.get(0).path("seq").asLong()).put("lastId", lastTrade == null ? 0 : lastTrade.path("seq").asLong())
                .put("count", list.size());
        return r;
    }

    private ArrayNode tickers(Exchange x, String period, Map<String, String> p) throws Exception {
        if (!Set.of("24h", "7d", "1M").contains(period)) throw unavailable();
        checkSymbol(p);
        String quote = p.get("quote");
        ArrayNode a = MAPPER.createArrayNode();
        if (quote == null || quote.isEmpty() || quote.equalsIgnoreCase("JOY")) a.add(statsOf(x));
        return a;
    }

    private ObjectNode marketStats(Exchange x) throws Exception {
        ObjectNode st = statsOf(x);
        ObjectNode r = obj();
        for (String k : List.of("mostIncreasedPrice", "mostDecreasedPrice"))
            r.putArray(k).addObject().put("symbol", SYMBOL).put("lastPrice", st.path("lastPrice").decimalValue()).put("priceChangePercent", st.path("priceChangePercent").asDouble());
        for (String k : List.of("mostVolume", "mostTrades"))
            r.putObject(k).put("symbol", SYMBOL).put("volume", st.path("volume").decimalValue()).put("tradeCount", st.path("count").asLong()).put("change", st.path("priceChangePercent").asDouble());
        return r;
    }

    private ObjectNode landingInfo(Exchange x) {
        synchronized (server.lock) {
            return obj().put("activeUsers", x.users.size()).put("totalOrders", x.orderCount).put("totalTrades", x.tradeCount);
        }
    }

    // ---------------------------------------------------------------- orders and account

    private static BigDecimal decimal(Map<String, String> p, String name) {
        String v = p.get(name);
        if (v == null || v.isBlank()) throw new ApiError(400, -1102, "Mandatory parameter '" + name + "' was not sent, was empty/null, or malformed.");
        try {
            BigDecimal d = new BigDecimal(v.trim());
            if (d.scale() > 12 || d.precision() - d.scale() > 18) throw new NumberFormatException();
            return d;
        } catch (NumberFormatException e) {
            throw new ApiError(400, -1100, "Illegal characters found in parameter '" + name + "'");
        }
    }

    private Exchange own(Exchange x) {
        return x;
    }

    private ObjectNode newOrder(Exchange x, String trader, Map<String, String> p) throws Exception {
        own(x);
        checkSymbol(p);
        if (p.get("symbol") == null) throw new ApiError(400, -1102, "Mandatory parameter 'symbol' was not sent, was empty/null, or malformed.");
        String side = p.getOrDefault("side", "").toUpperCase();
        if (!side.equals("BUY") && !side.equals("SELL")) throw new ApiError(400, -1102, "Mandatory parameter 'side' was not sent, was empty/null, or malformed.");
        String type = p.getOrDefault("type", "LIMIT").toUpperCase();
        if (!type.equals("LIMIT")) throw new ApiError(400, -1116, "Invalid orderType: this S++ profile accepts LIMIT orders only.");
        String tif = p.getOrDefault("timeInForce", "GTC").toUpperCase();
        BigDecimal qty = decimal(p, "quantity"), price = decimal(p, "price");
        if (++x.operations > 3000) throw new ApiError(429, -1003, "Operation limit for this session reached; sign in again.");
        OpexEngine.Outcome o;
        ObjectNode ticket;
        long seq;
        List<ObjectNode> fills = new ArrayList<>();
        synchronized (server.lock) {
            int mine = 0;
            for (ObjectNode row : x.orderRows(engine, true)) if (row.path("owner").asText().equals(x.trader(trader))) mine++;
            if (mine >= Exchange.MAX_LIVE_ORDERS) throw new ApiError(400, -2010, "You have 150 open orders; cancel some.");
            long before = x.tradeCount;
            o = x.place(engine, trader, side, price, qty, tif, false);
            if (!o.accepted())
                throw new ApiError(400, -2010, Exchange.DIAGNOSTICS.getOrDefault(o.diagnostic(), o.diagnostic()) + " (" + o.diagnostic() + ")");
            ticket = (ObjectNode) o.response().path("ticket");
            seq = seqOf(x, ticket.path("orderId").asText());
            List<ObjectNode> all = new ArrayList<>(x.trades);
            for (ObjectNode t : all) if (t.path("seq").asLong() > before) fills.add(t);
        }
        if (!fills.isEmpty()) marketMaker.refreshSafely(); // re-quote after every fill
        BigDecimal exec = BigDecimal.ZERO, quote = BigDecimal.ZERO;
        ObjectNode r = obj().put("symbol", SYMBOL).put("orderId", seq).put("orderListId", -1).put("clientOrderId", ticket.path("orderId").asText())
                .put("transactTime", System.currentTimeMillis()).put("price", price).put("origQty", qty);
        ArrayNode fa = obj().putArray("x");
        for (ObjectNode t : fills) {
            exec = exec.add(new BigDecimal(t.path("quantity").asText()));
            quote = quote.add(new BigDecimal(t.path("amount").asText()));
            fa.addObject().put("price", new BigDecimal(t.path("price").asText())).put("qty", new BigDecimal(t.path("quantity").asText()))
                    .put("commission", new BigDecimal(t.path("feeValue").asText("0"))).put("commissionAsset", t.path("feeAsset").asText())
                    .put("tradeId", t.path("seq").asLong());
        }
        r.put("executedQty", exec).put("cummulativeQuoteQty", quote).put("status", ticket.path("status").asText()).put("timeInForce", tif)
                .put("type", "LIMIT").put("side", side);
        r.set("fills", fa);
        return r;
    }

    private long seqOf(Exchange x, String orderId) throws Exception {
        for (ObjectNode row : x.orderRows(engine, false)) if (row.path("orderid").asText().equals(orderId)) return row.path("seq").asLong();
        return 0;
    }

    private ObjectNode cancelOrder(Exchange x, String trader, Map<String, String> p) throws Exception {
        own(x);
        checkSymbol(p);
        String id = p.getOrDefault("orderId", "");
        if (!id.matches("[0-9]{1,18}")) throw new ApiError(400, -1102, "Mandatory parameter 'orderId' was not sent, was empty/null, or malformed.");
        long seq = Long.parseLong(id);
        if (++x.operations > 3000) throw new ApiError(429, -1003, "Operation limit for this session reached; sign in again.");
        synchronized (server.lock) {
            ObjectNode row = null;
            for (ObjectNode o : x.orderRows(engine, false)) if (o.path("seq").asLong() == seq) row = o;
            if (row == null) throw new ApiError(400, -2011, "Unknown order sent.");
            OpexEngine.Outcome out = x.cancelOutcome(engine, trader, row.path("orderid").asText());
            if (!out.accepted()) throw new ApiError(400, -2011, "Unknown order sent. (" + out.diagnostic() + ")");
            ObjectNode after = null;
            for (ObjectNode o : x.orderRows(engine, false)) if (o.path("seq").asLong() == seq) after = o;
            ObjectNode r = orderJson(x, after, false);
            r.put("origClientOrderId", row.path("orderid").asText());
            r.remove(List.of("ouid", "stopPrice", "icebergQty", "time", "updateTime", "isWorking", "origQuoteOrderQty"));
            return r;
        }
    }

    private ObjectNode orderJson(Exchange x, ObjectNode row, boolean query) {
        String oid = row.path("orderid").asText();
        Exchange.OrderMeta m = x.meta.get(oid);
        BigDecimal filled = new BigDecimal(row.path("filled").asText("0")), remaining = new BigDecimal(row.path("remaining").asText("0"));
        BigDecimal quote = BigDecimal.ZERO;
        for (ObjectNode t : x.trades)
            if (t.path("takerOrder").asText().equals(oid) || t.path("makerOrder").asText().equals(oid)) quote = quote.add(new BigDecimal(t.path("amount").asText()));
        long time = m == null ? 0 : m.time();
        ObjectNode r = obj().put("symbol", SYMBOL).put("ouid", oid).put("orderId", row.path("seq").asLong()).put("orderListId", -1).put("clientOrderId", oid)
                .put("price", new BigDecimal(row.path("price").asText())).put("origQty", m == null ? filled.add(remaining) : m.origQty())
                .put("executedQty", filled).put("cummulativeQuoteQty", quote).put("status", row.path("status").asText())
                .put("timeInForce", m == null ? "GTC" : m.tif()).put("type", "LIMIT").put("side", row.path("side").asText());
        r.putNull("stopPrice");
        r.putNull("icebergQty");
        r.put("time", time).put("updateTime", time).put("isWorking", row.path("live").asText().equalsIgnoreCase("true")).put("origQuoteOrderQty", 0);
        return r;
    }

    private ArrayNode orders(Exchange x, String trader, Map<String, String> p, boolean openOnly) throws Exception {
        own(x);
        checkSymbol(p);
        int limit = openOnly ? 1000 : limit(p, 500, 1000);
        ArrayNode a = MAPPER.createArrayNode();
        synchronized (server.lock) {
            List<ObjectNode> rows = x.orderRows(engine, openOnly);
            String owner = x.trader(trader);
            for (int i = rows.size() - 1; i >= 0 && a.size() < limit; i--) {
                ObjectNode row = rows.get(i);
                if (row.path("owner").asText().equals(owner)) a.add(orderJson(x, row, true));
            }
        }
        return a;
    }

    private ArrayNode myTrades(Exchange x, String trader, Map<String, String> p) {
        own(x);
        checkSymbol(p);
        int limit = limit(p, 500, 1000);
        ArrayNode a = MAPPER.createArrayNode();
        synchronized (server.lock) {
            List<ObjectNode> list = new ArrayList<>(x.trades);
            for (int i = list.size() - 1; i >= 0 && a.size() < limit; i--) {
                ObjectNode t = list.get(i);
                boolean taker = t.path("taker").asText().equals(trader);
                Exchange.OrderMeta maker = x.meta.get(t.path("makerOrder").asText());
                boolean makerMine = maker != null && maker.owner().equals(x.trader(trader));
                if (!taker && !makerMine) continue;
                boolean buyer = taker ? t.path("takerSide").asText().equals("BUY") : t.path("takerSide").asText().equals("SELL");
                String order = taker ? t.path("takerOrder").asText() : t.path("makerOrder").asText();
                long seq = 0;
                try { seq = seqOf(x, order); } catch (Exception ignore) { }
                a.addObject().put("symbol", SYMBOL).put("id", t.path("seq").asLong()).put("orderId", seq).put("orderListId", -1)
                        .put("price", new BigDecimal(t.path("price").asText())).put("qty", new BigDecimal(t.path("quantity").asText()))
                        .put("quoteQty", new BigDecimal(t.path("amount").asText())).put("commission", new BigDecimal(t.path("feeValue").asText("0")))
                        .put("commissionAsset", t.path("feeAsset").asText()).put("time", t.path("timeMs").asLong()).put("isBuyer", buyer)
                        .put("isMaker", !taker).put("isBestMatch", true);
            }
        }
        return a;
    }

    private JsonNode balances(Exchange x, String trader) throws Exception {
        synchronized (server.lock) { return x.state(engine).path("balances").path(trader); }
    }

    private ObjectNode account(Exchange x, String trader) throws Exception {
        own(x);
        JsonNode b = balances(x, trader);
        BigDecimal[] rates = rates(x, trader);
        ObjectNode r = obj().put("makerCommission", rates[0].movePointRight(4).longValue()).put("takerCommission", rates[1].movePointRight(4).longValue())
                .put("buyerCommission", 0).put("sellerCommission", 0).put("canTrade", true).put("canWithdraw", false).put("canDeposit", false)
                .put("updateTime", System.currentTimeMillis()).put("accountType", "SPOT");
        ArrayNode bal = r.putArray("balances");
        for (String asset : ASSETS)
            bal.addObject().put("asset", asset).put("free", new BigDecimal(b.path(asset).path("available").asText("0")))
                    .put("locked", new BigDecimal(b.path(asset).path("held").asText("0"))).put("withdraw", 0);
        r.putArray("permissions").add("SPOT");
        return r;
    }

    private ArrayNode userAssets(Exchange x, String trader) throws Exception {
        own(x);
        JsonNode b = balances(x, trader);
        BigDecimal px = lastPrice(x);
        ArrayNode a = MAPPER.createArrayNode();
        for (String asset : ASSETS) {
            BigDecimal free = new BigDecimal(b.path(asset).path("available").asText("0")), locked = new BigDecimal(b.path(asset).path("held").asText("0"));
            BigDecimal val = free.add(locked);
            if (asset.equals("CREDIT")) val = val.multiply(px);
            else if (asset.equals("CONV")) val = BigDecimal.ZERO;
            a.addObject().put("asset", asset).put("free", free).put("locked", locked).put("withdrawing", 0).put("ipoable", 0).put("valuation", val);
        }
        return a;
    }

    private ObjectNode estimatedValue(Exchange x, String trader, Map<String, String> p) throws Exception {
        BigDecimal total = BigDecimal.ZERO;
        for (JsonNode n : userAssets(x, trader)) total = total.add(n.path("valuation").decimalValue());
        return obj().put("value", total).put("evaluatedWith", "JOY").set("zeroValueAssets", MAPPER.createArrayNode());
    }

    /** Fee rates come from the trader's contract row, which the S++ settlement logic reads when it charges fees. */
    /** Every account trades at fee rate 0 in this demo (the rates are inputs of the S++ scenarios). */
    private BigDecimal[] rates(Exchange x, String trader) {
        return new BigDecimal[] {BigDecimal.ZERO, BigDecimal.ZERO};
    }

    private ArrayNode tradeFee(Exchange x, String trader) {
        BigDecimal[] r = rates(x, trader);
        ArrayNode a = MAPPER.createArrayNode();
        a.addObject().put("symbol", SYMBOL).put("makerCommission", r[0].doubleValue()).put("takerCommission", r[1].doubleValue());
        return a;
    }
}
