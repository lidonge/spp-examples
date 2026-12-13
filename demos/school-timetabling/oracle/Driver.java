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
import java.time.DayOfWeek;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.acme.schooltimetabling.domain.Lesson;
import org.acme.schooltimetabling.domain.Room;
import org.acme.schooltimetabling.domain.Timeslot;
import org.acme.schooltimetabling.solver.TimetableConstraintProvider;

/** Scores timetables with the unmodified upstream constraint provider and entities; JSON case lines in, JSON results out. */
public final class Driver {
    /** The solution container (the upstream one implements platform interfaces that are not part of the score). */
    @PlanningSolution
    public static final class Plan {
        @ProblemFactCollectionProperty
        @ValueRangeProvider
        List<Timeslot> timeslots;
        @ProblemFactCollectionProperty
        @ValueRangeProvider
        List<Room> rooms;
        @PlanningEntityCollectionProperty
        List<Lesson> lessons;
        @PlanningScore
        HardSoftScore score;

        public Plan() {
        }

        public List<Timeslot> getTimeslots() { return timeslots; }
        public List<Room> getRooms() { return rooms; }
        public List<Lesson> getLessons() { return lessons; }
        public HardSoftScore getScore() { return score; }
        public void setScore(HardSoftScore score) { this.score = score; }
    }

    static Plan plan(JsonNode c) {
        Map<String, Timeslot> timeslots = new LinkedHashMap<>();
        for (JsonNode t : c.get("timeslots")) {
            timeslots.put(t.get("id").asText(), new Timeslot(t.get("id").asText(), DayOfWeek.valueOf(t.get("day").asText()),
                    LocalTime.parse(t.get("start").asText()), LocalTime.parse(t.get("end").asText())));
        }
        Map<String, Room> rooms = new LinkedHashMap<>();
        for (JsonNode r : c.get("rooms")) {
            rooms.put(r.get("id").asText(), new Room(r.get("id").asText(), r.get("id").asText()));
        }
        List<Lesson> lessons = new ArrayList<>();
        for (JsonNode l : c.get("lessons")) {
            lessons.add(new Lesson(l.get("id").asText(), l.get("subject").asText(), l.get("teacher").asText(),
                    l.get("group").asText(), timeslots.get(l.get("timeslot").asText()), rooms.get(l.get("room").asText())));
        }
        Plan plan = new Plan();
        plan.timeslots = new ArrayList<>(timeslots.values());
        plan.rooms = new ArrayList<>(rooms.values());
        plan.lessons = lessons;
        return plan;
    }

    /** The upstream provider restricted to one of its constraints, to read the score of every constraint separately. */
    public static final class Single extends TimetableConstraintProvider {
        static int index;

        @Override
        public Constraint[] defineConstraints(ConstraintFactory factory) {
            return new Constraint[] { super.defineConstraints(factory)[index] };
        }
    }

    static final String[] NAMES = { "roomConflict", "teacherConflict", "studentGroupConflict", "teacherRoomStability",
            "teacherTimeEfficiency", "studentGroupSubjectVariety" };

    static SolutionManager<Plan, HardSoftScore> manager(Class<? extends TimetableConstraintProvider> provider) {
        SolverConfig config = new SolverConfig().withSolutionClass(Plan.class).withEntityClasses(Lesson.class)
                .withConstraintProviderClass(provider);
        return SolutionManager.create(SolverFactory.<Plan>create(config));
    }

    static String text(HardSoftScore score) {
        return score.hardScore() + "/" + score.softScore();
    }

    public static void main(String[] args) throws Exception {
        var mapper = new ObjectMapper();
        var whole = manager(TimetableConstraintProvider.class);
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
