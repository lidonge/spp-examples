import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import com.servpp.service.trace.ExecutionTrace;
import java.io.*;
import java.nio.charset.StandardCharsets;

/** Reads JSON lines {"scenario":..,"request":{..}} on stdin, runs each generated S++ scenario, prints "@RESULT {json}".
 *  args: domain modelPackage appName. A rejected case still prints a result: the request tree plus
 *  "@failure": {"rejected": bool, "code": text}, read from ExecutionTrace.capture().failure(). */
public final class SppJsonlRunner {
    public static void main(String[] a) throws Exception {
        String domain = a[0], pkg = a[1];
        var mapper = new ObjectMapper();
        var ds = new DriverManagerJdbcDataSource("org.h2.Driver", "jdbc:h2:mem:" + domain + ";DB_CLOSE_DELAY=-1", null, null);
        var rt = LocalGeneratedServiceRuntime.jsonSnapshots(ds, mapper, ignored -> null);
        GeneratedApplicationDeployment.install(rt, a[2]);
        try (var in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = in.readLine()) != null; ) {
                if (line.isBlank()) continue;
                JsonNode env = mapper.readTree(line);
                String sc = env.required("scenario").asText();
                Class<?> c = Class.forName(pkg + "." + Character.toUpperCase(sc.charAt(0)) + sc.substring(1) + "Request");
                Object req = mapper.treeToValue(env.required("request"), c);
                ObjectNode out;
                try (var capture = ExecutionTrace.capture()) {
                    Throwable thrown = null;
                    try {
                        rt.executeGeneratedService(domain + "." + sc, req);
                    } catch (Throwable t) {
                        thrown = t;
                        capture.complete(t, null);
                    }
                    out = mapper.valueToTree(req);
                    var failure = capture.failure();
                    if (failure != null || thrown != null) {
                        var f = out.putObject("@failure");
                        f.put("rejected", failure != null && failure.rejected());
                        f.put("code", failure != null ? failure.message() : String.valueOf(thrown));
                    }
                }
                System.out.println("@RESULT " + mapper.writeValueAsString(out));
            }
        }
    }
}
