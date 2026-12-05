package demo.carddemo;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.servpp.service.jdbc.DriverManagerJdbcDataSource;
import com.servpp.service.runtime.GeneratedApplicationDeployment;
import com.servpp.service.runtime.LocalGeneratedServiceRuntime;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import javax.sql.DataSource;

/** Wraps the generated S++ CardDemo runtime (one shared embedded H2 database, serialized access). */
final class Engine {
    static final ObjectMapper MAPPER = new ObjectMapper();
    final DataSource dataSource = new DriverManagerJdbcDataSource(
            "org.h2.Driver", "jdbc:h2:mem:carddemo;DB_CLOSE_DELAY=-1", null, null);
    private final LocalGeneratedServiceRuntime runtime;
    /** Scenario calls made while serving the current operation (request/response pairs shown in the UI). */
    final List<ObjectNode> trace = new ArrayList<>();

    Engine() {
        runtime = LocalGeneratedServiceRuntime.jsonSnapshots(dataSource, MAPPER, ignored -> null);
        GeneratedApplicationDeployment.install(runtime, "cardDemo");
    }

    /** Calls one generated scenario with the given request facts and returns the filled request object as JSON. */
    ObjectNode call(String scenario, ObjectNode facts) {
        try {
            String type = "demo.carddemo.carddemo.model." + Character.toUpperCase(scenario.charAt(0))
                    + scenario.substring(1) + "Request";
            Object request = MAPPER.treeToValue(facts, Class.forName(type));
            runtime.executeGeneratedService("carddemo." + scenario, request);
            ObjectNode response = MAPPER.valueToTree(request);
            ObjectNode entry = MAPPER.createObjectNode();
            entry.put("scenario", scenario);
            entry.set("request", facts.deepCopy());
            entry.set("response", response.deepCopy());
            trace.add(entry);
            return response;
        } catch (RuntimeException e) {
            throw e;
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    ObjectNode obj() { return MAPPER.createObjectNode(); }

    void seedUsers(JsonNode rows) throws SQLException { UserSecurityFixture.seed(dataSource, rows); }
    JsonNode readUsers() throws SQLException { return UserSecurityFixture.read(dataSource, MAPPER); }
    void seedCards(JsonNode rows) throws SQLException { CardMasterFixture.seed(dataSource, rows); }
    JsonNode readCards() throws SQLException { return CardMasterFixture.read(dataSource, MAPPER); }
    void seedJournal(JsonNode rows) throws SQLException { TransactionViewFixture.seed(dataSource, rows); }
    void seedTypes(JsonNode fixture) throws SQLException { TransactionTypeFixture.seed(dataSource, fixture); }
}
