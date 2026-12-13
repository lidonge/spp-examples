import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import java.nio.file.*;
import java.util.*;
import perf.DemoBench;

/**
 * Generic driver for a demo whose hot path is one generated business calculation fed by the demo's own recorded
 * case grid (killbill invoice generation, medusa cart totals and promotions, and any demo with a tools/*_cases.py
 * adapter that writes .scratch/cases.jsonl). An operation is one scenario call on the next case of the grid, cycling
 * through it; the request is deserialised outside the timing. The runtime holds a PostgreSQL data source, but these
 * scenarios read and write no table: the script marks such demos "no database in the path".
 * args: demo domain modelPackage applicationName casesFile [javatime]
 */
public final class CasesPerf implements DemoBench.Workload {
    final String demo, domain, pkg, app;
    final List<JsonNode> cases = new ArrayList<>();
    final ObjectMapper mapper;
    LocalGeneratedServiceRuntime rt;
    int pos;
    String scenario0;
    CasesPerf(String[] a) throws Exception {
        demo = a[0]; domain = a[1]; pkg = a[2]; app = a[3];
        var m = new ObjectMapper();
        if (a.length > 5 && a[5].equals("javatime")) m.registerModule(new com.fasterxml.jackson.datatype.jsr310.JavaTimeModule()).disable(com.fasterxml.jackson.databind.SerializationFeature.WRITE_DATES_AS_TIMESTAMPS);
        mapper = m;
        for (String l : Files.readAllLines(Path.of(a[4]))) if (!l.isBlank()) cases.add(mapper.readTree(l));
        Set<String> names = new TreeSet<>();
        for (JsonNode c : cases) names.add(c.get("scenario").asText());
        scenario0 = names.size() <= 3 ? String.join("+", names) : names.size() + " scenarios (mix)";
    }
    @Override public String demo() { return demo; }
    @Override public String scenario() { return scenario0 + " over " + cases.size() + " recorded cases"; }
    @Override public void setup() {
        var ds = new DriverManagerJdbcDataSource("org.postgresql.Driver", System.getenv("PG_URL"), null, null);
        rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, mapper, ignored -> null);
        GeneratedApplicationDeployment.install(rt, app);
    }
    @Override public DemoBench.Op[] prepare(int n) throws Exception {
        DemoBench.Op[] ops = new DemoBench.Op[n];
        for (int i = 0; i < n; i++) {
            JsonNode c = cases.get(pos++ % cases.size());
            String sc = c.get("scenario").asText();
            Class<?> type = Class.forName(pkg + "." + Character.toUpperCase(sc.charAt(0)) + sc.substring(1) + "Request");
            Object req = mapper.treeToValue(c.get("request"), type);
            zeroUnset(req);
            ops[i] = () -> rt.executeGeneratedService(domain + "." + sc, req);
        }
        return ops;
    }
    /** a numeric a request leaves out reads as 0 (as the demos' own runner does) */
    static void zeroUnset(Object o) throws Exception {
        if (o == null) return;
        if (o instanceof Collection<?> list) { for (Object e : list) zeroUnset(e); return; }
        if (!o.getClass().getPackageName().startsWith("demo.")) return;
        for (var f : o.getClass().getDeclaredFields()) {
            if (java.lang.reflect.Modifier.isStatic(f.getModifiers())) continue;
            f.setAccessible(true);
            Object v = f.get(o);
            if (v == null && f.getType() == java.math.BigDecimal.class) f.set(o, java.math.BigDecimal.ZERO);
            else zeroUnset(v);
        }
    }
    public static void main(String[] a) throws Exception { System.exit(DemoBench.run(new CasesPerf(a))); }
}
