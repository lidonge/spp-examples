import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import java.math.BigDecimal;
import java.sql.*;
import java.util.*;

/** Single-thread timing: one resting order + one crossing order + closeBooks (one trade) per cycle, via generated scenarios. Not a test. */
public final class XPerf {
    public static void main(String[] a) throws Exception {
        int warm = Integer.parseInt(a[1]), n = Integer.parseInt(a[2]);
        if (a[0].equals("floor")) { floor(warm, n); return; }
        var ds = new DriverManagerJdbcDataSource("org.h2.Driver", XRunner.URL, null, null);
        XRunner.rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, XRunner.M, ignored -> null);
        GeneratedApplicationDeployment.install(XRunner.rt, "xcoreApp");
        XRunner.insert("Market", "X", Map.of("symbol", "X", "baseScaleK", 1L, "quoteScaleK", 1L, "takerFee", 0L, "makerFee", 0L));
        XRunner.seed("Market.fees", "X", BigDecimal.ZERO);
        XRunner.open(1, "BASE", new BigDecimal("1000000000")); XRunner.open(1, "QUOTE", new BigDecimal("1000000000"));
        XRunner.open(2, "BASE", new BigDecimal("1000000000")); XRunner.open(2, "QUOTE", new BigDecimal("1000000000"));
        long t0 = 0; int bad = 0; long id = 0; XRunner.next = 0;
        for (int i = 0; i < warm + n; i++) {
            if (i == warm) t0 = System.nanoTime();
            for (int side = 0; side < 2; side++) {
                Map<String, Object> cmd = new HashMap<>(Map.of("symbol", "X", "orderId", ++id, "uid", side == 0 ? 1L : 2L, "seq", ++XRunner.next, "live", true));
                cmd.putAll(Map.of("side", side == 0 ? "ASK" : "BID", "kind", "GTC", "price", 10L, "reserve", side == 0 ? 0L : 12L, "size", 1L));
                var env = XRunner.envelope("cmd", cmd, "market", Map.of(), "pay", Map.of(), "receive", Map.of(), "placed", List.of());
                String code = XRunner.run("placeOrder", env);
                if (code.equals("SUCCESS")) code = XRunner.close(new ArrayList<>());
                if (!code.equals("SUCCESS")) bad++;
            }
        }
        long dt = System.nanoTime() - t0;
        System.out.println("RESULT mode=" + a[0] + " cycles=" + n + " ns/order=" + (dt / (2L * n)) + " ns/cycle=" + (dt / n) + " failures=" + bad);
        System.exit(0);
    }

    /** floor: same semantics in hand-written JDBC on H2 mem: place = insert order + lock pay position + hold + journal; close = lock+update 2 orders, 4 position updates, 4 journal rows. */
    static void floor(int warm, int n) throws Exception {
        try (Connection c = DriverManager.getConnection("jdbc:h2:mem:xfloor;DB_CLOSE_DELAY=-1")) {
            c.setAutoCommit(false);
            try (Statement s = c.createStatement()) {
                s.execute("create table pos(id varchar(32) primary key, val bigint not null)");
                s.execute("create table ord(seq bigint primary key, side varchar(4), live boolean, price bigint, uid bigint, size bigint)");
                s.execute("create index ordb on ord(side, live, price)");
                s.execute("create table j(id varchar(64) primary key, src varchar(32), dst varchar(32), amt bigint)");
                s.execute("insert into pos values ('1B',1000000000),('1Q',1000000000),('2B',1000000000),('2Q',1000000000),('H',0)");
                c.commit();
            }
            PreparedStatement lock = c.prepareStatement("select val from pos where id=? for update");
            PreparedStatement upd = c.prepareStatement("update pos set val=val+? where id=?");
            PreparedStatement ins = c.prepareStatement("insert into ord values (?,?,?,?,?,?)");
            PreparedStatement jr = c.prepareStatement("insert into j values (?,?,?,?)");
            PreparedStatement sel = c.prepareStatement("select seq, size from ord where side=? and live=true and price=? order by seq limit 1 for update");
            PreparedStatement kill = c.prepareStatement("update ord set live=false where seq=?");
            long t0 = 0, jid = 0, seq = 0;
            for (int i = 0; i < warm + n; i++) {
                if (i == warm) t0 = System.nanoTime();
                // place ASK (hold 1 base)
                lock.setString(1, "1B"); lock.executeQuery().close();
                ins.setLong(1, ++seq); ins.setString(2, "ASK"); ins.setBoolean(3, true); ins.setLong(4, 10); ins.setLong(5, 1); ins.setLong(6, 1); ins.executeUpdate();
                upd.setLong(1, -1); upd.setString(2, "1B"); upd.executeUpdate();
                jr.setString(1, "j" + (++jid)); jr.setString(2, "1B"); jr.setString(3, "H"); jr.setLong(4, 1); jr.executeUpdate();
                upd.setLong(1, 1); upd.setString(2, "H"); upd.executeUpdate();
                c.commit();
                // close (nothing crosses yet): book read
                sel.setString(1, "BID"); sel.setLong(2, 10); sel.executeQuery().close(); c.commit();
                // place BID (hold 12 quote)
                lock.setString(1, "2Q"); lock.executeQuery().close();
                ins.setLong(1, ++seq); ins.setString(2, "BID"); ins.setBoolean(3, true); ins.setLong(4, 10); ins.setLong(5, 2); ins.setLong(6, 1); ins.executeUpdate();
                upd.setLong(1, -12); upd.setString(2, "2Q"); upd.executeUpdate();
                jr.setString(1, "j" + (++jid)); jr.setString(2, "2Q"); jr.setString(3, "H"); jr.setLong(4, 12); jr.executeUpdate();
                upd.setLong(1, 12); upd.setString(2, "H"); upd.executeUpdate();
                c.commit();
                // close: match the two, settle 4 positions
                long ask; long bid;
                sel.setString(1, "ASK"); try (var r = sel.executeQuery()) { r.next(); ask = r.getLong(1); }
                sel.setString(1, "BID"); try (var r = sel.executeQuery()) { r.next(); bid = r.getLong(1); }
                kill.setLong(1, ask); kill.executeUpdate(); kill.setLong(1, bid); kill.executeUpdate();
                String[][] legs = {{"H","2B","1"},{"H","1Q","10"},{"H","2Q","2"}};
                for (String[] l : legs) { lock.setString(1, l[1]); lock.executeQuery().close();
                    upd.setLong(1, Long.parseLong(l[2])); upd.setString(2, l[1]); upd.executeUpdate();
                    upd.setLong(1, -Long.parseLong(l[2])); upd.setString(2, "H"); upd.executeUpdate();
                    jr.setString(1, "j" + (++jid)); jr.setString(2, "H"); jr.setString(3, l[1]); jr.setLong(4, Long.parseLong(l[2])); jr.executeUpdate(); }
                c.commit();
            }
            long dt = System.nanoTime() - t0;
            System.out.println("RESULT mode=floor cycles=" + n + " ns/order=" + (dt / (2L * n)) + " ns/cycle=" + (dt / n));
        }
    }
}
