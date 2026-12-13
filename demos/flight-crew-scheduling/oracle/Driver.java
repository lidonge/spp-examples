import ai.timefold.solver.core.api.domain.solution.PlanningEntityCollectionProperty;
import ai.timefold.solver.core.api.domain.solution.PlanningScore;
import ai.timefold.solver.core.api.domain.solution.PlanningSolution;
import ai.timefold.solver.core.api.domain.solution.ProblemFactCollectionProperty;
import ai.timefold.solver.core.api.domain.valuerange.ValueRangeProvider;
import ai.timefold.solver.core.api.score.HardSoftScore;
import ai.timefold.solver.core.api.score.stream.Constraint;
import ai.timefold.solver.core.api.score.stream.ConstraintFactory;
import ai.timefold.solver.core.api.solver.SolutionManager;
import ai.timefold.solver.core.api.solver.SolverFactory;
import ai.timefold.solver.core.config.solver.SolverConfig;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.acme.flightcrewscheduling.domain.Airport;
import org.acme.flightcrewscheduling.domain.Employee;
import org.acme.flightcrewscheduling.domain.Flight;
import org.acme.flightcrewscheduling.domain.FlightAssignment;
import org.acme.flightcrewscheduling.solver.FlightCrewSchedulingConstraintProvider;

/** Scores crew rosters with the unmodified upstream constraint provider and entities; JSON case lines in, JSON results out. */
public final class Driver {
    /** The solution container (the upstream one implements platform interfaces that are not part of the score). */
    @PlanningSolution
    public static final class Plan {
        @ProblemFactCollectionProperty
        @ValueRangeProvider
        List<Employee> employees;
        @ProblemFactCollectionProperty
        List<Flight> flights;
        @PlanningEntityCollectionProperty
        List<FlightAssignment> assignments;
        @PlanningScore
        HardSoftScore score;

        public Plan() {
        }

        public List<Employee> getEmployees() { return employees; }
        public List<Flight> getFlights() { return flights; }
        public List<FlightAssignment> getAssignments() { return assignments; }
        public HardSoftScore getScore() { return score; }
        public void setScore(HardSoftScore score) { this.score = score; }
    }

    static List<String> strings(JsonNode node) {
        List<String> out = new ArrayList<>();
        node.forEach(n -> out.add(n.asText()));
        return out;
    }

    static Plan plan(JsonNode c) {
        Map<String, Airport> airports = new LinkedHashMap<>();
        for (JsonNode a : c.get("airports")) {
            airports.put(a.asText(), new Airport(a.asText(), a.asText(), 0.0, 0.0));
        }
        Map<String, Employee> employees = new LinkedHashMap<>();
        for (JsonNode e : c.get("employees")) {
            List<LocalDate> off = new ArrayList<>();
            e.get("off").forEach(d -> off.add(LocalDate.parse(d.asText())));
            employees.put(e.get("id").asText(), new Employee(e.get("id").asText(), e.get("id").asText(),
                    airports.get(e.get("home").asText()), strings(e.get("skills")), off));
        }
        Map<String, Flight> flights = new LinkedHashMap<>();
        for (JsonNode f : c.get("flights")) {
            flights.put(f.get("id").asText(), new Flight(f.get("id").asText(), airports.get(f.get("from").asText()),
                    OffsetDateTime.parse(f.get("dep").asText()), airports.get(f.get("to").asText()),
                    OffsetDateTime.parse(f.get("arr").asText())));
        }
        List<FlightAssignment> assignments = new ArrayList<>();
        for (JsonNode a : c.get("assignments")) {
            assignments.add(new FlightAssignment(a.get("id").asText(), flights.get(a.get("flight").asText()), a.get("index").asInt(),
                    a.get("skill").asText(), employees.get(a.get("employee").asText())));
        }
        Plan plan = new Plan();
        plan.employees = new ArrayList<>(employees.values());
        plan.flights = new ArrayList<>(flights.values());
        plan.assignments = assignments;
        return plan;
    }

    /** The upstream provider restricted to one of its constraints, to read the score of every constraint separately. */
    public static final class Single extends FlightCrewSchedulingConstraintProvider {
        static int index;

        @Override
        public Constraint[] defineConstraints(ConstraintFactory factory) {
            return new Constraint[] { super.defineConstraints(factory)[index] };
        }
    }

    static final String[] NAMES = { "requiredSkill", "flightConflict", "transferBetweenTwoFlights", "employeeUnavailability",
            "firstAssignmentNotDepartingFromHome", "lastAssignmentNotArrivingAtHome" };

    static SolutionManager<Plan, HardSoftScore> manager(Class<? extends FlightCrewSchedulingConstraintProvider> provider) {
        SolverConfig config = new SolverConfig().withSolutionClass(Plan.class).withEntityClasses(FlightAssignment.class)
                .withConstraintProviderClass(provider);
        return SolutionManager.create(SolverFactory.<Plan>create(config));
    }

    static String text(HardSoftScore score) {
        return score.hardScore() + "/" + score.softScore();
    }

    public static void main(String[] args) throws Exception {
        var mapper = new ObjectMapper();
        var whole = manager(FlightCrewSchedulingConstraintProvider.class);
        var parts = new ArrayList<SolutionManager<Plan, HardSoftScore>>();
        for (int i = 0; i < NAMES.length; i++) {
            Single.index = i;
            parts.add(manager(Single.class));
        }
        try (var input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8))) {
            for (String line; (line = input.readLine()) != null; ) {
                JsonNode json = mapper.readTree(line);
                ObjectNode out = mapper.createObjectNode();
                for (int i = 0; i < NAMES.length; i++) {
                    out.put(NAMES[i], text(parts.get(i).update(plan(json))));
                }
                out.put("total", text(whole.update(plan(json))));
                System.out.println(mapper.writeValueAsString(out));
            }
        }
    }
}
