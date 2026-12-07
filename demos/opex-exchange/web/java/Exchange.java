package demo.opexweb;

import static demo.opexweb.OpexEngine.MAPPER;
import static demo.opexweb.OpexEngine.plain;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.math.BigDecimal;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * The shared public market CREDIT/JOY on the QService-hosted exchange. Business rules are the generated S++ scenarios
 * (admission checks, matching, custody, grant); this class formats results and keeps display-only history in memory.
 */
final class Exchange {
    static final int MAX_LIVE_ORDERS = 150, MAX_TRADES = 200;
    static final Map<String, String> DIAGNOSTICS = Map.ofEntries(
            Map.entry("MARKET_UNAVAILABLE", "Market unavailable"), Map.entry("TYPE_NOT_ALLOWED", "Order type not allowed on this market"),
            Map.entry("SIZE_REQUIRED", "Quantity and price are required"), Map.entry("BELOW_MIN_ORDER", "Order value is below the market minimum"),
            Map.entry("ABOVE_MAX_ORDER", "Order value is above the market maximum"), Map.entry("INSUFFICIENT_FUNDS", "Insufficient funds for the full order commitment"),
            Map.entry("TICK_QUANTITY", "Quantity is not a multiple of the quantity tick (0.01)"), Map.entry("TICK_PRICE", "Price is not a multiple of the price tick (0.01)"),
            Map.entry("TIF_UNSUPPORTED", "Time in force not supported (use GTC or IOC)"), Map.entry("ORDER_UNKNOWN", "Order not found (or not yours, or no longer open)"),
            Map.entry("QUANTUM_BOUND_REJECTED", "Insufficient balance (quantum bound)"),
            Map.entry("CR001", "Transfer reference required"), Map.entry("CR002", "Transfer already applied"), Map.entry("CR003", "This asset cannot be moved"),
            Map.entry("CR004", "Amount must be positive with at most 2 decimals"), Map.entry("CR007", "Cannot move out more than has been moved in, net"),
            Map.entry("CR008", "Invalid play-coin grant"), Map.entry("CR009", "Transfer id already used with a different user, asset or amount"),
            Map.entry("CR010", "Accounts already opened"));

    final String sid;
    final String symbol = "CREDIT_JOY";
    final String base = "CREDIT", quote = "JOY";
    final java.util.List<String> worldTraders = new java.util.concurrent.CopyOnWriteArrayList<>();
    /** True when setup created the market (always, until the store is durable). */
    boolean fresh;
    final java.util.Set<String> users = java.util.concurrent.ConcurrentHashMap.newKeySet();
    final ArrayDeque<ObjectNode> trades = new ArrayDeque<>();
    final Map<String, BigDecimal> funded = new TreeMap<>();
    volatile int operations;
    long orderCount, tradeCount;
    /** Display-only facts about each order; the exchange state itself lives in the hosted group. */
    record OrderMeta(long time, String owner, String side, BigDecimal price, BigDecimal origQty, String tif) {}
    final Map<String, OrderMeta> meta = new HashMap<>();
    /** Orders that left the book: cumulative filled quantity and final status, for the order history views. */
    final Map<String, BigDecimal> filled = new HashMap<>();
    final Map<String, String> closed = new HashMap<>();
    final Map<String, Long> seqOf = new HashMap<>();
    private final long depthRows = 12;

    Exchange(String sid) { this.sid = sid; }

    String trader(String name) { return sid + ":" + name; }
    String account(String name, String asset) { return trader(name) + "|" + asset; }

    /** Opens the market, the gateways and the fee positions on the host. */
    void setup(OpexEngine e) throws Exception {
        trades.clear(); funded.clear(); meta.clear(); users.clear(); worldTraders.clear();
        filled.clear(); closed.clear(); seqOf.clear();
        orderCount = tradeCount = 0;
        fresh = e.openGateway(base);
        e.openGateway(quote);
        Map<String, Object> facts = new HashMap<>(Map.of("baseScale", 2, "quoteScale", 2, "available", true, "limitEnabled", true, "marketEnabled", false,
                "priceTick", "0.01", "quantityTick", "0.01", "minOrder", "1", "maxOrder", "1000000000000"));
        e.openMarket(symbol, base, quote, facts, trader("platform"));
        if (!fresh) restoreViews(e);
        e.openPosition(account("market-maker", quote), trader("market-maker"), BigDecimal.ZERO);
        e.openPosition(account("market-maker", base), trader("market-maker"), BigDecimal.ZERO);
        e.openLedger(trader("market-maker"));
        worldTraders.add("platform");
        worldTraders.add("market-maker");
    }

    /**
     * After a restart the host has replayed its log: balances and the book are back. The display history (trades, closed orders)
     * is not durable yet; the user list is rebuilt from the ledgers' owners found in the book and re-enrolment is idempotent.
     */
    private void restoreViews(OpexEngine e) throws Exception {
        for (ObjectNode o : e.book()) {
            String owner = o.path("owner").asText();
            String name = owner.startsWith(sid + ":") ? owner.substring(sid.length() + 1) : owner;
            meta.put(o.path("orderid").asText(), new OrderMeta(System.currentTimeMillis(), owner, o.path("side").asText(),
                    new BigDecimal(o.path("price").asText()), new BigDecimal(o.path("remaining").asText()), "GTC"));
            seqOf.put(o.path("orderid").asText(), o.path("seq").asLong());
            if (!worldTraders.contains(name)) worldTraders.add(name);
            users.add(name);
        }
    }

    /** House funding of the market maker through the S++ custody deposit scenario (the funded-assets ledger follows). */
    void fundMarketMaker(OpexEngine e, String credit, String joy) throws Exception {
        funds(e, "market-maker", "CREDIT", credit, true);
        funds(e, "market-maker", "JOY", joy, true);
    }

    private ObjectNode moveRequest(String name, String asset, String amount, String reference) {
        ObjectNode r = MAPPER.createObjectNode();
        r.put("transferId", reference).put("trader", trader(name)).put("asset", asset).put("amount", amount);
        return r;
    }

    /** Runs a custody scenario (moveCreditIn, moveCreditOut, enrollGrant, depositHouse). */
    private OpexEngine.Outcome custody(OpexEngine e, String scenario, String name, String asset, String amount, String reference) throws Exception {
        var request = moveRequest(name, asset, amount, reference);
        String account = account(name, asset);
        BigDecimal balance = e.balance(account);
        Object pay = e.position(account, trader(name), balance);
        Object move = OpexEngine.value("MoveRequest", Map.of("transferId", reference, "trader", trader(name), "asset", asset, "amount", new BigDecimal(amount)));
        Object gateway = OpexEngine.value("Gateway", Map.of("asset", asset, "balance", BigDecimal.ZERO, "mirror", BigDecimal.ZERO));
        Object ledger = OpexEngine.value("CreditLedger", Map.of("trader", trader(name), "allowance", e.ledgerAllowance(trader(name))));
        Object outcome = OpexEngine.value("MoveOutcome", Map.of());
        String diagnostic = e.execute(scenario, "move", move, "gateway", gateway, "pay", pay, "ledger", ledger, "outcome", outcome);
        return new OpexEngine.Outcome(diagnostic.isEmpty(), diagnostic, request, MAPPER.createObjectNode());
    }

    /** Opens a user's three asset accounts and credit ledger, then applies the one-time JOY grant (S++ scenario enrollGrant). */
    OpexEngine.Outcome enroll(OpexEngine e, String name) throws Exception {
        e.openPosition(account(name, "CREDIT"), trader(name), BigDecimal.ZERO);
        e.openPosition(account(name, "CONV"), trader(name), BigDecimal.ZERO);
        e.openPosition(account(name, "JOY"), trader(name), BigDecimal.ZERO);
        e.openLedger(trader(name));
        OpexEngine.Outcome out = custody(e, "enrollGrant", name, "JOY", "1000000", "grant|" + trader(name));
        if (out.accepted()) { funded.merge("JOY", new BigDecimal("1000000"), BigDecimal::add); users.add(name); worldTraders.add(name); }
        else if (out.diagnostic().equals("CR010")) { users.add(name); if (!worldTraders.contains(name)) worldTraders.add(name); }
        return out;
    }

    /** Runs a generated custody scenario (moveCreditIn, moveCreditOut). */
    OpexEngine.Outcome move(OpexEngine e, String scenario, String name, String asset, String amount, String reference) throws Exception {
        OpexEngine.Outcome out = custody(e, scenario, name, asset, amount, reference);
        if (out.accepted()) funded.merge(asset, scenario.equals("moveCreditOut") ? new BigDecimal(amount).negate() : new BigDecimal(amount), BigDecimal::add);
        return out;
    }

    private BigDecimal ownBalance(OpexEngine e, String account) { return e.balance(account); }

    /** Places a limit order through the generated submitBuy / submitSell scenarios (matching runs hosted, scheduled after the entry). */
    OpexEngine.Outcome place(OpexEngine e, String name, String side, BigDecimal price, BigDecimal qty, String tif, boolean seeding) throws Exception {
        boolean buy = side.equals("BUY");
        String pay = buy ? quote : base, receive = buy ? base : quote;
        long no = e.nextAcceptNo();
        String orderId = "OX" + no;
        var fields = new HashMap<String, Object>();
        fields.put("orderId", orderId);
        fields.put("acceptNo", no);
        fields.put("acceptTs", System.currentTimeMillis());
        fields.put("quantity", qty);
        fields.put("orderType", "LIMIT");
        fields.put("tif", tif);
        fields.put("price", price);
        Object request = OpexEngine.value("OrderRequest", fields);
        Object settlement = OpexEngine.value("Settlement", Map.of());
        String payAccount = account(name, pay), receiveAccount = account(name, receive);
        var balances = e.balances(List.of(payAccount, receiveAccount));
        OpexEngine.set(settlement, "Receive", e.position(receiveAccount, trader(name), balances.get(receiveAccount)));
        Object rates = OpexEngine.value("TraderContract", Map.of("makerRate", BigDecimal.ZERO, "takerRate", BigDecimal.ZERO));
        Object payPosition = e.position(payAccount, trader(name), balances.get(payAccount));
        String diagnostic;
        Object report;
        try (var schedules = e.schedules()) {
            diagnostic = e.execute(buy ? "submitBuy" : "submitSell", "request", request, "rates", rates, "market", e.book, "config", e.config,
                    "pay", payPosition, "settlement", settlement);
            report = schedules.result(OpexEngine.DOMAIN, "report", OpexEngine.model("MatchReport"));
        }
        ObjectNode envelope = MAPPER.createObjectNode();
        envelope.put("side", side).put("price", plain(price)).put("quantity", plain(qty)).put("tif", tif).put("trader", trader(name));
        if (!diagnostic.isEmpty()) return new OpexEngine.Outcome(false, diagnostic, envelope, MAPPER.createObjectNode());
        orderCount++;
        long time = System.currentTimeMillis();
        meta.put(orderId, new OrderMeta(time, trader(name), side, price, qty, tif));
        seqOf.put(orderId, no);
        ObjectNode ticket = MAPPER.createObjectNode().put("orderId", orderId);
        ArrayNode fillRows = ticket.putArray("fills");
        BigDecimal executed = BigDecimal.ZERO;
        for (Object fill : OpexEngine.members(report, "Fills")) {
            String bid = OpexEngine.get(fill, "BidId").toString(), ask = OpexEngine.get(fill, "AskId").toString();
            BigDecimal fillPrice = new BigDecimal(OpexEngine.get(fill, "Price").toString()), quantity = new BigDecimal(OpexEngine.get(fill, "Quantity").toString());
            BigDecimal buyerFee = new BigDecimal(OpexEngine.get(fill, "BuyerFee").toString()), sellerFee = new BigDecimal(OpexEngine.get(fill, "SellerFee").toString());
            String makerOrder = bid.equals(orderId) ? ask : bid;
            executed = executed.add(quantity);
            filled.merge(bid, quantity, BigDecimal::add);
            filled.merge(ask, quantity, BigDecimal::add);
            BigDecimal fee = buy ? buyerFee : sellerFee;
            tradeCount++;
            if (trades.size() >= MAX_TRADES) trades.removeFirst();
            ObjectNode t = MAPPER.createObjectNode();
            t.put("seq", tradeCount).put("time", java.time.LocalTime.now().withNano(0).toString()).put("price", plain(fillPrice)).put("quantity", plain(quantity))
                    .put("amount", plain(fillPrice.multiply(quantity))).put("takerSide", side).put("taker", name).put("takerOrder", orderId)
                    .put("makerOrder", makerOrder).put("fee", plain(fee) + " " + (buy ? base : quote)).put("feeValue", plain(fee))
                    .put("feeAsset", buy ? base : quote).put("timeMs", System.currentTimeMillis());
            trades.addLast(t);
            fillRows.addObject().put("price", plain(fillPrice)).put("quantity", plain(quantity)).put("makerOrderId", makerOrder);
        }
        for (Object canceled : OpexEngine.members(report, "Canceled")) closed.put(OpexEngine.get(canceled, "OrderId").toString(), "CANCELED");
        for (Object killed : OpexEngine.members(report, "Killed")) closed.put(OpexEngine.get(killed, "OrderId").toString(), "CANCELED");
        // an order that is fully filled leaves the book
        BigDecimal done = filled.getOrDefault(orderId, BigDecimal.ZERO);
        String status = closed.getOrDefault(orderId, done.compareTo(qty) >= 0 ? "FILLED" : done.signum() > 0 ? "PARTIALLY_FILLED" : "NEW");
        ticket.put("status", status);
        ObjectNode response = MAPPER.createObjectNode();
        response.set("ticket", ticket);
        return new OpexEngine.Outcome(true, "", envelope, response);
    }

    ObjectNode cancel(OpexEngine e, String name, String orderId) throws Exception {
        return outcome(cancelOutcome(e, name, orderId));
    }

    OpexEngine.Outcome cancelOutcome(OpexEngine e, String name, String orderId) throws Exception {
        OrderMeta m = meta.get(orderId);
        ObjectNode envelope = MAPPER.createObjectNode();
        envelope.put("orderId", orderId).put("trader", trader(name));
        if (m == null) return new OpexEngine.Outcome(false, "ORDER_UNKNOWN", envelope, MAPPER.createObjectNode());
        Object cancellation = OpexEngine.value("CancelRequest", Map.of("orderId", orderId, "side", m.side(), "price", m.price(), "trader", trader(name)));
        Object ticket = OpexEngine.value("CancelTicket", Map.of());
        String diagnostic = e.execute("submitCancel", "cancellation", cancellation, "market", e.book, "ticket", ticket);
        if (diagnostic.isEmpty() && !orderId.equals(OpexEngine.get(ticket, "Cancelled"))) diagnostic = "ORDER_UNKNOWN";
        if (diagnostic.isEmpty()) closed.put(orderId, "CANCELED");
        return new OpexEngine.Outcome(diagnostic.isEmpty(), diagnostic, envelope, MAPPER.createObjectNode());
    }

    /** House deposit through the S++ depositHouse scenario (no allowance: the credits can never leave). */
    ObjectNode funds(OpexEngine e, String name, String asset, String amount, boolean deposit) throws Exception {
        if (!deposit) throw new IllegalArgumentException("withdrawals are not offered");
        OpexEngine.Outcome out = custody(e, "depositHouse", name, asset, amount, "dep|" + trader(name) + "|" + asset + "|" + System.nanoTime());
        if (out.accepted()) funded.merge(asset, new BigDecimal(amount), BigDecimal::add);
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

    /** Orders of this market as rows for the web layer: live ones from the host's book, closed ones from the display history. */
    List<ObjectNode> orderRows(OpexEngine e, boolean liveOnly) throws Exception {
        List<ObjectNode> live = e.book();
        for (ObjectNode o : live) {
            BigDecimal remaining = new BigDecimal(o.path("remaining").asText());
            OrderMeta m = meta.get(o.path("orderid").asText());
            BigDecimal done = filled.getOrDefault(o.path("orderid").asText(), BigDecimal.ZERO);
            o.put("filled", plain(done)).put("status", done.signum() > 0 ? "PARTIALLY_FILLED" : "NEW").put("live", "true");
            if (m != null && o.path("owner").asText().isEmpty()) o.put("owner", m.owner());
        }
        if (liveOnly) return live;
        List<ObjectNode> all = new ArrayList<>();
        java.util.Set<String> liveIds = new java.util.HashSet<>();
        for (ObjectNode o : live) liveIds.add(o.path("orderid").asText());
        for (var en : meta.entrySet()) {
            if (liveIds.contains(en.getKey())) continue;
            OrderMeta m = en.getValue();
            BigDecimal done = filled.getOrDefault(en.getKey(), BigDecimal.ZERO);
            String status = closed.containsKey(en.getKey()) ? closed.get(en.getKey()) : done.compareTo(m.origQty()) >= 0 ? "FILLED" : "FILLED";
            ObjectNode o = MAPPER.createObjectNode().put("orderid", en.getKey()).put("seq", seqOf.getOrDefault(en.getKey(), 0L)).put("owner", m.owner())
                    .put("side", m.side()).put("price", plain(m.price())).put("remaining", plain(m.origQty().subtract(done).max(BigDecimal.ZERO)))
                    .put("filled", plain(done)).put("status", status).put("live", "false").put("held", "0");
            all.add(o);
        }
        all.addAll(live);
        all.sort(Comparator.comparingLong(o -> o.path("seq").asLong()));
        return all;
    }

    /** Current book depth, live orders, balances and conservation check, read from the host. */
    ObjectNode state(OpexEngine e) throws Exception {
        ObjectNode s = MAPPER.createObjectNode();
        List<ObjectNode> live = e.book();
        TreeMap<BigDecimal, BigDecimal[]> bids = new TreeMap<>(Comparator.reverseOrder()), asks = new TreeMap<>();
        for (ObjectNode o : live) {
            BigDecimal price = new BigDecimal(o.path("price").asText()), rem = new BigDecimal(o.path("remaining").asText());
            var side = o.path("side").asText().equals("BUY") ? bids : asks;
            side.computeIfAbsent(price, k -> new BigDecimal[] {BigDecimal.ZERO, BigDecimal.ZERO});
            side.get(price)[0] = side.get(price)[0].add(rem);
            side.get(price)[1] = side.get(price)[1].add(BigDecimal.ONE);
        }
        s.set("bids", levels(bids, (int) depthRows));
        s.set("asks", levels(asks, (int) depthRows));
        ArrayNode mine = s.putArray("orders");
        Map<String, BigDecimal> reserved = new TreeMap<>();
        for (ObjectNode o : live) {
            String owner = o.path("owner").asText().substring(sid.length() + 1);
            BigDecimal held = new BigDecimal(o.path("held").asText());
            boolean buy = o.path("side").asText().equals("BUY");
            reserved.merge(owner + "|" + (buy ? quote : base), held, BigDecimal::add);
            if (!owner.equals("market-maker")) {
                mine.addObject().put("orderId", o.path("orderid").asText()).put("owner", owner).put("side", o.path("side").asText())
                        .put("price", plain(new BigDecimal(o.path("price").asText()))).put("remaining", plain(new BigDecimal(o.path("remaining").asText())))
                        .put("status", "NEW");
            }
        }
        ObjectNode balances = s.putObject("balances");
        Map<String, BigDecimal> totals = new TreeMap<>();
        List<String> traders = new ArrayList<>(worldTraders);
        List<String> assets = List.of("CREDIT", "CONV", "JOY");
        List<String> accounts = new ArrayList<>();
        for (String t : traders) for (String asset : assets) accounts.add(account(t, asset));
        var available = e.balances(accounts);
        for (String t : traders) {
            ObjectNode b = balances.putObject(t);
            for (String asset : assets) {
                BigDecimal avail = available.getOrDefault(account(t, asset), BigDecimal.ZERO);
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
}
