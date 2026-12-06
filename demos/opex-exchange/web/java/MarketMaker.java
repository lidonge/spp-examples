package demo.opexweb;

import com.fasterxml.jackson.databind.node.ObjectNode;
import java.math.BigDecimal;
import java.math.MathContext;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.List;

/**
 * The house market maker: an ordinary trader named {@code market-maker} that places and cancels limit orders through the same
 * generated scenarios as every user. Nothing in the exchange logic knows about it. Its inventory is deposited once through the S++
 * custody deposit flow; its CREDIT never counts as moved in, so under the credit-out rule it can never leave the demo.
 * All parameters come from MM_* environment variables.
 */
final class MarketMaker {
    static final String NAME = "market-maker";

    /** Configuration, read once. */
    record Config(BigDecimal startCredit, BigDecimal startJoy, BigDecimal refPrice, int levels, BigDecimal stepPct, BigDecimal spreadPct,
                  BigDecimal sizeCredit, long intervalMs, BigDecimal maxDriftPctPerMin, BigDecimal smooth, BigDecimal lowFraction) {
        static Config fromEnvironment() {
            return new Config(dec("MM_START_CREDIT", "1000000"), dec("MM_START_JOY", "1000000000"), dec("MM_REF_PRICE", "1000"),
                    dec("MM_LEVELS", "10").intValue(), dec("MM_STEP_PCT", "0.1"), dec("MM_SPREAD_PCT", "0.2"), dec("MM_SIZE_CREDIT", "20"),
                    dec("MM_INTERVAL_MS", "2000").longValue(), dec("MM_MAX_DRIFT_PCT_PER_MIN", "2"), dec("MM_SMOOTH", "0.3"), dec("MM_LOW_FRACTION", "0.10"));
        }
        private static BigDecimal dec(String name, String dflt) { return new BigDecimal(System.getenv().getOrDefault(name, dflt)); }
    }

    private final Exchange x;
    private final OpexEngine engine;
    private final Object lock;
    private final Config cfg;
    private BigDecimal mid, anchor;
    private long anchorAt = System.currentTimeMillis(), lastSeenTrade;

    MarketMaker(Exchange x, OpexEngine engine, Object lock, Config cfg) {
        this.x = x;
        this.engine = engine;
        this.lock = lock;
        this.cfg = cfg;
        this.mid = this.anchor = cfg.refPrice();
        ObjectNode last = x.trades.peekLast(); // after a restart, carry on from the last traded price
        if (last != null) { this.mid = this.anchor = new BigDecimal(last.path("price").asText()); lastSeenTrade = last.path("seq").asLong(); }
    }

    Config config() { return cfg; }

    BigDecimal mid() { synchronized (lock) { return mid; } }

    void start() {
        var t = java.util.concurrent.Executors.newSingleThreadScheduledExecutor(r -> { Thread th = new Thread(r, "market-maker"); th.setDaemon(true); return th; });
        t.scheduleWithFixedDelay(this::refreshSafely, 0, cfg.intervalMs(), java.util.concurrent.TimeUnit.MILLISECONDS);
    }

    void refreshSafely() {
        try { refresh(); } catch (Exception e) { e.printStackTrace(); }
    }

    /**
     * Re-quotes around the smoothed, drift-bounded mid price: cancels the live quotes and places a fresh ladder. When the new ladder
     * is identical to the live one nothing is cancelled, so an idle market does not churn the order table.
     */
    void refresh() throws Exception {
        synchronized (lock) {
            String owner = x.trader(NAME);
            List<ObjectNode> mine = new ArrayList<>();
            BigDecimal heldCredit = BigDecimal.ZERO, heldJoy = BigDecimal.ZERO;
            for (ObjectNode o : engine.orders(x.symbol, true)) {
                if (!o.path("owner").asText().equals(owner)) continue;
                mine.add(o);
                BigDecimal held = engine.held(x.symbol, o.path("seq").asLong());
                if (o.path("side").asText().equals("SELL")) heldCredit = heldCredit.add(held); else heldJoy = heldJoy.add(held);
            }
            long now = System.currentTimeMillis();
            ObjectNode last = x.trades.peekLast();
            if (last != null && last.path("seq").asLong() != lastSeenTrade) {
                lastSeenTrade = last.path("seq").asLong();
                BigDecimal px = new BigDecimal(last.path("price").asText());
                mid = mid.add(px.subtract(mid).multiply(cfg.smooth()));
            }
            if (now - anchorAt > 60_000) { anchor = mid; anchorAt = now; }
            BigDecimal bound = cfg.maxDriftPctPerMin().movePointLeft(2);
            mid = mid.max(anchor.multiply(BigDecimal.ONE.subtract(bound))).min(anchor.multiply(BigDecimal.ONE.add(bound)));

            BigDecimal credit = engine.balance(x.account(NAME, "CREDIT")).add(heldCredit), joy = engine.balance(x.account(NAME, "JOY")).add(heldJoy);
            // Top up a low inventory through the S++ custody deposit (house account; both assets are demo-only for the maker).
            if (credit.compareTo(cfg.startCredit().multiply(cfg.lowFraction())) < 0) credit = refill("CREDIT", cfg.startCredit(), credit);
            if (joy.compareTo(cfg.startJoy().multiply(cfg.lowFraction())) < 0) joy = refill("JOY", cfg.startJoy(), joy);
            // Inventory skew: quote less on the side whose asset is scarce (by value at the mid price).
            BigDecimal creditValue = credit.multiply(mid), total = creditValue.add(joy);
            BigDecimal w = total.signum() == 0 ? new BigDecimal("0.5") : creditValue.divide(total, 6, RoundingMode.HALF_UP);
            BigDecimal sellFactor = w.multiply(BigDecimal.TWO).min(new BigDecimal("1.5")).max(new BigDecimal("0.1"));
            BigDecimal buyFactor = BigDecimal.ONE.subtract(w).multiply(BigDecimal.TWO).min(new BigDecimal("1.5")).max(new BigDecimal("0.1"));
            BigDecimal half = cfg.spreadPct().movePointLeft(2).divide(BigDecimal.TWO), step = cfg.stepPct().movePointLeft(2);
            List<String[]> want = new ArrayList<>();
            for (int i = 0; i < cfg.levels(); i++) {
                BigDecimal k = BigDecimal.ONE.add(step).pow(i);
                BigDecimal ask = mid.multiply(BigDecimal.ONE.add(half)).multiply(k).setScale(2, RoundingMode.HALF_UP);
                BigDecimal bid = mid.multiply(BigDecimal.ONE.subtract(half)).divide(k, MathContext.DECIMAL64).setScale(2, RoundingMode.HALF_UP);
                BigDecimal sq = cfg.sizeCredit().multiply(sellFactor).setScale(2, RoundingMode.HALF_UP), bq = cfg.sizeCredit().multiply(buyFactor).setScale(2, RoundingMode.HALF_UP);
                if (sq.signum() > 0) want.add(new String[] {"SELL", ask.toPlainString(), sq.toPlainString()});
                if (bq.signum() > 0) want.add(new String[] {"BUY", bid.toPlainString(), bq.toPlainString()});
            }
            if (same(mine, want)) return;
            for (ObjectNode o : mine) x.cancelOutcome(engine, NAME, o.path("orderid").asText());
            for (String[] q : want) quote(q[0], new BigDecimal(q[1]), new BigDecimal(q[2]));
            engine.trimClosed(x.symbol, 5000);
        }
    }

    /** Deposits the shortfall back to the starting inventory and logs it; returns the new inventory. */
    private BigDecimal refill(String asset, BigDecimal start, BigDecimal have) throws Exception {
        BigDecimal amount = start.subtract(have).setScale(2, RoundingMode.DOWN);
        ObjectNode r = x.funds(engine, NAME, asset, amount.toPlainString(), true);
        System.err.println("market-maker: refilled " + amount.toPlainString() + " " + asset + " (inventory was " + have.toPlainString() + ") accepted=" + r.path("accepted").asBoolean());
        return r.path("accepted").asBoolean() ? start : have;
    }

    private static boolean same(List<ObjectNode> live, List<String[]> want) {
        if (live.size() != want.size()) return false;
        List<String> a = new ArrayList<>(), b = new ArrayList<>();
        for (ObjectNode o : live) a.add(o.path("side").asText() + "|" + new BigDecimal(o.path("price").asText()).stripTrailingZeros().toPlainString()
                + "|" + new BigDecimal(o.path("remaining").asText()).stripTrailingZeros().toPlainString());
        for (String[] q : want) b.add(q[0] + "|" + new BigDecimal(q[1]).stripTrailingZeros().toPlainString() + "|" + new BigDecimal(q[2]).stripTrailingZeros().toPlainString());
        java.util.Collections.sort(a);
        java.util.Collections.sort(b);
        return a.equals(b);
    }

    private void quote(String side, BigDecimal price, BigDecimal qty) throws Exception {
        if (qty.signum() <= 0 || price.signum() <= 0) return;
        OpexEngine.Outcome o = x.place(engine, NAME, side, price, qty, "GTC", true);
        if (!o.accepted()) System.err.println("market-maker: " + side + " " + qty + "@" + price + " rejected " + o.diagnostic());
    }
}
