import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import java.io.*;
import java.nio.charset.StandardCharsets;

/** Generic runner for a generated read-only S++ scenario: stdin JSON lines {"scenario":..,"request":{..}} -> stdout "@RESULT {json}". args: domain modelPackage */
public final class SppRunner {
    public static void main(String[] a) throws Exception {
        String domain = a[0], pkg = a[1];
        var mapper = new ObjectMapper().registerModule(new com.fasterxml.jackson.datatype.jsr310.JavaTimeModule()).disable(com.fasterxml.jackson.databind.SerializationFeature.WRITE_DATES_AS_TIMESTAMPS);
        var ds = new DriverManagerJdbcDataSource("org.h2.Driver", "jdbc:h2:mem:" + domain + ";DB_CLOSE_DELAY=-1", null, null);
        var rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, mapper, ignored -> null);
        GeneratedApplicationDeployment.install(rt, (a.length > 2 ? a[2] : "loanApp"));
        try (var in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                JsonNode env = mapper.readTree(line);
                String sc = env.required("scenario").asText();
                Class<?> c = Class.forName(pkg + "." + Character.toUpperCase(sc.charAt(0)) + sc.substring(1) + "Request");
                Object req = mapper.treeToValue(env.required("request"), c);
                zeroUnset(req);
                rt.executeGeneratedService(domain + "." + sc, req);
                System.out.println("@RESULT " + mapper.writeValueAsString(req));
            }
        }
    }

    /** The language reads a numeric that a request leaves out as 0 (the functional tests and the platform do so); fill it in the same way before the call. */
    private static void zeroUnset(Object o) throws Exception {
        if (o == null) return;
        if (o instanceof java.util.Collection<?> list) { for (Object e : list) zeroUnset(e); return; }
        if (!o.getClass().getPackageName().startsWith("demo.")) return;
        for (var f : o.getClass().getDeclaredFields()) {
            if (java.lang.reflect.Modifier.isStatic(f.getModifiers())) continue;
            f.setAccessible(true);
            Object v = f.get(o);
            if (v == null && f.getType() == java.math.BigDecimal.class) f.set(o, java.math.BigDecimal.ZERO);
            else zeroUnset(v);
        }
    }
}
