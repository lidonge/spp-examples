import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import org.traccar.model.Event;
import org.traccar.model.Position;
import org.traccar.reports.common.TripsConfig;
import org.traccar.session.state.MotionProcessor;
import org.traccar.session.state.MotionState;
import org.traccar.session.state.OverspeedProcessor;
import org.traccar.session.state.OverspeedState;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.Date;

/** Drive the unmodified Traccar state processors with JSON-lines cases and print their events and final state. */
public final class Oracle {
    private static final ObjectMapper MAPPER = new ObjectMapper();

    public static void main(String[] args) throws Exception {
        try (var input = new BufferedReader(new InputStreamReader(System.in))) {
            for (String line; (line = input.readLine()) != null; ) {
                JsonNode c = MAPPER.readTree(line);
                System.out.println(MAPPER.writeValueAsString(
                        c.get("unit").asText().equals("overspeed") ? overspeed(c) : motion(c)));
            }
        }
    }

    private static Position position(JsonNode step) {
        Position p = new Position();
        p.setId(step.get("id").asLong());
        p.setDeviceId(7);
        p.setFixTime(new Date(step.get("fixTime").asLong()));
        p.setDeviceTime(new Date(step.get("deviceTime").asLong()));
        return p;
    }

    private static ObjectNode event(int step, Event e) {
        ObjectNode o = MAPPER.createObjectNode();
        o.put("step", step);
        o.put("type", e.getType());
        o.put("positionId", e.getPositionId());
        o.put("time", e.getEventTime().getTime());
        return o;
    }

    private static ObjectNode overspeed(JsonNode c) {
        OverspeedState state = new OverspeedState();
        ArrayNode events = MAPPER.createArrayNode();
        int index = 0;
        for (JsonNode step : c.get("steps")) {
            Position p = position(step);
            p.setSpeed(step.get("speed").asDouble());
            OverspeedProcessor.updateState(state, p, c.get("limit").asDouble(), c.get("multiplier").asDouble(),
                    c.get("minimalDuration").asLong(), c.get("geofenceId").asLong());
            if (state.getEvent() != null) {
                ObjectNode o = event(index, state.getEvent());
                o.put("speed", state.getEvent().getDouble("speed"));
                o.put("limit", state.getEvent().getDouble(Position.KEY_SPEED_LIMIT));
                o.put("geofenceId", state.getEvent().getGeofenceId());
                events.add(o);
            }
            index++;
        }
        ObjectNode out = MAPPER.createObjectNode();
        out.set("events", events);
        out.put("over", state.getOverspeedState());
        out.put("since", state.getOverspeedTime() == null ? -1 : state.getOverspeedTime().getTime());
        out.put("geofenceId", state.getOverspeedGeofenceId());
        return out;
    }

    private static ObjectNode motion(JsonNode c) {
        TripsConfig config = new TripsConfig(c.get("tripDistance").asDouble(), c.get("tripDuration").asLong(),
                c.get("parkingDuration").asLong(), c.get("noDataDuration").asLong(),
                c.get("useIgnition").asBoolean(), false);
        MotionState state = new MotionState();
        ArrayNode events = MAPPER.createArrayNode();
        Position last = null;
        int index = 0;
        for (JsonNode step : c.get("steps")) {
            Position p = position(step);
            boolean moving = step.get("motion").asBoolean();
            p.set(Position.KEY_TOTAL_DISTANCE, step.get("distance").asDouble());
            if (!step.get("ignition").isNull()) {
                p.set(Position.KEY_IGNITION, step.get("ignition").asBoolean());
            }
            MotionProcessor.updateState(state, last, p, moving, config);
            if (state.getEvent() != null) {
                events.add(event(index, state.getEvent()));
            }
            last = p;
            index++;
        }
        ObjectNode out = MAPPER.createObjectNode();
        out.set("events", events);
        out.put("streak", state.getMotionStreak());
        out.put("moving", state.getMotionState());
        out.put("positionId", state.getMotionPositionId());
        out.put("since", state.getMotionTime() == null ? -1 : state.getMotionTime().getTime());
        out.put("distance", state.getMotionDistance());
        return out;
    }
}
