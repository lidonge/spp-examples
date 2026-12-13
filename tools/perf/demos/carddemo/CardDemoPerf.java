import com.fasterxml.jackson.databind.ObjectMapper;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import demo.carddemo.carddemo.model.*;
import java.math.BigDecimal;
import java.sql.*;
import java.util.*;
import javax.sql.DataSource;
import perf.DemoBench;

/**
 * carddemo scenario: carddemo.postCardTransaction (CBTRN02C posting: decide the posting from the card and account facts,
 * then post it as quantum transfers on 8 positions of 4 attributes), one transaction on a random one of 10,000 accounts
 * per operation. Role rows and positions are seeded straight into the tables (the front end's job in the demo), the
 * scenario itself runs generated. Adapted from the central-store benchmark (spp-basic scripts/perf/central-store/Gen.java).
 */
public final class CardDemoPerf implements DemoBench.Workload {
    static final String P = "carddemo_positions", J = "carddemo_movements";
    static final BigDecimal SEED = new BigDecimal(1_000_000_000L);
    final int accounts = Integer.parseInt(System.getenv().getOrDefault("CARDDEMO_ACCOUNTS", "10000"));
    final DataSource ds = new DriverManagerJdbcDataSource("org.postgresql.Driver", System.getenv("PG_URL"), null, null);
    final SplittableRandom rnd = new SplittableRandom(7919);
    LocalGeneratedServiceRuntime runtime;
    long seq;
    final String[] accountAttrs = {"PostingFacts.balance", "PostingFacts.cycleCredit", "PostingFacts.cycleDebit", "PostingFacts.categoryBalance"};
    final String[] legAttrs = {"PostingLegs.clearing", "PostingLegs.creditTracking", "PostingLegs.debitTracking", "PostingLegs.categoryTracking"};

    @Override public String demo() { return "carddemo"; }
    @Override public String scenario() { return "postCardTransaction (CBTRN02C, 8 positions, " + accounts + " accounts)"; }

    @Override public void setup() throws Exception {
        runtime = LocalGeneratedServiceRuntime.jsonSnapshots(ds, new ObjectMapper(), ignored -> null);
        GeneratedApplicationDeployment.install(runtime, "cardDemo");
        try { invoke("WARM", "WARMLEG"); } catch (RuntimeException firstCallWithoutRoleRows) { /* creates the lazily initialised tables */ }
        try (Connection c = ds.getConnection(); Statement s = c.createStatement()) {
            for (String t : new String[]{J, P, "POSTING_FACTS", "POSTING_LEGS"}) { try { s.execute("truncate table " + t); } catch (SQLException ignored) { } }
            c.setAutoCommit(false);
            try (PreparedStatement f = c.prepareStatement("insert into POSTING_FACTS (positionId, cardFound, accountFound, expired, amount, creditLimit) values (?, true, true, false, 1, ?)");
                 PreparedStatement l = c.prepareStatement("insert into POSTING_LEGS (positionId) values (?)");
                 PreparedStatement ins = c.prepareStatement("insert into " + P + " values (?, ?, 'seed', '', '', ?)")) {
                for (int a = -1; a < accounts; a++) {
                    String acc = a < 0 ? "WARM" : "A" + a, leg = a < 0 ? "WARMLEG" : "L" + a;
                    f.setString(1, acc); f.setLong(2, Long.MAX_VALUE / 4); f.addBatch();
                    l.setString(1, leg); l.addBatch();
                    for (String attr : accountAttrs) { ins.setString(1, attr); ins.setString(2, acc); ins.setBigDecimal(3, SEED); ins.addBatch(); }
                    for (String attr : legAttrs) { ins.setString(1, attr); ins.setString(2, leg); ins.setBigDecimal(3, BigDecimal.ZERO); ins.addBatch(); }
                    if (a % 500 == 0) { f.executeBatch(); l.executeBatch(); ins.executeBatch(); }
                }
                f.executeBatch(); l.executeBatch(); ins.executeBatch();
            }
            c.commit();
            c.setAutoCommit(true);
            s.execute("vacuum analyze " + P);
        }
    }

    PostCardTransactionRequest request(String account, String leg) {
        var req = new PostCardTransactionRequest();
        var f = new PostingFacts(); f.setPositionId(account); f.setCardFound(true); f.setAccountFound(true); f.setExpired(false);
        f.setAmount(1L); f.setCreditLimit(Long.MAX_VALUE / 4);
        long seed = SEED.longValueExact();   // the front end supplies the facts decidePosting reads
        f.setBalance(seed); f.setCycleCredit(seed); f.setCycleDebit(seed); f.setCategoryBalance(seed);
        var l = new PostingLegs(); l.setPositionId(leg);
        req.setPostingFacts(f); req.setPostingPlan(new PostingPlan()); req.setPostingLegs(l);
        return req;
    }

    void invoke(String account, String leg) {
        var req = request(account, leg);
        runtime.executeGeneratedService("carddemo.postCardTransaction", req);
        if (req.getPostingPlan().getOutcome() != PostingOutcome.POSTED) throw new IllegalStateException("not posted: " + req.getPostingPlan().getOutcome());
    }

    @Override public DemoBench.Op[] prepare(int n) {
        DemoBench.Op[] ops = new DemoBench.Op[n];
        for (int i = 0; i < n; i++) {
            var req = request("A" + rnd.nextInt(accounts), "L" + rnd.nextInt(accounts));
            ops[i] = () -> {
                runtime.executeGeneratedService("carddemo.postCardTransaction", req);
                if (req.getPostingPlan().getOutcome() != PostingOutcome.POSTED) throw new IllegalStateException("not posted: " + req.getPostingPlan().getOutcome());
            };
        }
        return ops;
    }

    /** conservation: transfers only move value between positions, so the sum over all positions stays the seeded total */
    @Override public String verify() throws Exception {
        try (Connection c = ds.getConnection(); Statement s = c.createStatement(); ResultSet r = s.executeQuery("select sum(current_value) from " + P)) {
            r.next();
            BigDecimal expected = SEED.multiply(BigDecimal.valueOf((long) (accounts + 1) * accountAttrs.length)), sum = r.getBigDecimal(1);
            return sum.compareTo(expected) == 0 ? null : "positions sum " + sum + " != seeded " + expected;
        }
    }
    public static void main(String[] a) throws Exception { System.exit(DemoBench.run(new CardDemoPerf())); }
}
