package demo.opexweb;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.repository.CompositeObjectId;
import com.servpp.service.runtime.BusinessChecks;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import com.servpp.service.runtime.TechnicalHydration;
import com.servpp.service.transaction.BusinessTransactionRejection;
import com.servpp.service.transaction.DeclaredTransactionContext;
import com.servpp.service.transaction.TransactionMode;
import java.math.BigDecimal;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import javax.sql.DataSource;

/**
 * The generated S++ OPEX exchange (opex.spp) running on one embedded H2 database. Every visitor owns a key namespace
 * (a short prefix on symbols, accounts and traders); all calls are serialized by the caller.
 */
final class OpexEngine {
    static final ObjectMapper MAPPER = new ObjectMapper().findAndRegisterModules();
    private static final String MODEL = "demo.opex.opex.model.";
    static final String JDBC = System.getProperty("JDBC", "jdbc:h2:mem:opex;DB_CLOSE_DELAY=-1");

    final DataSource dataSource = new DriverManagerJdbcDataSource("org.h2.Driver", JDBC, null, null);
    final LocalGeneratedServiceRuntime runtime;

    /** Result of one scenario call. */
    record Outcome(boolean accepted, String diagnostic, JsonNode request, JsonNode response) {}

    OpexEngine() throws Exception {
        try (Connection c = dataSource.getConnection(); var s = c.createStatement()) {
            s.execute("CREATE SEQUENCE IF NOT EXISTS OPEX_BOOK_SEQ START WITH 1");
        }
        runtime = LocalGeneratedServiceRuntime.jsonSnapshots(dataSource, MAPPER, ignored -> null);
        GeneratedApplicationDeployment.install(runtime, "opexApp");
        // global reference data: assets and their gateway positions
        for (String asset : List.of("BTC", "USDT", "CREDIT", "CONV", "JOY")) {
            if (exists("ASSETS", "code", asset)) continue; // durable store: already there from an earlier run
            insert("Asset", asset, Map.of("code", asset, "scale", List.of("BTC", "USDT").contains(asset) ? 8 : 2));
            insert("Gateway", asset, Map.of("asset", asset));
            runtime.getQuantumJournalStore().seedCurrentValue("tradingUnits", "Gateway.balance", asset, BigDecimal.ZERO);
        }
        purgeClassicOrphans();
    }

    boolean exists(String table, String column, String key) throws SQLException {
        try (Connection c = dataSource.getConnection(); var ps = c.prepareStatement("SELECT 1 FROM " + table + " WHERE " + column + " = ?")) {
            ps.setString(1, key);
            try (ResultSet r = ps.executeQuery()) { return r.next(); }
        }
    }

    /** Reads rows as lower-case-keyed JSON objects. */
    List<ObjectNode> select(String sql, Object... args) throws SQLException {
        List<ObjectNode> out = new ArrayList<>();
        try (Connection c = dataSource.getConnection(); var ps = c.prepareStatement(sql)) {
            for (int i = 0; i < args.length; i++) ps.setObject(i + 1, args[i]);
            try (ResultSet r = ps.executeQuery()) {
                var md = r.getMetaData();
                while (r.next()) {
                    ObjectNode o = MAPPER.createObjectNode();
                    for (int i = 1; i <= md.getColumnCount(); i++) { Object v = r.getObject(i); o.put(md.getColumnLabel(i).toLowerCase(), v == null ? null : v.toString()); }
                    out.add(o);
                }
            }
        }
        return out;
    }

    /** With a durable store, per-visitor sandbox rows (namespaced x + 5 hex digits) of a previous run have no owner any more; drop them. */
    void purgeClassicOrphans() throws SQLException {
        String re = "^x[0-9a-f]{5}[:|-]";
        String[][] targets = {{"BOOK_ORDERS", "market"}, {"POSITIONS", "account"}, {"MARKETS", "symbol"}, {"CONTRACTS", "trader"},
            {"OPEX_VALUE", "object_id"}, {"QUANTUM_ATTRIBUTE_VALUE", "object_id"}, {"QUANTUM_JOURNAL", "object_id"}, {"SPP_OBJECT_SNAPSHOT", "object_id"}};
        try (Connection c = dataSource.getConnection()) {
            for (String[] t : targets) {
                try (var ps = c.prepareStatement("DELETE FROM " + t[0] + " WHERE REGEXP_LIKE(" + t[1] + ", ?)")) {
                    ps.setString(1, re);
                    ps.executeUpdate();
                } catch (SQLException ex) {
                    String m = String.valueOf(ex.getMessage()).toUpperCase();
                    if (!(m.contains("NOT FOUND") || m.contains("NOT_FOUND"))) throw ex;
                }
            }
        }
    }

    static Class<?> model(String type) throws ClassNotFoundException { return Class.forName(MODEL + type); }

    void insert(String type, String key, Map<String, ?> fields) throws Exception {
        var row = MAPPER.convertValue(fields, model(type));
        var repository = runtime.getRepository();
        DeclaredTransactionContext.execute(TransactionMode.LOCAL,
                () -> repository.executeInTransaction(() -> repository.insert(type, key, row)));
    }

    void openPosition(String account, String trader, String asset, BigDecimal balance) throws Exception {
        insert("Position", account, Map.of("account", account, "trader", trader, "asset", asset));
        runtime.getQuantumJournalStore().seedCurrentValue("tradingUnits", "Position.balance", account, balance);
    }

    BigDecimal balance(String account) {
        return runtime.getQuantumJournalStore().findCurrentValue("Position.balance", account).orElse(BigDecimal.ZERO);
    }

    BigDecimal held(String symbol, long seq) {
        return runtime.getQuantumJournalStore().findCurrentValue("BookOrder.held", CompositeObjectId.encode(List.of(symbol, seq)))
                .orElse(BigDecimal.ZERO);
    }

    /** Runs one generated scenario with the given envelope; business rejections are returned, not thrown. */
    Outcome call(String scenario, ObjectNode envelope) throws Exception {
        String type = Character.toUpperCase(scenario.charAt(0)) + scenario.substring(1) + "Request";
        Object input = MAPPER.convertValue(envelope, model(type));
        BusinessChecks.restoreScenarioResult(null);
        String diagnostic = "";
        try {
            runtime.executeGeneratedService("opex." + scenario, input);
        } catch (Exception failure) {
            Throwable cause = failure;
            while (cause != null && !(cause instanceof BusinessTransactionRejection)) cause = cause.getCause();
            if (cause == null) {
                Throwable root = failure;
                while (root.getCause() != null) root = root.getCause();
                if ("QUANTUM_AMOUNT_SCALE".equals(root.getMessage())) diagnostic = "QUANTUM_AMOUNT_SCALE";
                else if (String.valueOf(root.getMessage()).contains("QUANTUM_BOUND")) diagnostic = "QUANTUM_BOUND_REJECTED";
                else throw failure;
            } else {
                diagnostic = cause.getMessage();
            }
        }
        var check = BusinessChecks.scenarioResult();
        if (diagnostic.isEmpty() && check != null && !check.passed()) diagnostic = check.code();
        return new Outcome(diagnostic.isEmpty(), diagnostic, envelope, MAPPER.valueToTree(input));
    }

    List<ObjectNode> orders(String symbol, boolean liveOnly) throws SQLException {
        List<ObjectNode> out = new ArrayList<>();
        try (Connection c = dataSource.getConnection();
             var ps = c.prepareStatement("SELECT * FROM BOOK_ORDERS WHERE market = ?" + (liveOnly ? " AND live = TRUE" : "") + " ORDER BY seq")) {
            ps.setString(1, symbol);
            try (ResultSet r = ps.executeQuery()) {
                var md = r.getMetaData();
                while (r.next()) {
                    ObjectNode o = MAPPER.createObjectNode();
                    for (int i = 1; i <= md.getColumnCount(); i++) {
                        Object v = r.getObject(i);
                        o.put(md.getColumnLabel(i).toLowerCase(), v == null ? null : v.toString());
                    }
                    out.add(o);
                }
            }
        } catch (SQLException e) {
            if (String.valueOf(e.getMessage()).toUpperCase().contains("BOOK_ORDERS")) return out; // table not created yet
            throw e;
        }
        return out;
    }

    /** Deletes every row whose key starts with the namespace prefix (used for session expiry, reset and load tests). */
    void purge(String prefix) throws SQLException {
        String like = prefix.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%";
        String[][] targets = {{"BOOK_ORDERS", "market"}, {"POSITIONS", "account"}, {"MARKETS", "symbol"}, {"CONTRACTS", "trader"},
            {"OPEX_VALUE", "object_id"}, {"QUANTUM_ATTRIBUTE_VALUE", "object_id"}, {"QUANTUM_JOURNAL", "object_id"},
            {"SPP_OBJECT_SNAPSHOT", "object_id"}, {"SPP_OBJECT_SNAPSHOT_TX_ARCHIVE", "object_id"}, {"SPP_OBJECT_SNAPSHOT_TX_HISTORY", "object_id"}};
        try (Connection c = dataSource.getConnection()) {
            for (String[] t : targets) {
                try (var ps = c.prepareStatement("DELETE FROM " + t[0] + " WHERE " + t[1] + " LIKE ? ESCAPE '\\'")) {
                    ps.setString(1, like);
                    ps.executeUpdate();
                } catch (SQLException e) {
                    String m = String.valueOf(e.getMessage()).toUpperCase();
                    if (!(m.contains("NOT FOUND") || m.contains("NOT_FOUND"))) throw e;
                }
            }
        }
    }

    /** Housekeeping: keeps the newest closed orders of a market and drops older ones so the table cannot grow without bound. */
    void trimClosed(String symbol, int keep) throws SQLException {
        try (Connection c = dataSource.getConnection(); var ps = c.prepareStatement(
                "DELETE FROM BOOK_ORDERS WHERE market = ? AND live = FALSE AND seq < (SELECT COALESCE(MAX(seq), 0) FROM BOOK_ORDERS WHERE market = ?) - ?")) {
            ps.setString(1, symbol);
            ps.setString(2, symbol);
            ps.setInt(3, keep);
            ps.executeUpdate();
        }
        try (Connection c = dataSource.getConnection(); var s = c.createStatement()) {
            s.executeUpdate("DELETE FROM ORDER_NOTES WHERE orderid NOT IN (SELECT orderid FROM BOOK_ORDERS)");
            s.executeUpdate("DELETE FROM FILL_RECORDS WHERE seq < (SELECT COALESCE(MAX(seq), 0) FROM FILL_RECORDS) - " + keep);
        }
    }

    /** Housekeeping: the technical journal tables only grow; clear what is no longer needed. */
    void trimJournals() throws SQLException {
        try (Connection c = dataSource.getConnection(); var s = c.createStatement()) {
            for (String t : List.of("SPP_OBJECT_SNAPSHOT_TX_ARCHIVE", "SPP_OBJECT_SNAPSHOT_TX_HISTORY")) {
                try { s.executeUpdate("DELETE FROM " + t); } catch (SQLException ignore) { }
            }
        }
    }

    static String plain(BigDecimal v) { return v.stripTrailingZeros().toPlainString(); }
    static BigDecimal num(JsonNode n, String f) { return new BigDecimal(n.path(f).asText("0")); }

    ArrayNode array() { return MAPPER.createArrayNode(); }
    ObjectNode obj() { return MAPPER.createObjectNode(); }
    Map<String, Object> map() { return new HashMap<>(); }
}
