package demo.opexweb;

import static demo.opexweb.OpexEngine.MAPPER;
import static demo.opexweb.OpexEngine.plain;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/** One visitor's private exchange: a BTC/USDT market with three traders, living in the visitor's key namespace. */
final class Exchange {
    static final String PAIR = "BTC_USDT";
    static final List<String> TRADERS = List.of("alice", "bob", "maker", "platform");
    static final int MAX_LIVE_ORDERS = 150, MAX_TRADES = 200;
    static final Map<String, String> DIAGNOSTICS = Map.ofEntries(
            Map.entry("OX001", "Unknown market"), Map.entry("OX002", "Market unavailable"), Map.entry("OX003", "Quantity and price are required"),
            Map.entry("OX004", "Quantity and budget are mutually exclusive"), Map.entry("OX005", "Order type not allowed on this market"),
            Map.entry("OX006", "Order value is below the market minimum"), Map.entry("OX007", "Order value is above the market maximum"),
            Map.entry("OX008", "Order not found (or not yours, or no longer open)"), Map.entry("OX009", "Pay account not found"),
            Map.entry("OX010", "Receive account not found"), Map.entry("OX011", "Account is not owned by this trader"),
            Map.entry("OX015", "Account assets do not match the market"), Map.entry("OX016", "Insufficient funds for the full order commitment"),
            Map.entry("OX017", "Quantity is not a multiple of the quantity tick (0.001)"), Map.entry("OX018", "Price is not a multiple of the price tick (0.01)"),
            Map.entry("OX019", "Time in force not supported (use GTC or IOC)"), Map.entry("OX020", "Trader has no fee contract"),
            Map.entry("OX021", "Invalid fee rate"), Map.entry("QUANTUM_BOUND_REJECTED", "Insufficient balance (quantum bound)"),
            Map.entry("QUANTUM_AMOUNT_SCALE", "Amount has more decimals than the asset allows"),
            Map.entry("CR001", "Transfer reference required"), Map.entry("CR002", "Transfer already applied"), Map.entry("CR003", "This asset cannot be moved"),
            Map.entry("CR004", "Amount must be positive with at most 2 decimals"), Map.entry("CR005", "Account not found"), Map.entry("CR006", "Account not owned by this user"),
            Map.entry("CR007", "Cannot move out more than has been moved in, net"), Map.entry("CR008", "Invalid play-coin grant"), Map.entry("CR009", "Transfer id already used with a different user, asset or amount"),
            Map.entry("CR010", "Accounts already opened"),
            Map.entry("FX001", "Unknown asset"), Map.entry("FX002", "Amount must be positive"), Map.entry("FX003", "Amount has too many decimals"),
            Map.entry("FX004", "Account not found"), Map.entry("FX005", "Account not owned"), Map.entry("FX006", "Account asset mismatch"));

    final String sid;
    final String symbol;
    /** The shared public market (CREDIT/JOY, real users) as opposed to the classic per-visitor BTC/USDT sandbox. */
    final boolean world;
    final String base, quote, pair;
    final java.util.List<String> worldTraders = new java.util.concurrent.CopyOnWriteArrayList<>();
    /** True when setup created the world; false when it was restored from a durable store. */
    boolean fresh;
    final java.util.Set<String> users = java.util.concurrent.ConcurrentHashMap.newKeySet();
    final ArrayDeque<ObjectNode> trades = new ArrayDeque<>();
    final Map<String, BigDecimal> funded = new TreeMap<>();
    volatile long lastUsed = System.currentTimeMillis();
    volatile long lastLoad;
    volatile int operations;
    long orderCount, tradeCount;
    /** Display-only facts about each order (placement time, original size); the exchange state itself lives in the S++ tables. */
    record OrderMeta(long time, String owner, String side, BigDecimal price, BigDecimal origQty, String tif) {}
    final Map<String, OrderMeta> meta = new java.util.HashMap<>();

    Exchange(String sid) { this(sid, false); }

    Exchange(String sid, boolean world) {
        this.sid = sid;
        this.world = world;
        this.base = world ? "CREDIT" : "BTC";
        this.quote = world ? "JOY" : "USDT";
        this.pair = base + "_" + quote;
        this.symbol = sid + "-" + pair;
    }

    String trader(String name) { return sid + ":" + name; }
    String account(String name, String asset) { return trader(name) + "|" + asset; }

    /** Creates market, traders and an initial resting book, all through the generated S++ scenarios. */
    void setup(OpexEngine e) throws Exception {
        if (world && e.exists("MARKETS", "symbol", symbol)) { // durable store: keep everything, rebuild the in-memory views
            trades.clear(); funded.clear(); meta.clear(); users.clear(); worldTraders.clear();
            restoreWorld(e);
            return;
        }
        e.purge(sid);
        trades.clear();
        funded.clear();
        meta.clear();
        users.clear();
        worldTraders.clear();
        orderCount = tradeCount = 0;
        if (world) {
            if (e.exists("MARKETS", "symbol", symbol)) restoreWorld(e); else { setupWorld(e); fresh = true; }
            return;
        }
        e.insert("Market", symbol, Map.ofEntries(Map.entry("symbol", symbol), Map.entry("paymentAsset", "USDT"),
                Map.entry("commodityAsset", "BTC"), Map.entry("priceTick", "0.01"), Map.entry("quantityTick", "0.001"),
                Map.entry("minOrder", "1"), Map.entry("maxOrder", "1000000000"), Map.entry("available", true),
                Map.entry("limitEnabled", true), Map.entry("marketEnabled", false), Map.entry("maxFills", 256),
                Map.entry("quoteScale", 8), Map.entry("baseScale", 8),
                Map.entry("feeQuote", Map.of("account", account("platform", "USDT"))),
                Map.entry("feeBase", Map.of("account", account("platform", "BTC")))));
        fund(e, "platform", "0", "0");
        fund(e, "alice", "5", "200000");
        fund(e, "bob", "5", "200000");
        fund(e, "maker", "100", "5000000");
        for (String t : List.of("alice", "bob", "maker")) {
            e.insert("TraderContract", trader(t), Map.of("trader", trader(t), "creditLine", "0",
                    "makerRate", t.equals("maker") ? "0.0002" : "0.0005", "takerRate", "0.001"));
        }
        BigDecimal mid = new BigDecimal("50000");
        for (int i = 1; i <= 10; i++) {
            BigDecimal step = BigDecimal.TEN.multiply(BigDecimal.valueOf(i));
            BigDecimal qty = new BigDecimal("0.25").multiply(BigDecimal.valueOf(1 + i % 4));
            place(e, "maker", "SELL", mid.add(step), qty, "GTC", true);
            place(e, "maker", "BUY", mid.subtract(step), qty, "GTC", true);
        }
        trades.clear();
        tradeCount = 0;
    }

    /**
     * The public market: pair CREDIT/JOY (base CREDIT, quote JOY), price tick 0.01 JOY, quantity tick 0.01 CREDIT, order value
     * between 1 and 1e12 JOY, fee rates 0 for everyone (no fee is charged; the fee accounts exist because the S++ market model names them).
     * A market-maker account seeds a ladder around a reference price of 100 JOY per CREDIT.
     */
    private void setupWorld(OpexEngine e) throws Exception {
        e.insert("Market", symbol, Map.ofEntries(Map.entry("symbol", symbol), Map.entry("paymentAsset", quote),
                Map.entry("commodityAsset", base), Map.entry("priceTick", "0.01"), Map.entry("quantityTick", "0.01"),
                Map.entry("minOrder", "1"), Map.entry("maxOrder", "1000000000000"), Map.entry("available", true),
                Map.entry("limitEnabled", true), Map.entry("marketEnabled", false), Map.entry("maxFills", 256),
                Map.entry("quoteScale", 2), Map.entry("baseScale", 2),
                Map.entry("feeQuote", Map.of("account", account("platform", quote))),
                Map.entry("feeBase", Map.of("account", account("platform", base)))));
        fund(e, "platform", "0", "0");
        e.openPosition(account("market-maker", quote), trader("market-maker"), quote, BigDecimal.ZERO);
        e.openPosition(account("market-maker", base), trader("market-maker"), base, BigDecimal.ZERO);
        e.insert("TraderContract", trader("market-maker"), Map.of("trader", trader("market-maker"), "creditLine", "0", "makerRate", "0", "takerRate", "0"));
        worldTraders.add("platform");
        worldTraders.add("market-maker");
    }

    /** House funding of the market maker through the S++ custody deposit flow (the funded-assets ledger follows). */
    void fundMarketMaker(OpexEngine e, String credit, String joy) throws Exception {
        funds(e, "market-maker", "CREDIT", credit, true);
        funds(e, "market-maker", "JOY", joy, true);
    }

    /** Rebuilds the adapter's in-memory views from the durable store after a restart: fills, order facts and the user list. */
    private void restoreWorld(OpexEngine e) throws Exception {
        worldTraders.add("platform");
        worldTraders.add("market-maker");
        for (ObjectNode r : e.select("SELECT trader FROM POSITIONS WHERE asset = 'CREDIT' AND trader LIKE ?", sid + ":u%")) {
            String name = r.path("trader").asText().substring(sid.length() + 1);
            users.add(name);
            worldTraders.add(name);
        }
        for (ObjectNode r : e.select("SELECT * FROM ORDER_NOTES"))
            meta.put(r.path("orderid").asText(), new OrderMeta(r.path("timems").asLong(), r.path("owner").asText(), r.path("side").asText(),
                    new BigDecimal(r.path("price").asText()), new BigDecimal(r.path("origqty").asText()), r.path("tif").asText()));
        orderCount = meta.size();
        List<ObjectNode> fills = e.select("SELECT * FROM FILL_RECORDS WHERE market = ? ORDER BY seq DESC LIMIT " + MAX_TRADES, symbol);
        for (int i = fills.size() - 1; i >= 0; i--) {
            ObjectNode f = fills.get(i);
            trades.addLast(MAPPER.createObjectNode().put("seq", f.path("seq").asLong()).put("time", "").put("price", plain(new BigDecimal(f.path("price").asText())))
                    .put("quantity", plain(new BigDecimal(f.path("quantity").asText()))).put("amount", plain(new BigDecimal(f.path("amount").asText())))
                    .put("takerSide", f.path("takerside").asText()).put("taker", f.path("taker").asText()).put("takerOrder", f.path("takerorder").asText())
                    .put("makerOrder", f.path("makerorder").asText()).put("fee", "").put("feeValue", plain(new BigDecimal(f.path("fee").asText())))
                    .put("feeAsset", f.path("feeasset").asText()).put("timeMs", f.path("timems").asLong()));
        }
        tradeCount = e.select("SELECT COALESCE(MAX(seq), 0) AS m FROM FILL_RECORDS WHERE market = ?", symbol).get(0).path("m").asLong();
    }

    /** Opens a user's three asset accounts, fee contract, credit ledger and the one-time JOY grant: one S++ scenario (enrollTrader). */
    OpexEngine.Outcome enroll(OpexEngine e, String name) throws Exception {
        ObjectNode env = MAPPER.createObjectNode();
        env.putObject("enroll").put("trader", trader(name)).put("creditAccount", account(name, "CREDIT")).put("convAccount", account(name, "CONV"))
                .put("joyAccount", account(name, "JOY")).put("grantReference", "grant|" + trader(name)).put("ledgerKey", trader(name) + "|CREDIT")
                .put("creditAsset", "CREDIT").put("convAsset", "CONV").put("joyAsset", "JOY").put("grantAmount", "1000000");
        for (String r : List.of("creditPos", "convPos", "joyPos", "contract", "ledger", "gateway", "receipt")) env.putObject(r);
        OpexEngine.Outcome out = e.call("enrollTrader", env);
        if (out.accepted()) { funded.merge("JOY", new BigDecimal("1000000"), BigDecimal::add); users.add(name); worldTraders.add(name); }
        else if (out.diagnostic().equals("CR010")) { users.add(name); if (!worldTraders.contains(name)) worldTraders.add(name); }
        return out;
    }

    ObjectNode moveEnvelope(String name, String asset, String amount, String reference, boolean grant) {
        ObjectNode env = MAPPER.createObjectNode();
        env.putObject("move").put("reference", reference).put("trader", trader(name)).put("account", account(name, asset)).put("asset", asset)
                .put("amount", amount).put("ledgerKey", trader(name) + "|" + asset);
        for (String r : List.of("asset", "gateway", "position", "receipt")) env.putObject(r);
        if (!grant) env.putObject("ledger");
        return env;
    }

    /** Runs a generated custody scenario (moveCreditIn, moveCreditOut, grantPlayCoin). */
    OpexEngine.Outcome move(OpexEngine e, String scenario, String name, String asset, String amount, String reference) throws Exception {
        OpexEngine.Outcome out = e.call(scenario, moveEnvelope(name, asset, amount, reference, scenario.equals("grantPlayCoin")));
        if (out.accepted() && !scenario.equals("moveCreditOut")) funded.merge(asset, new BigDecimal(amount), BigDecimal::add);
        if (out.accepted() && scenario.equals("moveCreditOut")) funded.merge(asset, new BigDecimal(amount).negate(), BigDecimal::add);
        return out;
    }

    private void fund(OpexEngine e, String name, String btc, String usdt) throws Exception {
        e.openPosition(account(name, base), trader(name), base, new BigDecimal(btc));
        e.openPosition(account(name, quote), trader(name), quote, new BigDecimal(usdt));
        funded.merge(base, new BigDecimal(btc), BigDecimal::add);
        funded.merge(quote, new BigDecimal(usdt), BigDecimal::add);
    }

    ObjectNode placeEnvelope(String name, String side, BigDecimal price, BigDecimal qty, String tif) {
        boolean buy = side.equals("BUY");
        ObjectNode env = MAPPER.createObjectNode();
        ObjectNode request = env.putObject("request");
        request.put("symbol", symbol).put("trader", trader(name)).put("quantity", plain(qty)).put("tif", tif)
                .put("price", plain(price)).put("payAccount", account(name, buy ? quote : base))
                .put("receiveAccount", account(name, buy ? base : quote));
        env.putObject("market");
        env.putObject("ticket");
        for (String role : List.of("pay", "receive", "contract", "plan", "feeQuote", "feeBase")) env.putObject(role);
        env.putArray("makers");
        env.putArray("placed");
        return env;
    }

    /** Places a limit order through the generated placeLimitOrder scenario. */
    OpexEngine.Outcome place(OpexEngine e, String name, String side, BigDecimal price, BigDecimal qty, String tif, boolean seeding) throws Exception {
        OpexEngine.Outcome out = e.call("placeLimitOrder", placeEnvelope(name, side, price, qty, tif));
        if (out.accepted()) {
            orderCount++;
            JsonNode ticket = out.response().path("ticket");
            OrderMeta note = new OrderMeta(System.currentTimeMillis(), name, side, price, qty, tif);
            meta.put(ticket.path("orderId").asText(), note);
            if (world) e.insert("OrderNote", ticket.path("orderId").asText(), Map.of("orderId", ticket.path("orderId").asText(), "owner", name, "side", side,
                    "price", plain(price), "origQty", plain(qty), "tif", tif, "timeMs", note.time()));
            for (JsonNode fill : ticket.path("fills")) {
                tradeCount++;
                if (trades.size() >= MAX_TRADES) trades.removeFirst();
                ObjectNode t = MAPPER.createObjectNode();
                t.put("seq", tradeCount).put("time", java.time.LocalTime.now().withNano(0).toString())
                        .put("price", plain(OpexEngine.num(fill, "price"))).put("quantity", plain(OpexEngine.num(fill, "quantity")))
                        .put("amount", plain(OpexEngine.num(fill, "amount"))).put("takerSide", side).put("taker", name)
                        .put("takerOrder", ticket.path("orderId").asText()).put("makerOrder", fill.path("makerOrderId").asText())
                        .put("fee", plain(OpexEngine.num(fill, "fee")) + " " + fill.path("feeAsset").asText())
                        .put("feeValue", plain(OpexEngine.num(fill, "fee"))).put("feeAsset", fill.path("feeAsset").asText())
                        .put("timeMs", System.currentTimeMillis());
                trades.addLast(t);
                if (world) e.insert("FillRecord", com.servpp.service.repository.CompositeObjectId.encode(List.of(symbol, tradeCount)),
                        Map.ofEntries(Map.entry("market", symbol), Map.entry("seq", tradeCount), Map.entry("price", plain(OpexEngine.num(fill, "price"))),
                                Map.entry("quantity", plain(OpexEngine.num(fill, "quantity"))), Map.entry("amount", plain(OpexEngine.num(fill, "amount"))),
                                Map.entry("fee", plain(OpexEngine.num(fill, "fee"))), Map.entry("feeAsset", fill.path("feeAsset").asText()),
                                Map.entry("takerSide", side), Map.entry("taker", name), Map.entry("takerOrder", ticket.path("orderId").asText()),
                                Map.entry("makerOrder", fill.path("makerOrderId").asText()), Map.entry("timeMs", t.path("timeMs").asLong())));
            }
        }
        return out;
    }

    ObjectNode cancel(OpexEngine e, String name, String orderId) throws Exception {
        return outcome(cancelOutcome(e, name, orderId));
    }

    OpexEngine.Outcome cancelOutcome(OpexEngine e, String name, String orderId) throws Exception {
        ObjectNode env = MAPPER.createObjectNode();
        env.putObject("request").put("symbol", symbol).put("trader", trader(name)).put("orderId", orderId);
        env.putObject("market");
        env.putObject("rest");
        env.putObject("ticket");
        return e.call("cancelOrder", env);
    }

    ObjectNode funds(OpexEngine e, String name, String asset, String amount, boolean deposit) throws Exception {
        ObjectNode env = MAPPER.createObjectNode();
        env.putObject("funds").put("trader", trader(name)).put("account", account(name, asset)).put("asset", asset).put("amount", amount);
        env.putObject("asset");
        env.putObject("gateway");
        env.putObject("position");
        OpexEngine.Outcome out = e.call(deposit ? "deposit" : "withdraw", env);
        if (out.accepted()) funded.merge(asset, deposit ? new BigDecimal(amount) : new BigDecimal(amount).negate(), BigDecimal::add);
        return outcome(out);
    }

    ObjectNode outcome(OpexEngine.Outcome out) {
        ObjectNode r = MAPPER.createObjectNode();
        r.put("accepted", out.accepted());
        if (!out.accepted()) r.put("diagnostic", out.diagnostic()).put("message", DIAGNOSTICS.getOrDefault(out.diagnostic(), out.diagnostic()));
        r.set("ticket", out.response().path("ticket"));
        ObjectNode call = r.putObject("call");
        call.set("request", out.request());
        call.set("response", out.response());
        return r;
    }

    /** Current book depth, live orders, balances and conservation check, read from the database. */
    ObjectNode state(OpexEngine e) throws Exception {
        ObjectNode s = MAPPER.createObjectNode();
        List<ObjectNode> live = e.orders(symbol, true);
        TreeMap<BigDecimal, BigDecimal[]> bids = new TreeMap<>(Comparator.reverseOrder()), asks = new TreeMap<>();
        for (ObjectNode o : live) {
            BigDecimal price = new BigDecimal(o.path("price").asText()), rem = new BigDecimal(o.path("remaining").asText());
            var side = o.path("side").asText().equals("BUY") ? bids : asks;
            side.computeIfAbsent(price, k -> new BigDecimal[] {BigDecimal.ZERO, BigDecimal.ZERO});
            side.get(price)[0] = side.get(price)[0].add(rem);
            side.get(price)[1] = side.get(price)[1].add(BigDecimal.ONE);
        }
        s.set("bids", levels(bids, 12));
        s.set("asks", levels(asks, 12));
        ArrayNode mine = s.putArray("orders");
        Map<String, BigDecimal> reserved = new TreeMap<>();
        for (ObjectNode o : live) {
            String owner = o.path("owner").asText().substring(sid.length() + 1);
            BigDecimal held = e.held(symbol, Long.parseLong(o.path("seq").asText()));
            boolean buy = o.path("side").asText().equals("BUY");
            reserved.merge(owner + "|" + (buy ? quote : base), held, BigDecimal::add);
            if (!owner.equals("maker")) {
                mine.addObject().put("orderId", o.path("orderid").asText()).put("owner", owner).put("side", o.path("side").asText())
                        .put("price", plain(new BigDecimal(o.path("price").asText()))).put("remaining", plain(new BigDecimal(o.path("remaining").asText())))
                        .put("filled", plain(new BigDecimal(o.path("filled").asText()))).put("status", o.path("status").asText());
            }
        }
        ObjectNode balances = s.putObject("balances");
        Map<String, BigDecimal> totals = new TreeMap<>();
        for (String t : world ? worldTraders : TRADERS) {
            ObjectNode b = balances.putObject(t);
            for (String asset : world ? List.of("CREDIT", "CONV", "JOY") : List.of("BTC", "USDT")) {
                BigDecimal avail = e.balance(account(t, asset));
                BigDecimal held = reserved.getOrDefault(t + "|" + asset, BigDecimal.ZERO);
                b.putObject(asset).put("available", plain(avail)).put("held", plain(held));
                totals.merge(asset, avail.add(held), BigDecimal::add);
            }
        }
        ObjectNode cons = s.putObject("conservation");
        boolean ok = true;
        for (var en : funded.entrySet()) {
            boolean same = en.getValue().compareTo(totals.getOrDefault(en.getKey(), BigDecimal.ZERO)) == 0;
            ok &= same;
            cons.put(en.getKey(), plain(totals.getOrDefault(en.getKey(), BigDecimal.ZERO)) + (same ? " = funded" : " != funded " + plain(en.getValue())));
        }
        cons.put("ok", ok);
        ArrayNode tr = s.putArray("trades");
        List<ObjectNode> list = new ArrayList<>(trades);
        for (int i = list.size() - 1; i >= 0 && tr.size() < 40; i--) tr.add(list.get(i));
        s.put("orderCount", orderCount).put("tradeCount", tradeCount).put("liveOrders", live.size());
        return s;
    }

    private ArrayNode levels(TreeMap<BigDecimal, BigDecimal[]> side, int n) {
        ArrayNode a = MAPPER.createArrayNode();
        int i = 0;
        for (var en : side.entrySet()) {
            if (i++ >= n) break;
            a.addObject().put("price", plain(en.getKey())).put("quantity", plain(en.getValue()[0])).put("orders", en.getValue()[1].intValue());
        }
        return a;
    }

    int liveCount(OpexEngine e) throws Exception { return e.orders(symbol, true).size(); }

    BigDecimal best(OpexEngine e, boolean bid) throws Exception {
        BigDecimal best = null;
        for (ObjectNode o : e.orders(symbol, true)) {
            if (o.path("side").asText().equals(bid ? "BUY" : "SELL")) {
                BigDecimal p = new BigDecimal(o.path("price").asText());
                if (best == null || (bid ? p.compareTo(best) > 0 : p.compareTo(best) < 0)) best = p;
            }
        }
        return best;
    }

    static BigDecimal tick(BigDecimal p) { return p.setScale(2, RoundingMode.HALF_UP); }
}
