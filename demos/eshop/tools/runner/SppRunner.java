import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import java.io.*;
import java.util.logging.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;

/** Generic runner for a generated read-only S++ scenario: stdin JSON lines {"scenario":..,"request":{..}} -> stdout "@RESULT {json}". args: domain modelPackage */
public final class SppRunner {
    public static void main(String[] a) throws Exception {
        String domain = a[0], pkg = a[1];
        var mapper = new ObjectMapper();
        var ds = new DriverManagerJdbcDataSource("org.h2.Driver", "jdbc:h2:mem:" + domain + ";DB_CLOSE_DELAY=-1", null, null);
        var rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, mapper, ignored -> null);
        GeneratedApplicationDeployment.install(rt, (a.length > 2 ? a[2] : "loanApp"));
        // the rejection code of a failed check is only published as the log line "S++ failure: rejected CODE": capture it per call
        final String[] rejected = new String[1];
        Pattern rj = Pattern.compile("S\\+\\+ failure: rejected (\\S+)");
        Handler h = new Handler() { public void publish(LogRecord r) { Matcher m = rj.matcher(String.valueOf(r.getMessage())); if (m.find()) rejected[0] = m.group(1); } public void flush() {} public void close() {} };
        Logger.getLogger("").addHandler(h); for (Handler x : Logger.getLogger("").getHandlers()) if (x != h) x.setLevel(Level.OFF);
        try (var in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                JsonNode env = mapper.readTree(line);
                String sc = env.required("scenario").asText();
                Class<?> c = Class.forName(pkg + "." + Character.toUpperCase(sc.charAt(0)) + sc.substring(1) + "Request");
                Object req = mapper.treeToValue(env.required("request"), c);
                rejected[0] = null;
                rt.executeGeneratedService(domain + "." + sc, req);
                var out = (com.fasterxml.jackson.databind.node.ObjectNode) mapper.valueToTree(req);
                out.put("_rejected", rejected[0]);
                System.out.println("@RESULT " + mapper.writeValueAsString(out));
            }
        }
    }
}
