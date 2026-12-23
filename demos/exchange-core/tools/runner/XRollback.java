import com.fasterxml.jackson.databind.JsonNode;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.TechnicalHydration;
import com.servpp.service.test.GeneratedApp;
import java.math.BigDecimal;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

/** A-536 rollback probe: an entry thread, a cancel/reduce thread and the matcher run at once on one book. A cancel or
 *  reduce that lands between a round's match and its settlement must make the round fail; the matcher runs it again.
 *  At the end: value conserved per currency, no negative left or hold, every acknowledged cancel left its order out of
 *  the book, every resting order holds exactly left * unit. args: rounds (default 2000). Exit 1 on any failure.
 *  Build: javac -cp "$(cat .scratch/gen/classpath)" -d .scratch/rb tools/runner/XRollback.java tools/runner/XRunner.java */
public final class XRollback {
    static final AtomicLong seq = new AtomicLong(), ids = new AtomicLong(1000);
    static final Set<Long> cancelled = ConcurrentHashMap.newKeySet();
    static final List<Long> placed = new CopyOnWriteArrayList<>();
    static final ConcurrentHashMap<String, AtomicInteger> codes = new ConcurrentHashMap<>();
    static volatile boolean stop;
    static final Semaphore entries = new Semaphore(0), changes = new Semaphore(0);
    static int failures;

    public static void main(String[] a) throws Exception {
        int rounds = a.length > 0 ? Integer.parseInt(a[0]) : 2000;
        var ds = new DriverManagerJdbcDataSource("org.h2.Driver", XRunner.URL, null, null);
        try (var con = ds.getConnection(); var st = con.createStatement()) { st.execute("DROP ALL OBJECTS"); }
        XRunner.rt = GeneratedApp.boot(ds, XRunner.M);
        XRunner.rt.install("xcoreApp");
        XRunner.insert("Market", "X", Map.of("symbol", "X", "baseScaleK", 1L, "quoteScaleK", 1L, "takerFee", 1L, "makerFee", 1L));
        XRunner.seed("Market.fees", "X", BigDecimal.ZERO);
        int users = 20;
        for (long u = 1; u <= users; u++) { XRunner.open(u, "BASE", new BigDecimal(10_000_000)); XRunner.open(u, "QUOTE", new BigDecimal(1_000_000_000)); }
        BigDecimal[] before = totals(users);
        var rnd = new Random(536);
        for (int i = 0; i < 200; i++) {   // a resting book: asks 101..150, bids 50..99
            place(1 + rnd.nextInt(users), "ASK", 101 + rnd.nextInt(50), 1 + rnd.nextInt(20));
            place(1 + rnd.nextInt(users), "BID", 50 + rnd.nextInt(50), 1 + rnd.nextInt(20));
        }
        must("first round", XRunner.close(new ArrayList<>()));
        var pool = Executors.newFixedThreadPool(2);
        var entry = pool.submit(() -> { var r = new Random(1); while (!stop) { if (!entries.tryAcquire(10, TimeUnit.MILLISECONDS)) continue;   // entry: mostly resting orders, some crossing
            boolean bid = r.nextBoolean();
            int price = r.nextInt(10) == 0 ? (bid ? 120 : 80) : (bid ? 50 + r.nextInt(50) : 101 + r.nextInt(50));
            place(1 + r.nextInt(users), bid ? "BID" : "ASK", price, 1 + r.nextInt(20)); } return null; });
        var cancels = pool.submit(() -> { var r = new Random(2); long n = 0; while (!stop) { if (!changes.tryAcquire(10, TimeUnit.MILLISECONDS)) continue;   // cancel / reduce near the touch
            if (placed.isEmpty()) continue;
            long id = placed.get(placed.size() - 1 - r.nextInt(Math.min(placed.size(), 400)));
            long uid = id >>> 40;
            Map<String, Object> cmd = new HashMap<>(Map.of("symbol", "X", "orderId", id, "uid", uid, "seq", seq.incrementAndGet(), "live", true));
            String code;
            if (n++ % 3 == 0) { cmd.put("size", 1L + r.nextInt(5)); code = XRunner.run("reduceOrder", XRunner.envelope("cmd", cmd, "rest", Map.of(), "report", Map.of())); count("reduce " + code); }
            else { code = XRunner.run("cancelOrder", XRunner.envelope("cmd", cmd, "rest", Map.of(), "report", Map.of())); count("cancel " + code); if (code.equals("SUCCESS")) cancelled.add(id); }
            } return null; });
        long attempts = 0, rollbacks = 0, t0 = System.nanoTime();
        for (int i = 0; i < rounds; i++) {
            entries.release(20); changes.release(10);   // per round: 20 entries, 10 cancels or reduces, arriving while the matcher runs
            while (true) {
                attempts++;
                String code = XRunner.close(new ArrayList<>());
                if (code.equals("SUCCESS")) break;
                rollbacks++; count("round " + code);
            }
        }
        long nanos = System.nanoTime() - t0;
        stop = true; entry.get(); cancels.get(); pool.shutdown();
        must("last round", XRunner.close(new ArrayList<>()));
        BigDecimal[] after = totals(users);
        expect("BASE conserved", XRunner.plain(after[0]), XRunner.plain(before[0]));
        expect("QUOTE conserved", XRunner.plain(after[1]), XRunner.plain(before[1]));
        int live = 0;
        for (JsonNode o : rows()) {
            long left = o.get("left").asLong(); BigDecimal hold = hold(o); boolean isLive = o.get("live").asBoolean();
            if (left < 0) fail("negative left " + o);
            if (hold.signum() < 0) fail("negative hold " + o);
            if (isLive) { live++; if (hold.compareTo(BigDecimal.valueOf(left * o.get("unit").asLong())) != 0) fail("hold != left * unit " + o + " hold " + hold); }
            else if (hold.signum() != 0) fail("closed order still holds " + o + " hold " + hold);
            if (isLive && cancelled.contains(o.get("orderId").asLong())) fail("cancelled order back in the book " + o);
        }
        System.out.printf("rounds %d  attempts %d  rollbacks %d  (%.1f per 1000 rounds)  orders placed %d  live %d  matcher %.0f rounds/s%n",
                rounds, attempts, rollbacks, 1000.0 * rollbacks / rounds, placed.size(), live, 1e9 * attempts / nanos);
        new TreeMap<>(codes).forEach((k, v) -> System.out.println("  " + k + ": " + v));
        System.out.println("failures " + failures);
        System.exit(failures == 0 ? 0 : 1);
    }

    static void place(long uid, String side, long price, long size) throws Exception {
        long id = (uid << 40) | ids.incrementAndGet();
        Map<String, Object> cmd = new HashMap<>(Map.of("symbol", "X", "orderId", id, "uid", uid, "seq", seq.incrementAndGet(), "live", true,
                "side", side, "kind", "GTC", "price", price, "reserve", side.equals("BID") ? price : 0L, "size", size));
        String code = XRunner.run("placeOrder", XRunner.envelope("cmd", cmd, "market", Map.of(), "pay", Map.of(), "receive", Map.of(), "placed", List.of()));
        count("place " + code);
        if (code.equals("SUCCESS")) placed.add(id);
    }

    static void count(String k) { codes.computeIfAbsent(k.length() > 90 ? k.substring(0, 90) : k, x -> new AtomicInteger()).incrementAndGet(); }
    static void must(String what, String code) { if (!code.equals("SUCCESS")) fail(what + ": " + code); }
    static void fail(String what) { failures++; if (failures < 20) System.out.println("FAIL " + what); }
    static void expect(String what, String got, String want) { if (got.equals(want)) System.out.println("ok   " + what + ": " + got); else fail(what + ": got " + got + ", want " + want); }

    static List<JsonNode> rows() throws Exception {
        Class<?> t = XRunner.model("Order");
        List<JsonNode> out = new ArrayList<>();
        for (Object row : TechnicalHydration.run(() -> XRunner.rt.repository().findAll("Order", t))) out.add(XRunner.M.valueToTree(row));
        return out;
    }
    static BigDecimal hold(JsonNode o) { return XRunner.value("Order.hold", String.valueOf(o.get("seq").asLong())); }
    static BigDecimal[] totals(int users) throws Exception {
        BigDecimal base = BigDecimal.ZERO, quote = XRunner.value("Market.fees", "X");
        for (long u = 1; u <= users; u++) { base = base.add(XRunner.bal(u, "BASE")); quote = quote.add(XRunner.bal(u, "QUOTE")); }
        for (JsonNode o : rows()) if (o.get("side").asText().equals("ASK")) base = base.add(hold(o)); else quote = quote.add(hold(o));
        return new BigDecimal[]{base, quote};
    }
}
