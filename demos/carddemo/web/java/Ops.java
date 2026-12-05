package demo.carddemo;

import static demo.carddemo.Data.fixed;
import static demo.carddemo.Data.pad;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Terminal/file layer of the demo: it plays the role of the CICS screen and the keyed files around the generated S++
 * scenarios. Every business decision (validation order, outcome, amounts, identifiers, paging) is taken by the
 * generated S++ scenarios; this class only prepares their facts and applies their results to the visitor's data.
 */
final class Ops {
    private final Engine engine;
    private final JsonNode locale;

    Ops(Engine engine) throws Exception {
        this.engine = engine;
        try (InputStream in = Ops.class.getResourceAsStream("/locale/en.json")) {
            locale = Engine.MAPPER.readTree(in);
        }
    }

    private ObjectNode o() { return Engine.MAPPER.createObjectNode(); }
    private ArrayNode a() { return Engine.MAPPER.createArrayNode(); }
    private String msg(String group, String outcome) { return locale.path(group).path(outcome).asText(""); }
    private static boolean numeric(String t) { return t.matches("[0-9]+"); }
    private static String s(JsonNode p, String f) { String v = p.path(f).asText(""); return v; }

    private ObjectNode result(String message) {
        ObjectNode r = o();
        r.put("message", message);
        return r;
    }

    // ---------------------------------------------------------------- sign-on (COSGN00C)
    ObjectNode signOn(Data d, JsonNode in, Session session) throws Exception {
        String id = fixed(s(in, "userId"), 8), pw = fixed(s(in, "password"), 8);
        ObjectNode creds = o();
        creds.put("userId", id.toUpperCase()).put("password", pw.toUpperCase())
                .put("userIdMissing", id.isBlank()).put("passwordMissing", pw.isBlank())
                .put("securityAvailable", true);
        engine.seedUsers(d.tables.get("USER_SECURITY"));
        ObjectNode req = o();
        req.set("signOnCredentials", creds);
        req.set("userSecurityRow", o());
        req.set("userSecurityRows", a());
        req.set("signOnResult", o());
        ObjectNode res = engine.call("signOn", req);
        JsonNode r = res.path("signOnResult");
        String outcome = r.path("outcome").asText();
        ObjectNode out = result(msg("signOnMessages", outcome));
        out.put("outcome", outcome);
        if (outcome.equals("Authenticated")) {
            session.user = r.path("userId").asText().trim();
            session.userType = r.path("userType").asText();
            out.put("user", session.user).put("userType", session.userType);
            out.put("destination", r.path("destination").asText());
        }
        return out;
    }

    // ---------------------------------------------------------------- account view (COACTVWC)
    private static String money(long cents) {
        String sign = cents < 0 ? "-" : "";
        long abs = Math.abs(cents);
        return sign + String.format("%,d.%02d", abs / 100, abs % 100);
    }

    ObjectNode accountView(Data d, JsonNode in) {
        String requestId = fixed(s(in, "account"), 11);
        JsonNode xref = find(d, "CARD_XREF", "account", requestId);
        JsonNode account = find(d, "CARD_ACCOUNT", "id", requestId);
        JsonNode customer = xref == null ? null : findNum(d, "CARD_CUSTOMER", "customer", xref.path("customer").asLong());
        ObjectNode facts = o();
        facts.put("supplied", !(requestId.isBlank() || requestId.trim().equals("*")));
        facts.put("numeric", numeric(requestId));
        facts.put("nonzero", !requestId.equals("0".repeat(11)));
        facts.put("crossReference", xref != null ? "Found" : "Missing");
        facts.put("account", account != null ? "Found" : "Missing");
        facts.put("customer", customer != null ? "Found" : "Missing");
        ObjectNode req = o();
        req.set("accountViewFacts", facts);
        req.set("accountViewPlan", o());
        JsonNode plan = engine.call("viewCardAccount", req).path("accountViewPlan");
        String outcome = plan.path("outcome").asText();
        String accountId = plan.path("clearAccountId").asBoolean() ? "0".repeat(11) : requestId;
        String customerId = xref != null && plan.path("useCrossReferenceIdentity").asBoolean()
                ? pad(xref.path("customer").asLong(), 9) : "";
        JsonNode view = locale.path("accountView");
        String message = view.path(outcome).asText("").replace("{account}", accountId).replace("{customer}", customerId);
        ObjectNode out = result(message);
        out.put("outcome", outcome);
        if (plan.path("includeAccount").asBoolean() && account != null) {
            ObjectNode r = out.putObject("account");
            r.put("Account ID", account.path("id").asText()).put("Active", account.path("active").asText())
                    .put("Current balance", money(account.path("balance").asLong()))
                    .put("Credit limit", money(account.path("creditLimit").asLong()))
                    .put("Cash credit limit", money(account.path("cashLimit").asLong()))
                    .put("Opened", account.path("opened").asText()).put("Expires", account.path("expires").asText())
                    .put("Reissued", account.path("reissued").asText())
                    .put("Cycle credit", money(account.path("credit").asLong()))
                    .put("Cycle debit", money(account.path("debit").asLong()))
                    .put("Group", account.path("accountGroup").asText());
        }
        if (plan.path("includeCustomer").asBoolean() && customer != null) {
            ObjectNode r = out.putObject("customer");
            r.put("Customer ID", pad(customer.path("customer").asLong(), 9))
                    .put("Name", customer.path("first").asText() + " " + customer.path("last").asText())
                    .put("Address", customer.path("address1").asText() + ", " + customer.path("city").asText()
                            + " " + customer.path("state").asText() + " " + customer.path("zip").asText())
                    .put("Phone", customer.path("phone1").asText()).put("FICO score", customer.path("fico").asInt());
        }
        return out;
    }

    // ---------------------------------------------------------------- card list (COCRDLIC)
    private static String filterKind(String value) {
        if (value.chars().allMatch(c -> c == '0') || value.isBlank()) return "Absent";
        return numeric(value) ? "Valid" : "Invalid";
    }

    ObjectNode cardList(Data d, JsonNode in) throws Exception {
        String action = s(in, "action");
        if (action.isEmpty()) action = "Refresh";
        String account = fixed(s(in, "account"), 11), card = fixed(s(in, "card"), 16);
        if (action.equals("Refresh")) d.cardListCursor = Data.emptyCursor();
        ObjectNode request = o();
        request.put("action", action).put("accountFilter", filterKind(account)).put("cardFilter", filterKind(card))
                .put("account", account).put("card", card);
        ObjectNode plan = o();
        plan.set("cardListRequest", request);
        plan.set("cardListCursor", d.cardListCursor.deepCopy());
        plan.set("cardListResponse", o());
        ObjectNode state = engine.call("planCardList", plan);
        JsonNode cursor = state.path("cardListCursor");
        JsonNode result = state.path("cardListResponse");
        List<ObjectNode> cards = new ArrayList<>();
        d.tables.get("CARD_MASTER").forEach(r -> cards.add((ObjectNode) r));
        cards.sort(Comparator.comparing(r -> r.path("card").asText()));
        ArrayNode page = a();
        if (result.path("browse").asBoolean()) {
            String anchor = result.path("anchor").asText();
            boolean desc = result.path("descending").asBoolean();
            int start = 0;
            while (start < cards.size() && cards.get(start).path("card").asText().compareTo(anchor) < 0) start++;
            List<ObjectNode> read;
            if (desc) {
                read = new ArrayList<>();
                if (start != cards.size()) for (int i = start - 1; i >= 0; i--) read.add(cards.get(i));
            } else {
                read = cards.subList(start, cards.size());
            }
            ArrayNode stream = a();
            for (ObjectNode r : read) {
                stream.addObject().put("card", r.path("card").asText()).put("account", pad(r.path("account").asLong(), 11))
                        .put("status", r.path("active").asText());
            }
            ObjectNode complete = o();
            complete.set("cardListRequest", request);
            complete.set("cardListCursor", cursor.deepCopy());
            complete.set("cardListResponse", result.deepCopy());
            complete.set("cardListRows", stream);
            complete.set("cardListReadResult", o().put("status", "End"));
            state = engine.call("completeCardList", complete);
            cursor = state.path("cardListCursor");
            result = state.path("cardListResponse");
            List<JsonNode> rows = new ArrayList<>();
            state.path("cardListRows").forEach(r -> { if (r.path("position").asInt() > 0) rows.add(r); });
            rows.sort(Comparator.comparingInt(r -> r.path("position").asInt()));
            rows.forEach(page::add);
        }
        d.cardListCursor = (ObjectNode) cursor.deepCopy();
        ObjectNode out = result(msg("cardListResponse", result.path("outcome").asText()));
        out.put("outcome", result.path("outcome").asText());
        out.set("rows", page);
        out.put("page", cursor.path("page").asInt()).put("hasNext", cursor.path("hasNext").asBoolean());
        return out;
    }

    // ---------------------------------------------------------------- card view (COCRDSLC)
    ObjectNode cardView(Data d, JsonNode in) throws Exception {
        boolean selected = in.path("selected").asBoolean();
        String account = fixed(s(in, "account"), 11), card = fixed(s(in, "card"), 16);
        if (!selected) {
            if (account.equals(fixed("*", 11))) account = " ".repeat(11);
            if (card.equals(fixed("*", 16))) card = " ".repeat(16);
        }
        ObjectNode request = o();
        request.put("input", selected ? "Selected" : "Direct").put("account", account).put("card", card)
                .put("accountFilter", filterKind(account)).put("cardFilter", filterKind(card))
                .put("masterAvailable", true);
        ArrayNode rows = a();
        d.tables.get("CARD_MASTER").forEach(r -> {
            ObjectNode p = rows.addObject();
            for (String f : new String[] {"card", "account", "name", "expires", "active"}) p.set(f, r.path(f));
        });
        engine.seedCards(d.tables.get("CARD_MASTER"));
        ObjectNode req = o();
        req.set("cardDetailRequest", request);
        req.set("cardDetailResult", o());
        req.set("cardMasterRow", o());
        req.set("cardMasterRows", a());
        JsonNode detail = engine.call("viewCardDetail", req).path("cardDetailResult");
        ObjectNode out = result(msg("cardDetailResponse", detail.path("outcome").asText()));
        out.put("outcome", detail.path("outcome").asText());
        if (detail.path("outcome").asText().equals("Found")) {
            String expiry = fixed(detail.path("expiry").asText(), 10);
            ObjectNode r = out.putObject("card");
            r.put("Card number", detail.path("card").asText()).put("Account", detail.path("account").asText())
                    .put("Name on card", detail.path("holder").asText().trim())
                    .put("Expiry", expiry.substring(5, 7) + "/" + expiry.substring(0, 4))
                    .put("Active", detail.path("status").asText());
        }
        return out;
    }

    // ---------------------------------------------------------------- card update (COCRDUPC)
    private static final java.util.Map<String, String> UPDATE_ACTIONS = java.util.Map.of();

    private ObjectNode tableRow(JsonNode row) {
        ObjectNode r = o();
        String name = fixed(row.path("name").asText(), 50);
        String exp = fixed(row.path("expires").asText(), 10);
        r.put("card", row.path("card").asText()).put("account", row.path("account").asLong()).put("name", name)
                .put("foldedName", name.toUpperCase()).put("cvv", fixed(row.path("cvv").asText(), 3))
                .put("expires", exp).put("expiryKey", exp.substring(0, 4) + exp.substring(5, 7) + exp.substring(8, 10))
                .put("active", fixed(row.path("active").asText(), 1));
        return r;
    }

    private static String unmask(String text) {
        return text.equals(fixed("*", text.length())) || text.isBlank() ? "\0".repeat(text.length()) : text;
    }

    ObjectNode cardUpdate(Data d, JsonNode in) throws Exception {
        String action = s(in, "action"); // Search, Review, Confirm, Cancel
        String phase = d.cardUpdate.path("phase").asText();
        if (action.equals("Search")) { phase = "Unloaded"; d.cardUpdate = o().put("phase", "Unloaded"); }
        String account = fixed(s(in, "account"), 11), card = fixed(s(in, "card"), 16);
        if (!action.equals("Search")) { account = d.cardUpdate.path("account").asText(account); card = d.cardUpdate.path("card").asText(card); }
        String name = fixed(s(in, "name"), 50), active = fixed(s(in, "active"), 1);
        String day = fixed(s(in, "day"), 2), month = fixed(s(in, "month"), 2), year = fixed(s(in, "year"), 4);
        if (!action.equals("Review")) {
            // only Review carries a new proposal; later steps reuse the stored draft
            JsonNode draft = d.cardUpdate.path("draft");
            if (draft.isObject()) {
                name = draft.path("name").asText(name); active = draft.path("active").asText(active);
                day = draft.path("day").asText(day); month = draft.path("month").asText(month); year = draft.path("year").asText(year);
            }
        }
        boolean direct = action.equals("Search");
        if (direct) { account = unmask(account); card = unmask(card); }
        JsonNode beforeStored = d.cardUpdate.path("before");
        ObjectNode before = beforeStored.isObject() ? (ObjectNode) beforeStored.deepCopy() : tableRow(o().put("card", "").put("account", 0)
                .put("name", "").put("expires", "").put("active", "").put("cvv", ""));
        name = unmask(name); active = unmask(active); month = unmask(month); year = unmask(year);
        ObjectNode proposed = o();
        proposed.put("card", card).put("submittedAccount", numeric(account) ? Long.parseLong(account) : 0)
                .put("holder", name).put("canonicalHolder", name.toUpperCase()).put("status", active)
                .put("expiration", year + "-" + month + "-" + day).put("expirationComponents", year + month + day);
        String[] st = {phase};
        ObjectNode facts = o();
        facts.put("action", action.equals("Search") ? "Search" : action).put("state", phase).put("account", account).put("card", card)
                .put("beforeAccount", pad(before.path("account").asLong(), 11)).put("accountFilter", filterKind(account))
                .put("cardFilter", filterKind(card)).put("masterAvailable", true)
                .put("nameSupplied", !(name.equals("\0".repeat(50)) || name.equals("0".repeat(50))))
                .put("nameAlphabetic", name.matches("[A-Za-z ]+"))
                .put("month", numeric(month) ? Integer.parseInt(month) : -1)
                .put("year", numeric(year) ? Integer.parseInt(year) : -1)
                .put("beforeReviewExpiry", before.path("expiryKey").asText().toUpperCase())
                .put("proposalReviewExpiry", (year + month + day).toUpperCase())
                .put("beforeReviewStatus", before.path("active").asText().toUpperCase())
                .put("proposalReviewStatus", active.toUpperCase());
        ObjectNode images = o();
        images.set("beforeCard", before);
        images.set("proposedCard", proposed);
        ArrayNode fixtureRows = a();
        d.tables.get("CARD_MASTER").forEach(r -> fixtureRows.add(tableRow(r)));
        engine.seedCards(o().set("rows", fixtureRows));
        ObjectNode req = o();
        req.set("cardUpdateFacts", facts);
        req.set("cardMasterRow", o());
        req.set("cardMasterRows", a());
        req.set("cardUpdateImages", images);
        req.set("cardUpdateResult", o());
        ObjectNode res = engine.call("updateCard", req);
        JsonNode plan = res.path("cardUpdateResult");
        String newPhase = plan.path("state").asText(), outcome = plan.path("outcome").asText();
        // Persist what the S++ scenario wrote to the card table (Confirm only).
        boolean rewritten = newPhase.equals("Completed") && plan.path("persist").asBoolean();
        if (rewritten) {
            for (JsonNode row : engine.readCards()) {
                for (JsonNode own : d.tables.get("CARD_MASTER")) {
                    if (own.path("card").asText().equals(row.path("card").asText()) && row.path("card").asText().equals(plan.path("card").asText())) {
                        ObjectNode w = (ObjectNode) own;
                        w.put("account", row.path("account").asLong()).put("name", fixed(row.path("name").asText(), 50))
                                .put("expires", row.path("expires").asText()).put("active", row.path("active").asText())
                                .put("cvv", row.path("cvv").asText());
                        w.put("foldedName", row.path("name").asText().toUpperCase());
                        String e = row.path("expires").asText();
                        w.put("expiryKey", e.length() >= 10 ? e.substring(0, 4) + e.substring(5, 7) + e.substring(8, 10) : "");
                    }
                }
            }
        }
        ObjectNode out = result(msg("cardUpdateResponse", outcome));
        out.put("outcome", outcome).put("phase", newPhase);
        ObjectNode newState = o();
        newState.put("phase", newPhase).put("account", plan.path("account").asText(account)).put("card", plan.path("card").asText(card));
        ObjectNode shown = null;
        if (newPhase.equals("Details")) {
            JsonNode current;
            if (List.of("Loaded", "Missing", "ReadError", "Stale").contains(outcome)) {
                current = outcome.equals("Stale") ? res.path("cardMasterRow")
                        : (res.path("cardMasterRows").size() > 0 ? res.path("cardMasterRows").get(0) : null);
                if (current == null || current.isEmpty()) current = null;
            } else {
                current = res.path("cardUpdateImages").path("beforeCard");
            }
            if (current != null) {
                shown = tableRow(current);
                newState.set("before", shown);
            } else {
                newState.set("before", before);
            }
        } else if (!newPhase.equals("Unloaded")) {
            newState.set("before", res.path("cardUpdateImages").path("beforeCard").deepCopy());
            JsonNode dr = res.path("cardUpdateImages").path("proposedCard");
            newState.set("draft", o().put("name", dr.path("holder").asText()).put("active", dr.path("status").asText())
                    .put("day", day).put("month", month).put("year", year));
        }
        d.cardUpdate = newState;
        if (newPhase.equals("Details") && shown != null) {
            String e = shown.path("expiryKey").asText();
            out.set("form", o().put("account", pad(shown.path("account").asLong(), 11)).put("card", shown.path("card").asText())
                    .put("name", shown.path("name").asText().trim()).put("active", shown.path("active").asText())
                    .put("month", e.length() == 8 ? e.substring(4, 6) : "").put("year", e.length() == 8 ? e.substring(0, 4) : "")
                    .put("day", e.length() == 8 ? e.substring(6, 8) : ""));
        }
        if (newPhase.equals("AwaitingConfirmation")) {
            out.set("review", o().put("name", name.trim()).put("active", active).put("expiry", year + "-" + month + "-" + day));
        }
        return out;
    }

    // ---------------------------------------------------------------- transactions (COTRN00C / COTRN01C / COTRN02C)
    private static final java.text.DecimalFormat AMT = new java.text.DecimalFormat("00000000");

    static String amountDisplay(long cents) {
        long abs = Math.abs(cents) % 10_000_000_000L;
        return (cents < 0 ? "-" : "+") + AMT.format(abs / 100) + "." + pad(abs % 100, 2);
    }

    private ObjectNode txnRow(JsonNode r) {
        ObjectNode x = o();
        String original = fixed(r.path("original").asText(), 26);
        x.put("id", r.path("id").asText()).put("date", original.substring(5, 7) + "/" + original.substring(8, 10) + "/" + original.substring(2, 4))
                .put("description", r.path("description").asText()).put("amount", amountDisplay(r.path("amount").asLong()));
        return x;
    }

    ObjectNode txnList(Data d, JsonNode in) {
        String direction = s(in, "direction"); // Search, Next, Previous
        String reference = fixed(s(in, "reference"), 16);
        ObjectNode st = d.txnBrowse;
        List<String> keys = new ArrayList<>();
        d.tables.get("TRANSACTIONS").forEach(r -> keys.add(r.path("id").asText()));
        java.util.Collections.sort(keys);
        List<String> page = new ArrayList<>();
        String result = "Ready";
        switch (direction) {
            case "Previous" -> {
                String anchor = fixed(st.path("first").asText(), 16);
                int stop = 0;
                while (stop < keys.size() && keys.get(stop).compareTo(anchor) <= 0) stop++;
                if (stop == 0) result = "Missing";
                else {
                    for (int i = stop - 2; i >= Math.max(0, stop - 12); i--) page.add(keys.get(i));
                }
            }
            case "Next" -> {
                if (st.path("last").asText().isBlank()) {
                    if (keys.isEmpty()) result = "Missing";
                } else {
                    String anchor = fixed(st.path("last").asText(), 16);
                    int start = 0;
                    while (start < keys.size() && keys.get(start).compareTo(anchor) < 0) start++;
                    if (start == keys.size()) result = "Missing";
                    else { start++; page = new ArrayList<>(keys.subList(start, Math.min(keys.size(), start + 11))); }
                }
            }
            default -> {
                int start = 0;
                if (numeric(reference)) while (start < keys.size() && keys.get(start).compareTo(reference) < 0) start++;
                if (start == keys.size()) result = "Missing";
                else page = new ArrayList<>(keys.subList(start, Math.min(keys.size(), start + 11)));
            }
        }
        ObjectNode facts = o();
        facts.put("direction", direction).put("startResult", result).put("referencePresent", !reference.isBlank())
                .put("referenceNumeric", numeric(reference)).put("priorPage", st.path("page").asInt())
                .put("priorHasNext", st.path("hasNext").asBoolean()).put("availableRows", page.size());
        ObjectNode req = o();
        req.set("transactionBrowseFacts", facts);
        req.set("transactionBrowsePlan", o());
        JsonNode plan = engine.call("browseCardTransactions", req).path("transactionBrowsePlan");
        page = new ArrayList<>(page.subList(0, Math.min(page.size(), plan.path("rowCount").asInt())));
        if (direction.equals("Previous")) java.util.Collections.reverse(page);
        String first = plan.path("saveFirst").asBoolean() && !page.isEmpty() ? page.get(0) : st.path("first").asText();
        String last = plan.path("saveLast").asBoolean() && !page.isEmpty() ? page.get(page.size() - 1) : st.path("last").asText();
        d.txnBrowse = o().put("first", first).put("last", last).put("page", plan.path("page").asInt())
                .put("hasNext", plan.path("hasNext").asBoolean());
        ArrayNode rows = a();
        for (String key : page) for (JsonNode r : d.tables.get("TRANSACTIONS")) if (r.path("id").asText().equals(key)) rows.add(txnRow(r));
        ObjectNode out = result(msg("transactionBrowseResponse", plan.path("outcome").asText()));
        out.put("outcome", plan.path("outcome").asText()).put("page", plan.path("page").asInt())
                .put("hasNext", plan.path("hasNext").asBoolean());
        out.set("rows", rows);
        return out;
    }

    ObjectNode txnView(Data d, JsonNode in) throws Exception {
        String reference = fixed(s(in, "id"), 16);
        ArrayNode rows = a();
        for (JsonNode r : d.tables.get("TRANSACTIONS")) {
            ObjectNode c = (ObjectNode) r.deepCopy();
            c.put("id", fixed(r.path("id").asText(), 16));
            rows.add(c);
        }
        engine.seedJournal(rows);
        ObjectNode req = o();
        req.set("cardJournalRow", o().put("id", reference));
        req.set("cardJournalRows", a());
        req.set("transactionViewFacts", o().put("referencePresent", !reference.isBlank()).put("journalAvailable", true));
        req.set("transactionViewResult", o());
        JsonNode res = engine.call("viewCardTransaction", req).path("transactionViewResult");
        String outcome = res.path("outcome").asText();
        ObjectNode out = result(msg("transactionViewResponse", outcome));
        out.put("outcome", outcome);
        if (res.path("row").isObject()) {
            JsonNode r = res.path("row");
            ObjectNode t = out.putObject("transaction");
            t.put("Transaction ID", r.path("id").asText().trim()).put("Card number", r.path("card").asText())
                    .put("Type", r.path("type").asText()).put("Category", r.path("category").asText())
                    .put("Source", r.path("source").asText()).put("Description", r.path("description").asText())
                    .put("Amount", amountDisplay(r.path("amount").asLong()))
                    .put("Original date", r.path("original").asText()).put("Processed", r.path("processed").asText())
                    .put("Merchant ID", pad(r.path("merchant").asLong(), 9)).put("Merchant", r.path("name").asText())
                    .put("City", r.path("city").asText()).put("ZIP", r.path("zip").asText());
        }
        return out;
    }

    static long unsignedDisplayMove(String source) {
        String compact = source.replace(" ", "").replace(",", "");
        java.util.regex.Matcher m = Pattern.compile("[+-]?([0-9]*)(?:\\.[0-9]*)?[^0-9]*").matcher(compact);
        long signs = compact.chars().filter(c -> c == '+' || c == '-').count();
        if (!m.matches() || signs > 1) return 0;
        return m.group(1).isEmpty() ? 0 : Long.parseLong(m.group(1));
    }

    private static String[] dateResult(String text) {
        if (!text.matches("[0-9]{4}-[0-9]{2}-[0-9]{2}")) return new String[] {"false", "Invalid"};
        try {
            java.time.LocalDate v = java.time.LocalDate.parse(text);
            return new String[] {"true", v.isBefore(java.time.LocalDate.of(1582, 10, 15)) ? "UnsupportedRange" : "Valid"};
        } catch (Exception e) {
            return new String[] {"true", "Invalid"};
        }
    }

    private static final String[][] ADD_FIELDS = {{"account", "11"}, {"card", "16"}, {"type", "2"}, {"category", "4"},
        {"source", "10"}, {"description", "60"}, {"amount", "12"}, {"original", "10"}, {"processed", "10"},
        {"merchant", "9"}, {"name", "30"}, {"city", "25"}, {"zip", "10"}, {"confirm", "1"}};

    ObjectNode txnAdd(Data d, JsonNode in) {
        java.util.Map<String, String> r = new java.util.LinkedHashMap<>();
        for (String[] f : ADD_FIELDS) r.put(f[0], fixed(s(in, f[0]), Integer.parseInt(f[1])));
        ObjectNode key = o();
        key.put("accountPresent", !r.get("account").isBlank()).put("accountNumeric", numeric(r.get("account")))
                .put("cardPresent", !r.get("card").isBlank()).put("cardNumeric", numeric(r.get("card")));
        ObjectNode req = o();
        req.set("transactionAddKey", key);
        req.set("transactionAddPlan", o());
        JsonNode plan = engine.call("routeTransactionAdd", req).path("transactionAddPlan");
        String route = plan.path("outcome").asText();
        String newId = "";
        if (route.equals("FindAccount") || route.equals("FindCard")) {
            String column = route.equals("FindAccount") ? "account" : "card";
            JsonNode xref = find(d, "CARD_XREF", column, r.get(column));
            String lastId = "";
            for (JsonNode t : d.tables.get("TRANSACTIONS")) if (t.path("id").asText().compareTo(lastId) > 0) lastId = t.path("id").asText();
            if (xref != null) { r.put("account", xref.path("account").asText()); r.put("card", xref.path("card").asText()); }
            String amount = r.get("amount");
            boolean fmt = amount.matches("[+-][0-9]{8}\\.[0-9]{2}");
            long cents = fmt ? Long.parseLong(amount.replace(".", "")) : 0;
            String[] od = dateResult(r.get("original")), pd = dateResult(r.get("processed"));
            ObjectNode facts = o();
            facts.put("route", route).put("lookup", xref != null ? "Found" : "Missing").put("browse", "Found")
                    .put("copyLast", false).put("typeNumeric", numeric(r.get("type"))).put("categoryNumeric", numeric(r.get("category")))
                    .put("merchantNumeric", numeric(r.get("merchant"))).put("amountFormat", fmt).put("amount", cents)
                    .put("originalDateFormat", Boolean.parseBoolean(od[0])).put("originalDate", od[1])
                    .put("processedDateFormat", Boolean.parseBoolean(pd[0])).put("processedDate", pd[1])
                    .put("confirmation", confirmation(r.get("confirm"))).put("previousId", unsignedDisplayMove(lastId));
            String[][] present = {{"type", "type"}, {"category", "category"}, {"source", "source"}, {"description", "description"},
                {"amount", "amount"}, {"originalDate", "original"}, {"processedDate", "processed"}, {"merchant", "merchant"},
                {"name", "name"}, {"city", "city"}, {"zip", "zip"}};
            for (String[] p : present) facts.put(p[0] + "Present", !r.get(p[1]).isBlank());
            ObjectNode e = o();
            e.set("transactionAddFacts", facts);
            e.set("transactionAddPlan", o());
            plan = engine.call("assessTransactionAdd", e).path("transactionAddPlan");
            if (plan.path("outcome").asText().equals("Insert")) {
                String attempted = pad(plan.path("transactionId").asLong(), 16);
                boolean dup = false;
                for (JsonNode t : d.tables.get("TRANSACTIONS")) if (t.path("id").asText().equals(attempted)) dup = true;
                if (!dup) {
                    ObjectNode t = d.add("TRANSACTIONS");
                    t.put("id", attempted).put("card", r.get("card")).put("type", r.get("type")).put("category", r.get("category"))
                            .put("source", r.get("source").trim()).put("description", r.get("description").trim())
                            .put("amount", plan.path("amount").asLong())
                            .put("original", r.get("original").trim() + "-00.00.00.000000")
                            .put("processed", r.get("processed").trim() + "-00.00.00.000000")
                            .put("merchant", Long.parseLong(r.get("merchant"))).put("name", r.get("name").trim())
                            .put("city", r.get("city").trim()).put("zip", r.get("zip").trim());
                    newId = attempted;
                }
                ObjectNode w = o();
                w.set("transactionAddWriteResult", o().put("status", dup ? "Duplicate" : "Written"));
                w.set("transactionAddPlan", plan.deepCopy());
                plan = engine.call("reportTransactionAdd", w).path("transactionAddPlan");
            }
        }
        ObjectNode out = result(msg("transactionAddResponse", plan.path("outcome").asText()).replace("{transaction_id}", newId));
        out.put("outcome", plan.path("outcome").asText()).put("transactionId", newId);
        return out;
    }

    private static String confirmation(String c) {
        return switch (c.trim().toUpperCase()) { case "" -> "Unspecified"; case "Y" -> "Yes"; case "N" -> "No"; default -> "Invalid"; };
    }

    // ---------------------------------------------------------------- bill payment (COBIL00C)
    private int ordinal;

    ObjectNode billPay(Data d, JsonNode in) {
        String rawAccount = s(in, "account");
        boolean present = !rawAccount.isBlank();
        String accountId = pad(unsignedDisplayMove(rawAccount), 11);
        String confirmation = confirmation(s(in, "confirm"));
        JsonNode account = confirmation.equals("Yes") || confirmation.equals("Unspecified") ? find(d, "CARD_ACCOUNT", "id", accountId) : null;
        long balance = account != null ? account.path("balance").asLong() : 0;
        String lastId = "";
        for (JsonNode t : d.tables.get("TRANSACTIONS")) if (t.path("id").asText().compareTo(lastId) > 0) lastId = t.path("id").asText();
        ObjectNode facts = o();
        facts.put("accountIdPresent", present).put("confirmation", confirmation)
                .put("lookup", account != null ? "Found" : "NotFound").put("previousTransactionId", unsignedDisplayMove(lastId));
        ObjectNode position = o();
        position.put("positionId", accountId + "/" + (++ordinal)).put("balance", balance);
        ObjectNode req = o();
        req.set("billPaymentFacts", facts);
        req.set("billPaymentAccount", position);
        req.set("billPaymentPlan", o());
        JsonNode plan = engine.call("assessBillPayment", req).path("billPaymentPlan");
        String outcome = plan.path("outcome").asText();
        String transactionId = "";
        long newBalance = balance;
        if (outcome.equals("AttemptPayment")) {
            transactionId = pad(plan.path("transactionId").asLong(), 16);
            boolean dup = false;
            for (JsonNode t : d.tables.get("TRANSACTIONS")) if (t.path("id").asText().equals(transactionId)) dup = true;
            if (dup) {
                outcome = "DuplicateTransaction";
            } else {
                JsonNode xref = find(d, "CARD_XREF", "account", accountId);
                String stamp = java.time.LocalDateTime.now(java.time.ZoneOffset.UTC)
                        .format(java.time.format.DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")) + ".000000";
                ObjectNode t = d.add("TRANSACTIONS");
                t.put("id", transactionId).put("card", xref != null ? xref.path("card").asText() : "").put("type", "02")
                        .put("category", "0002").put("source", "POS TERM").put("description", "BILL PAYMENT - ONLINE")
                        .put("amount", plan.path("amount").asLong()).put("original", stamp).put("processed", stamp)
                        .put("merchant", 999999999L).put("name", "BILL PAYMENT").put("city", "N/A").put("zip", "N/A");
                outcome = "Paid";
            }
            ObjectNode settle = o();
            settle.set("billPaymentAccount", position.deepCopy());
            settle.set("billPaymentPlan", plan.deepCopy());
            settle.set("billPaymentLeg", o().put("positionId", position.path("positionId").asText()).put("clearing", 0));
            JsonNode settled = engine.call("settleBillPayment", settle);
            newBalance = settled.path("billPaymentAccount").path("balance").asLong();
            long clearing = settled.path("billPaymentLeg").path("clearing").asLong();
            if (clearing != plan.path("amount").asLong() || newBalance + clearing != balance)
                throw new IllegalStateException("Bill payment did not conserve cents");
            ((ObjectNode) account).put("balance", newBalance);
        }
        ObjectNode out = result(msg("billResponse", outcome).replace("{transaction_id}", transactionId));
        out.put("outcome", outcome).put("transactionId", transactionId);
        if (account != null) out.put("balance", money(newBalance));
        if (plan.path("amount").asLong() > 0) out.put("amount", money(plan.path("amount").asLong()));
        return out;
    }

    // ---------------------------------------------------------------- transaction types (COTRTLIC)
    private static Pattern like(String value) {
        StringBuilder sb = new StringBuilder();
        boolean escaped = false;
        String v = value.replaceAll("^ +| +$", "");
        for (char c : v.toCharArray()) {
            if (escaped) { sb.append(Pattern.quote(String.valueOf(c))); escaped = false; }
            else if (c == '\\') escaped = true;
            else if (c == '%') sb.append(".*");
            else if (c == '_') sb.append(".");
            else sb.append(Pattern.quote(String.valueOf(c)));
        }
        if (escaped) { sb.append("%$"); }
        return Pattern.compile(sb.toString(), Pattern.DOTALL);
    }

    private ObjectNode emptyTypeState() {
        ObjectNode s = o();
        s.put("codeFilter", "").put("descriptionFilter", "").put("firstCode", "").put("continuationCode", "")
                .put("page", 0).put("selected", 0).put("hasNext", false).put("finalPageShown", false)
                .put("updateRequested", false).put("deleteRequested", false).set("rows", a());
        return s;
    }

    ObjectNode typeBrowse(Data d, JsonNode in) throws Exception {
        String command = s(in, "command"); // Open, Next, Previous
        ObjectNode state = d.typeBrowse == null || command.equals("Open") ? emptyTypeState() : d.typeBrowse;
        String code = s(in, "code"), description = s(in, "description");
        if (!command.equals("Open")) { code = state.path("codeFilter").asText(); description = state.path("descriptionFilter").asText(); }
        ArrayNode edits = a();
        for (int slot = 1; slot <= 7; slot++) {
            String original = state.path("rows").size() >= slot ? state.path("rows").get(slot - 1).path("description").asText().trim() : "";
            edits.addObject().put("action", "None").put("code", "").put("description", fixed("", 50)).put("validation",
                    "".equalsIgnoreCase(original) ? "Unchanged" : "Missing");
        }
        boolean present = !(code.isEmpty() || code.equals("00") || code.equals("  "));
        Pattern pattern = like(description);
        ArrayNode matches = a();
        d.tables.get("TRANSACTION_TYPE").forEach(r -> { if (pattern.matcher(r.path("description").asText()).find()) matches.add(r.path("code").asText()); });
        ObjectNode request = o();
        request.put("command", command).put("codeFilter", code.replaceAll(" +$", "")).put("descriptionFilter", description.replaceAll(" +$", ""))
                .put("codeFilterPresent", present).put("descriptionFilterPresent", !description.isBlank())
                .put("codeFilterValid", !present || code.matches("[0-9]{2}")).set("descriptionMatches", matches);
        request.set("edits", edits);
        ObjectNode fixture = o();
        ArrayNode types = fixture.putArray("types"), categories = fixture.putArray("categories");
        d.tables.get("TRANSACTION_TYPE").forEach(types::add);
        d.tables.get("TRANSACTION_TYPE_CATEGORY").forEach(categories::add);
        engine.seedTypes(fixture);
        ObjectNode req = o();
        req.set("typeBrowseRequest", request);
        req.set("typeBrowseState", state);
        req.set("typeBrowsePlan", o());
        req.set("transactionTypeRow", o());
        req.set("transactionTypeRows", a());
        req.set("typeMatchedRows", o().set("rows", a()));
        req.set("transactionTypeCategorys", a());
        req.set("typeBrowseResult", o());
        ObjectNode res = engine.call("browseTransactionTypes", req);
        JsonNode result = res.path("typeBrowseResult");
        ObjectNode newState = o();
        res.path("typeBrowseState").fields().forEachRemaining(e -> {
            if (emptyTypeState().has(e.getKey())) newState.set(e.getKey(), e.getValue());
        });
        d.typeBrowse = newState;
        ObjectNode out = result(locale.path("transactionTypeBrowse").path("diagnostic").path(result.path("diagnostic").asText()).asText(""));
        out.put("diagnostic", result.path("diagnostic").asText());
        out.put("notice", locale.path("transactionTypeBrowse").path("notice").path(result.path("notice").asText()).asText(""));
        ArrayNode rows = a();
        result.path("rows").forEach(r -> rows.addObject().put("code", r.path("code").asText()).put("description", r.path("description").asText().trim()));
        out.set("rows", rows);
        out.put("page", newState.path("page").asInt()).put("hasNext", newState.path("hasNext").asBoolean());
        return out;
    }

    // ---------------------------------------------------------------- helpers
    private static JsonNode find(Data d, String table, String field, String value) {
        for (JsonNode r : d.tables.get(table)) if (r.path(field).asText().equals(value)) return r;
        return null;
    }

    private static JsonNode findNum(Data d, String table, String field, long value) {
        for (JsonNode r : d.tables.get(table)) if (r.path(field).asLong() == value) return r;
        return null;
    }
}
