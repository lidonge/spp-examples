package demo.genapp;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import pilot.CustomerMenuArea;
import pilot.PolicyMenuArea;
import pilot.spp.DemoBridge;

/**
 * Plays the role of the CICS terminal: validates field shape, fills the menu map of the headless GENAPP front end
 * and runs it. Every business decision (menu action, entry checks, return codes, messages, rollbacks) is taken by
 * the generated S++ scenarios, whose request and response are returned with each operation.
 */
final class Ops {
    record Field(String name, String label, int width, boolean numeric) {}

    static final Map<String, String> PROGRAMS = Map.of("customer", "LGTESTC1", "motor", "LGTESTP1",
            "endowment", "LGTESTP2", "house", "LGTESTP3", "commercial", "LGTESTP4");
    static final Map<String, String> OPTIONS = Map.of("inquire", "1", "add", "2", "delete", "3", "update", "4");
    static final String[] TABLES = {"CUSTOMER", "POLICY", "MOTOR", "HOUSE", "ENDOWMENT", "COMMERCIAL", "KSDSCUST", "KSDSPOLY", "GENACNTL"};

    final Map<String, List<Field>> forms = new LinkedHashMap<>();
    private final DemoBridge bridge = new DemoBridge();

    Ops() {
        List<Field> customer = new ArrayList<>();
        customer.add(new Field("customerNumber", "Customer number", 10, true));
        for (CustomerMenuArea.Contact c : CustomerMenuArea.Contact.values()) {
            customer.add(new Field(c.field, label(c.field), c.field.equals("email") ? 27 : c.width, false));
        }
        forms.put("customer", customer);
        forms.put("motor", policy(PolicyMenuArea.MOTOR));
        forms.put("endowment", policy(PolicyMenuArea.ENDOWMENT));
        forms.put("house", policy(PolicyMenuArea.HOUSE));
        forms.put("commercial", policy(PolicyMenuArea.COMMERCIAL));
    }

    private static List<Field> policy(PolicyMenuArea layout) {
        List<Field> out = new ArrayList<>();
        for (PolicyMenuArea.Field f : layout.fields()) {
            if (f.name().equals("option") || f.name().equals("message")) continue;
            out.add(new Field(f.name(), label(f.name()), f.mapWidth(), f.displayNumber()));
        }
        return out;
    }

    private static String label(String name) {
        StringBuilder sb = new StringBuilder();
        for (char c : name.toCharArray()) {
            if (Character.isUpperCase(c)) sb.append(' ').append(Character.toLowerCase(c)); else sb.append(c);
        }
        return Character.toUpperCase(sb.charAt(0)) + sb.substring(1);
    }

    ObjectNode formsJson() {
        ObjectNode out = Engine.MAPPER.createObjectNode();
        forms.forEach((kind, list) -> {
            ArrayNode a = out.putArray(kind);
            list.forEach(f -> a.addObject().put("name", f.name()).put("label", f.label()).put("width", f.width()).put("numeric", f.numeric()));
        });
        return out;
    }

    /** Builds a menu map from visitor input; throws IllegalArgumentException for malformed input. */
    private ObjectNode menu(String kind, String option, JsonNode in) {
        ObjectNode m = Engine.MAPPER.createObjectNode();
        m.put("option", option);
        for (Field f : forms.get(kind)) {
            String v = in.path(f.name()).asText("");
            if (v.length() > f.width()) throw new IllegalArgumentException(f.label() + " is longer than " + f.width() + " characters");
            for (char c : v.toCharArray()) {
                if (c < 32 || c > 126) throw new IllegalArgumentException(f.label() + " has unsupported characters");
            }
            if (f.numeric()) {
                v = v.strip();
                if (!v.isEmpty() && !v.matches("[0-9]+")) throw new IllegalArgumentException(f.label() + " must be digits only");
            }
            if (!v.isEmpty() || !f.numeric()) m.put(f.name(), v);
            else if (kind.equals("customer")) m.put(f.name(), "0");
        }
        return m;
    }

    /** Runs one operation: the same menu transaction the CICS terminal would send. */
    ObjectNode run(Connection db, String kind, String action, JsonNode in) throws Exception {
        String program = PROGRAMS.get(kind);
        String option = OPTIONS.get(action);
        if (program == null || option == null) throw new IllegalArgumentException("unknown operation");
        if (kind.equals("customer") && action.equals("delete")) {
            throw new IllegalArgumentException("GENAPP has no customer delete; the customer menu accepts options 1, 2 and 4 only.");
        }
        if (kind.equals("commercial") && action.equals("update")) {
            throw new IllegalArgumentException("The commercial policy menu has no update in this conversion (add, inquire and delete only).");
        }
        ObjectNode menu = menu(kind, option, in);
        ObjectNode edit = action.equals("update") ? menu(kind, option, in) : null;
        if (action.equals("update")) {
            // Update first inquires the selected policy/customer by key, then applies the edited fields.
            ObjectNode select = Engine.MAPPER.createObjectNode().put("option", option);
            select.put("customerNumber", menu.path("customerNumber").asText());
            if (!kind.equals("customer")) select.put("policyNumber", menu.path("policyNumber").asText());
            menu = menu(kind, option, select);
        }
        DemoBridge.Result r = bridge.run(db, program, menu, edit);
        if (!r.abend().isEmpty()) db.rollback();
        ObjectNode out = Engine.MAPPER.createObjectNode();
        out.put("program", program).put("abend", r.abend());
        ArrayNode replies = out.putArray("replies");
        if (r.replies() != null) r.replies().forEach(replies::add);
        out.set("trace", Engine.MAPPER.valueToTree(r.trace()));
        return out;
    }

    /** Two synthetic customers added through the real customer-add transaction. */
    void seed(Connection db) throws Exception {
        String[][] people = {{"Alice", "Example", "1985-03-14", "Rose Cottage", "12", "AB12CD", "01234567890", "07123456789", "alice@example.test"},
                {"Bob", "Sample", "1990-11-02", "Oak House", "7B", "EF34GH", "01987654321", "07987654321", "bob@example.test"}};
        for (String[] p : people) {
            ObjectNode f = Engine.MAPPER.createObjectNode();
            String[] names = {"firstName", "lastName", "birthDate", "houseName", "houseNumber", "postcode", "homePhone", "mobilePhone", "email"};
            for (int i = 0; i < names.length; i++) f.put(names[i], p[i]);
            run(db, "customer", "add", f);
        }
    }

    // ---- table snapshots for the "rows changed" and "my data" panes ----

    static Map<String, List<List<String>>> snapshot(Connection db) throws Exception {
        Map<String, List<List<String>>> out = new LinkedHashMap<>();
        for (String t : TABLES) {
            List<List<String>> rows = new ArrayList<>();
            try (Statement st = db.createStatement(); ResultSet rs = st.executeQuery("SELECT * FROM " + t + " ORDER BY 1")) {
                int n = rs.getMetaData().getColumnCount();
                List<String> head = new ArrayList<>();
                for (int i = 1; i <= n; i++) head.add(rs.getMetaData().getColumnLabel(i));
                rows.add(head);
                while (rs.next()) {
                    List<String> row = new ArrayList<>();
                    for (int i = 1; i <= n; i++) row.add(cell(rs, i));
                    rows.add(row);
                }
            }
            out.put(t, rows);
        }
        return out;
    }

    private static String cell(ResultSet rs, int i) throws Exception {
        String s;
        if (rs.getMetaData().getColumnType(i) == java.sql.Types.VARBINARY) {
            byte[] b = rs.getBytes(i);
            StringBuilder sb = new StringBuilder();
            for (byte x : b) sb.append(x >= 32 && x < 127 ? (char) x : '.');
            s = sb.toString();
        } else {
            s = rs.getString(i);
        }
        if (s == null) return "NULL";
        s = s.stripTrailing();
        return s.length() > 70 ? s.substring(0, 70) + "..." : s;
    }

    static ObjectNode tablesJson(Map<String, List<List<String>>> snap) {
        ObjectNode out = Engine.MAPPER.createObjectNode();
        snap.forEach((t, rows) -> out.set(t, Engine.MAPPER.valueToTree(rows)));
        return out;
    }

    /** Rows added or removed per table (an update shows as the old row removed and the new row added). */
    static ObjectNode diff(Map<String, List<List<String>>> before, Map<String, List<List<String>>> after) {
        ObjectNode out = Engine.MAPPER.createObjectNode();
        for (String t : TABLES) {
            List<List<String>> b = before.get(t), a = after.get(t);
            List<List<String>> removed = new ArrayList<>(b.subList(1, b.size())), added = new ArrayList<>(a.subList(1, a.size()));
            for (List<String> row : new ArrayList<>(removed)) if (added.remove(row)) removed.remove(row);
            if (removed.isEmpty() && added.isEmpty()) continue;
            ObjectNode c = out.putObject(t.toLowerCase(Locale.ROOT));
            c.set("columns", Engine.MAPPER.valueToTree(a.get(0)));
            c.set("removed", Engine.MAPPER.valueToTree(removed));
            c.set("added", Engine.MAPPER.valueToTree(added));
        }
        return out;
    }
}
