package demo.carddemo;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.util.LinkedHashMap;
import java.util.Map;

/** One visitor's sandbox: a private copy of the synthetic seed data, held in memory and loaded into the engine per call. */
final class Data {
    static final String[] TABLES = {"USER_SECURITY", "CARD_ACCOUNT", "CARD_CUSTOMER", "CARD_XREF", "CARD_MASTER",
        "TRANSACTIONS", "TRANSACTION_TYPE", "TRANSACTION_TYPE_CATEGORY"};
    private static final Map<String, String> KEYS = Map.of("USER_SECURITY", "userId", "CARD_ACCOUNT", "id",
            "CARD_CUSTOMER", "customer", "CARD_XREF", "card", "CARD_MASTER", "card", "TRANSACTIONS", "id",
            "TRANSACTION_TYPE", "code", "TRANSACTION_TYPE_CATEGORY", "code+category");

    final Map<String, ArrayNode> tables = new LinkedHashMap<>();
    ObjectNode cardListCursor;
    ObjectNode txnBrowse;      // first, last, page, hasNext
    ObjectNode cardUpdate;     // phase + images of the card update dialogue
    ObjectNode typeBrowse;     // state of the transaction-type browse

    Data() { reset(); }

    static String key(String table, JsonNode row) {
        String k = KEYS.get(table);
        if (k.contains("+")) return row.path("code").asText() + "/" + row.path("category").asText();
        return row.path(k).asText();
    }

    static String fixed(String v, int w) {
        if (v == null) v = "";
        return v.length() >= w ? v.substring(0, w) : v + " ".repeat(w - v.length());
    }

    static String pad(long n, int w) { return String.format("%0" + w + "d", n); }

    void reset() {
        tables.clear();
        for (String t : TABLES) tables.put(t, Engine.MAPPER.createArrayNode());
        cardListCursor = emptyCursor();
        txnBrowse = Engine.MAPPER.createObjectNode().put("first", "").put("last", "").put("page", 0)
                .put("hasNext", false);
        cardUpdate = Engine.MAPPER.createObjectNode().put("phase", "Unloaded");
        typeBrowse = null;
        seed();
    }

    static ObjectNode emptyCursor() {
        return Engine.MAPPER.createObjectNode().put("firstCard", "").put("firstAccount", "00000000000")
                .put("lastCard", "").put("lastAccount", "00000000000").put("page", 1).put("hasNext", false);
    }

    ObjectNode add(String table) {
        ObjectNode row = Engine.MAPPER.createObjectNode();
        tables.get(table).add(row);
        return row;
    }

    private void seed() {
        user("ADMIN001", "Alex", "Admin", "PASSWORD", "A");
        user("USER0001", "Una", "Visitor", "PASSWORD", "U");
        String[][] cust = {{"Avery", "Sample", "12 Demo Way", "Springfield", "OR", "97001", "720"},
            {"Blake", "Fixture", "48 Test Road", "Riverton", "UT", "84065", "685"},
            {"Casey", "Example", "7 Sample Lane", "Fairview", "OH", "44126", "790"},
            {"Dana", "Synthetic", "301 Mock Street", "Georgetown", "TX", "78626", "640"},
            {"Eli", "Placeholder", "9 Demo Court", "Madison", "WI", "53703", "755"}};
        long[] balance = {123456, 4550, 98000, 0, 25075};
        long[] limit = {500000, 200000, 1000000, 150000, 300000};
        for (int i = 0; i < 5; i++) {
            ObjectNode a = add("CARD_ACCOUNT");
            a.put("id", pad(i + 1, 11)).put("active", "Y").put("balance", balance[i]).put("creditLimit", limit[i])
                    .put("cashLimit", limit[i] / 5).put("opened", "2022-0" + (i + 1) + "-15")
                    .put("expires", "2030-0" + (i + 1) + "-15").put("reissued", "2026-0" + (i + 1) + "-15")
                    .put("credit", 80000 + i * 1000L).put("debit", -(40000 + i * 700L)).put("zip", cust[i][5])
                    .put("accountGroup", i % 2 == 0 ? "GOLD" : "BASIC");
            ObjectNode c = add("CARD_CUSTOMER");
            c.put("customer", 100 + i).put("first", cust[i][0]).put("last", cust[i][1])
                    .put("address1", cust[i][2]).put("city", cust[i][3]).put("state", cust[i][4]).put("zip", cust[i][5])
                    .put("country", "USA").put("phone1", "(555)010-" + pad(100 + i, 4)).put("fico", Integer.parseInt(cust[i][6]));
        }
        int[] owner = {1, 1, 2, 3, 3, 4, 5, 5};
        String[] holder = {"Avery Sample", "Avery Sample", "Blake Fixture", "Casey Example", "Casey Example",
            "Dana Synthetic", "Eli Placeholder", "Eli Placeholder"};
        for (int i = 0; i < 8; i++) {
            String cardNo = "4000" + pad(1000 + i, 12);
            String exp = (2028 + i % 4) + "-" + pad(3 + i, 2) + "-01";
            ObjectNode m = add("CARD_MASTER");
            m.put("card", cardNo).put("account", owner[i]).put("name", fixed(holder[i], 50))
                    .put("foldedName", fixed(holder[i].toUpperCase(), 50)).put("cvv", pad(300 + i * 7, 3))
                    .put("expires", exp).put("expiryKey", exp.replace("-", "")).put("active", i == 4 ? "N" : "Y");
            add("CARD_XREF").put("card", cardNo).put("customer", 99 + owner[i]).put("account", pad(owner[i], 11));
        }
        String[] desc = {"GROCERY STORE", "FUEL STATION", "ONLINE RETAIL", "RESTAURANT", "PHARMACY",
            "AIRLINE TICKET", "STREAMING SERVICE", "HARDWARE STORE", "BOOKSHOP", "TAXI RIDE"};
        for (int i = 1; i <= 30; i++) {
            String card = "4000" + pad(1000 + (i * 3) % 8, 12);
            long amount = 899 + (i * 1373L) % 24000;
            if (i % 9 == 0) amount = -amount;
            String date = "2026-" + pad(1 + (i % 11), 2) + "-" + pad(1 + (i * 7) % 27, 2);
            ObjectNode t = add("TRANSACTIONS");
            t.put("id", pad(i, 16)).put("card", card).put("type", i % 9 == 0 ? "02" : "01").put("category", i % 9 == 0 ? "0002" : "0001")
                    .put("source", "POS TERM").put("description", desc[i % desc.length]).put("amount", amount)
                    .put("original", date + "-10.12.59.000000").put("processed", date + "-12.00.00.000000")
                    .put("merchant", 100000000L + i).put("name", desc[i % desc.length] + " #" + i)
                    .put("city", "Springfield").put("zip", "97001");
        }
        String[][] types = {{"01", "Purchase"}, {"02", "Payment"}, {"03", "Credit"}, {"04", "Authorization"},
            {"05", "Refund"}, {"06", "Reversal"}, {"07", "Adjustment"}, {"08", "Fee"},
            {"09", "Interest"}, {"10", "Cash Advance"}};
        for (String[] t : types) add("TRANSACTION_TYPE").put("code", t[0]).put("description", t[1]);
        String[][] cats = {{"01", "0001", "Regular Sales Draft"}, {"01", "0002", "Regular Cash Advance"},
            {"01", "0003", "Convenience Check Debit"}, {"02", "0002", "Bill Payment"},
            {"03", "0001", "Promotional Credit"}, {"05", "0001", "Merchant Refund"}, {"07", "0001", "Manual Adjustment"}};
        for (String[] c : cats) add("TRANSACTION_TYPE_CATEGORY").put("code", c[0]).put("category", c[1]).put("description", c[2]);
    }

    private void user(String id, String first, String last, String pw, String type) {
        add("USER_SECURITY").put("userId", fixed(id, 8)).put("firstName", fixed(first, 20))
                .put("lastName", fixed(last, 20)).put("password", fixed(pw, 8)).put("userType", type)
                .put("filler", fixed("", 23));
    }

    /** Deep copy of all tables for before/after comparison. */
    Map<String, ArrayNode> snapshot() {
        Map<String, ArrayNode> copy = new LinkedHashMap<>();
        tables.forEach((k, v) -> copy.put(k, v.deepCopy()));
        return copy;
    }

    static ArrayNode diff(Map<String, ArrayNode> before, Map<String, ArrayNode> after) {
        ArrayNode out = Engine.MAPPER.createArrayNode();
        for (String t : TABLES) {
            Map<String, JsonNode> b = new LinkedHashMap<>(), a = new LinkedHashMap<>();
            before.get(t).forEach(r -> b.put(key(t, r), r));
            after.get(t).forEach(r -> a.put(key(t, r), r));
            for (var e : a.entrySet()) {
                JsonNode old = b.get(e.getKey());
                if (old == null) change(out, t, "INSERT", e.getKey(), null, e.getValue());
                else if (!old.equals(e.getValue())) change(out, t, "UPDATE", e.getKey(), old, e.getValue());
            }
            for (var e : b.entrySet()) if (!a.containsKey(e.getKey())) change(out, t, "DELETE", e.getKey(), e.getValue(), null);
        }
        return out;
    }

    private static void change(ArrayNode out, String table, String op, String key, JsonNode before, JsonNode after) {
        ObjectNode c = out.addObject();
        c.put("table", table).put("op", op).put("key", key.trim());
        if (before != null) c.set("before", trimmed(before));
        if (after != null) c.set("after", trimmed(after));
        if (before != null && after != null) {
            ObjectNode changed = c.putObject("changed");
            after.fieldNames().forEachRemaining(f -> {
                if (!before.path(f).equals(after.path(f)))
                    changed.set(f, Engine.MAPPER.createObjectNode().put("from", before.path(f).asText().trim()).put("to", after.path(f).asText().trim()));
            });
        }
    }

    static ObjectNode trimmed(JsonNode row) {
        ObjectNode o = Engine.MAPPER.createObjectNode();
        row.fields().forEachRemaining(e -> {
            if (e.getValue().isTextual()) o.put(e.getKey(), e.getValue().asText().trim());
            else o.set(e.getKey(), e.getValue());
        });
        return o;
    }
}
