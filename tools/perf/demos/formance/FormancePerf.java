import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import perf.DemoBench;

/**
 * formance scenario: ledger.postTransaction, one Numscript transaction (source tree, destination tree, postings turned
 * into quantum transfers, journal, metadata) per operation. The transactions are those of the demo's recorded session
 * grid (tools/session_cases.py turns cases/sessions.jsonl.gz and the recorded parses of the original into .scratch/sess-in.jsonl, the input of the 0-difference comparison against the original Go ledger), replayed
 * in order, each session as its own ledger; a transaction the ledger rejects (for example insufficient funds) is a
 * business outcome and counts as an operation (the recorded mix contains them). args: .scratch/sess-in.jsonl
 */
public final class FormancePerf implements DemoBench.Workload {
    static final String P = "demo.ledger.ledger.model.";
    final ObjectMapper M = new ObjectMapper().findAndRegisterModules()
            .configure(com.fasterxml.jackson.databind.DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES, false);
    final List<JsonNode> txs = new ArrayList<>();   // request bodies, session by session
    final List<int[]> bounds = new ArrayList<>();   // [first tx, last tx + 1] of each session
    LocalGeneratedServiceRuntime rt;
    long round;
    int session, inSession;
    long nextId = 1;

    FormancePerf(String file) throws Exception {
        try (var in = Files.newBufferedReader(Path.of(file))) {
            for (String l; (l = in.readLine()) != null; ) {
                if (l.isBlank()) continue;
                int first = txs.size();
                for (JsonNode t : M.readTree(l).get("txs")) txs.add(t.get("request"));
                bounds.add(new int[]{first, txs.size()});
            }
        }
    }
    @Override public String demo() { return "formance"; }
    @Override public String scenario() { return "postTransaction (Numscript transaction, " + txs.size() + " recorded, " + bounds.size() + " ledgers)"; }
    @Override public void setup() {
        var ds = new DriverManagerJdbcDataSource("org.postgresql.Driver", System.getenv("PG_URL"), null, null);
        rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, M, ignored -> null);
        GeneratedApplicationDeployment.install(rt, "ledgerApp");
    }
    @Override public DemoBench.Op[] prepare(int n) throws Exception {
        DemoBench.Op[] ops = new DemoBench.Op[n];
        Class<?> type = Class.forName(P + "PostTransactionRequest");
        for (int i = 0; i < n; i++) {
            int[] b = bounds.get(session);
            if (b[0] + inSession >= b[1]) { session = (session + 1) % bounds.size(); if (session == 0) round++; inSession = 0; nextId = 1; b = bounds.get(session); if (b[1] == b[0]) { i--; continue; } }
            ObjectNode req = txs.get(b[0] + inSession++).deepCopy();
            String ledger = "P" + round + "-" + session;
            long id = nextId;
            ((ObjectNode) req.get("settlement")).put("ledger", ledger).put("txId", id);
            ((ObjectNode) req.get("volumeFilter")).put("ledger", ledger);
            for (String k : new String[]{"txMetas", "accountMetas"})
                for (JsonNode m : req.get(k)) { ((ObjectNode) m).put("ledger", ledger); if (k.equals("txMetas")) ((ObjectNode) m).put("txId", id); }
            Object request = M.convertValue(req, type);
            nextId++;
            ops[i] = () -> rt.executeGeneratedService("ledger.postTransaction", request);   // a business rejection returns normally (logged), as in the demo
        }
        return ops;
    }
    public static void main(String[] a) throws Exception { System.exit(DemoBench.run(new FormancePerf(a[0]))); }
}
