// Web demo bridge: runs the headless GENAPP front ends over a per-visitor H2 database.
// Fixed layouts derived from IBM CICS GENAPP. Copyright IBM Corp. 2011, 2020.
// SPDX-License-Identifier: EPL-2.0
package pilot.spp;

import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.DriverManager;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import org.h2.tools.RunScript;
import pilot.PilotFixture;

/** Public entry point for the web demo; the runner classes themselves stay package-private. */
public final class DemoBridge {
    public record Result(String abend, ArrayNode replies, List<ObjectNode> trace) {}

    private final CandidateRunner runner = new CandidateRunner();

    /** A fresh, empty GENAPP schema (Db2 tables, VSAM mirrors, queues) in a private in-memory H2 database. */
    public static Connection newDatabase(String name) throws Exception {
        Connection connection = DriverManager.getConnection(
            "jdbc:h2:mem:" + name + ";MODE=LEGACY;NON_KEYWORDS=VALUE;DB_CLOSE_DELAY=-1");
        try (var ddl = new InputStreamReader(DemoBridge.class.getResourceAsStream("/schema.sql"), StandardCharsets.UTF_8)) {
            RunScript.execute(connection, ddl);
        } catch (Exception failure) {
            connection.close();
            throw failure;
        }
        return connection;
    }

    /** Runs one headless front-end transaction (LGTESTC1, LGTESTP1..P4). Callers serialize access. */
    public Result run(Connection database, String program, ObjectNode menu, ObjectNode edit) throws Exception {
        var input = PilotFixture.JSON.createObjectNode();
        input.put("program", program).put("length", PilotFixture.BUFFER_LENGTH)
            .put("clock", LocalDateTime.now().toString());
        input.set("menu", menu);
        input.set("edit", edit == null ? menu : edit);
        byte[] image = new byte[PilotFixture.BUFFER_LENGTH];
        Arrays.fill(image, (byte) ' ');
        var response = PilotFixture.JSON.createObjectNode();
        runner.scenarios.trace.clear();
        String abend = runner.run(input, image, database, response);
        return new Result(abend, (ArrayNode) response.get("menu"), new ArrayList<>(runner.scenarios.trace));
    }
}
