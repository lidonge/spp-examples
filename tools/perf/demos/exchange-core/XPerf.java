import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import java.math.BigDecimal;
import java.util.*;
import perf.DemoBench;

/**
 * exchange-core scenario: order entry and matching in one market through the generated scenes placeOrder and closeBooks.
 * An operation is one order: even operations rest an ASK, odd operations enter a crossing BID that trades against it
 * (one trade, settlement of four positions, per two operations). Orders per second. Default package, as XRunner,
 * whose package-private helpers it uses. PostgreSQL URL comes from the PHY (tools/perf rewrites it) and PG_URL.
 */
public final class XPerf implements DemoBench.Workload {
    long id, op;
    @Override public String demo() { return "exchange-core"; }
    @Override public String scenario() { return "placeOrder + closeBooks (one order per op, one trade per two orders)"; }
    @Override public void setup() throws Exception {
        var ds = new DriverManagerJdbcDataSource("org.postgresql.Driver", System.getenv("PG_URL"), null, null);
        XRunner.rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, XRunner.M, ignored -> null);
        GeneratedApplicationDeployment.install(XRunner.rt, "xcoreApp");
        XRunner.insert("Market", "X", Map.of("symbol", "X", "baseScaleK", 1L, "quoteScaleK", 1L, "takerFee", 0L, "makerFee", 0L));
        XRunner.seed("Market.fees", "X", BigDecimal.ZERO);
        BigDecimal big = new BigDecimal("1000000000000000");
        for (long uid = 1; uid <= 2; uid++) { XRunner.open(uid, "BASE", big); XRunner.open(uid, "QUOTE", big); }
        XRunner.next = 0;
    }
    @Override public DemoBench.Op[] prepare(int n) {
        DemoBench.Op[] ops = new DemoBench.Op[n];
        for (int i = 0; i < n; i++) {
            boolean ask = (op++ & 1) == 0;
            long oid = ++id;
            ops[i] = () -> {
                Map<String, Object> cmd = new HashMap<>(Map.of("symbol", "X", "orderId", oid, "uid", ask ? 1L : 2L, "seq", ++XRunner.next, "live", true));
                cmd.putAll(Map.of("side", ask ? "ASK" : "BID", "kind", "GTC", "price", 10L, "reserve", ask ? 0L : 12L, "size", 1L));
                var env = XRunner.envelope("cmd", cmd, "market", Map.of(), "pay", Map.of(), "receive", Map.of(), "placed", List.of());
                String code = XRunner.run("placeOrder", env);
                if (code.equals("SUCCESS")) code = XRunner.close(new ArrayList<>());
                if (!code.equals("SUCCESS")) throw new IllegalStateException(code);
            };
        }
        return ops;
    }
    @Override public String verify() {
        // conservation: both users together still own exactly what they started with
        BigDecimal big = new BigDecimal("1000000000000000"), base = XRunner.bal(1, "BASE").add(XRunner.bal(2, "BASE")), quote = XRunner.bal(1, "QUOTE").add(XRunner.bal(2, "QUOTE"));
        long open = op & 1;  // an odd count leaves one resting ask holding its size
        return base.add(BigDecimal.valueOf(open)).compareTo(big.multiply(BigDecimal.TWO)) == 0 && quote.compareTo(big.multiply(BigDecimal.TWO)) == 0 ? null
                : "balances base=" + base + " quote=" + quote;
    }
    public static void main(String[] a) throws Exception { System.exit(DemoBench.run(new XPerf())); }
}
