import ai.timefold.solver.core.api.domain.solution.PlanningEntityCollectionProperty;
import ai.timefold.solver.core.api.domain.solution.PlanningScore;
import ai.timefold.solver.core.api.domain.solution.PlanningSolution;
import ai.timefold.solver.core.api.domain.solution.ProblemFactCollectionProperty;
import ai.timefold.solver.core.api.domain.valuerange.ValueRangeProvider;
import ai.timefold.solver.core.api.score.HardMediumSoftScore;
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
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.acme.bedallocation.domain.Bed;
import org.acme.bedallocation.domain.Department;
import org.acme.bedallocation.domain.Gender;
import org.acme.bedallocation.domain.GenderLimitation;
import org.acme.bedallocation.domain.Room;
import org.acme.bedallocation.domain.Stay;
import org.acme.bedallocation.solver.BedAllocationConstraintProvider;

/** Scores bed plans with the unmodified upstream constraint provider and entities; JSON case lines in, JSON results out. */
public final class Driver {
    /** The solution container (the upstream one implements platform interfaces that are not part of the score). */
    @PlanningSolution
    public static final class Plan {
        @ProblemFactCollectionProperty
        List<Department> departments;
        @ProblemFactCollectionProperty
        List<Room> rooms;
        @ProblemFactCollectionProperty
        @ValueRangeProvider
        List<Bed> beds;
        @PlanningEntityCollectionProperty
        List<Stay> stays;
        @PlanningScore
        HardMediumSoftScore score;

        public Plan() {
        }

        public List<Department> getDepartments() { return departments; }
        public List<Room> getRooms() { return rooms; }
        public List<Bed> getBeds() { return beds; }
        public List<Stay> getStays() { return stays; }
        public HardMediumSoftScore getScore() { return score; }
        public void setScore(HardMediumSoftScore score) { this.score = score; }
    }

    static List<String> strings(JsonNode node) {
        List<String> out = new ArrayList<>();
        node.forEach(n -> out.add(n.asText()));
        return out;
    }

    static Plan plan(JsonNode c) {
        Map<String, Department> departments = new LinkedHashMap<>();
        for (JsonNode d : c.get("departments")) {
            Map<String, Integer> priorities = new HashMap<>();
            d.get("specialties").fields().forEachRemaining(e -> priorities.put(e.getKey(), e.getValue().asInt()));
            departments.put(d.get("id").asText(), new Department(d.get("id").asText(), d.get("id").asText(),
                    d.get("minimumAge").isNull() ? null : d.get("minimumAge").asInt(),
                    d.get("maximumAge").isNull() ? null : d.get("maximumAge").asInt(), priorities));
        }
        Map<String, Room> rooms = new LinkedHashMap<>();
        for (JsonNode r : c.get("rooms")) {
            rooms.put(r.get("id").asText(), new Room(r.get("id").asText(), r.get("id").asText(),
                    departments.get(r.get("department").asText()), r.get("capacity").asInt(),
                    GenderLimitation.valueOf(r.get("limitation").asText()), strings(r.get("equipments"))));
        }
        Map<String, Bed> beds = new LinkedHashMap<>();
        for (JsonNode b : c.get("beds")) {
            beds.put(b.get("id").asText(), new Bed(b.get("id").asText(), rooms.get(b.get("room").asText())));
        }
        List<Stay> stays = new ArrayList<>();
        for (JsonNode s : c.get("stays")) {
            stays.add(new Stay(s.get("id").asText(), s.get("id").asText(), Gender.valueOf(s.get("gender").asText()),
                    s.get("age").asInt(), s.get("preferredCapacity").isNull() ? null : s.get("preferredCapacity").asInt(),
                    strings(s.get("required")), strings(s.get("preferred")), LocalDate.parse(s.get("arrival").asText()),
                    LocalDate.parse(s.get("departure").asText()), s.get("specialty").asText(),
                    s.get("bed").isNull() ? null : beds.get(s.get("bed").asText()), false));
        }
        Plan plan = new Plan();
        plan.departments = new ArrayList<>(departments.values());
        plan.rooms = new ArrayList<>(rooms.values());
        plan.beds = new ArrayList<>(beds.values());
        plan.stays = stays;
        return plan;
    }

    /** The upstream provider restricted to one of its constraints, to read the score of every constraint separately. */
    public static final class Single extends BedAllocationConstraintProvider {
        static int index;

        @Override
        public Constraint[] defineConstraints(ConstraintFactory factory) {
            return new Constraint[] { super.defineConstraints(factory)[index] };
        }
    }

    static final String[] NAMES = { "sameBed", "femaleInMaleRoom", "maleInFemaleRoom", "differentGender", "minimumAge", "maximumAge",
            "requiredEquipment", "unassigned", "preferredCapacity", "specialty", "specialtyPriority", "preferredEquipment" };

    static SolutionManager<Plan, HardMediumSoftScore> manager(Class<? extends BedAllocationConstraintProvider> provider) {
        SolverConfig config = new SolverConfig().withSolutionClass(Plan.class).withEntityClasses(Stay.class)
                .withConstraintProviderClass(provider);
        return SolutionManager.create(SolverFactory.<Plan>create(config));
    }

    static String text(HardMediumSoftScore score) {
        return score.hardScore() + "/" + score.mediumScore() + "/" + score.softScore();
    }

    public static void main(String[] args) throws Exception {
        var mapper = new ObjectMapper();
        var whole = manager(BedAllocationConstraintProvider.class);
        var parts = new ArrayList<SolutionManager<Plan, HardMediumSoftScore>>();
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
