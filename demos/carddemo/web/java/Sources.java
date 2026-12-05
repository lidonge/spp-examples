package demo.carddemo;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeSet;
import java.util.regex.Pattern;

/** Side-by-side source listings: public AWS CardDemo COBOL (pinned commit) and the S++ that replaces it. */
final class Sources {
    static final String PIN = "59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e";
    static final String UPSTREAM = "https://github.com/aws-samples/aws-mainframe-modernization-carddemo/blob/" + PIN + "/";

    record Entry(String title, String cobolPath, int[][] cobolRanges, String spp, String scenarios) {}

    static final Map<String, Entry> OPS = new LinkedHashMap<>();
    static {
        OPS.put("signon", new Entry("Sign-on (COSGN00C)", "app/cbl/COSGN00C.cbl", new int[][] {{108, 144}}, "COSGN00C.spp", "signOn"));
        OPS.put("account", new Entry("Account view (COACTVWC)", "app/cbl/COACTVWC.cbl", new int[][] {{649, 686}, {687, 722}}, "COACTVWC.spp", "viewCardAccount"));
        OPS.put("cardlist", new Entry("Card list (COCRDLIC)", "app/cbl/COCRDLIC.cbl", new int[][] {{1003, 1072}}, "COCRDLIC.spp", "planCardList, completeCardList"));
        OPS.put("cardview", new Entry("Card view (COCRDSLC)", "app/cbl/COCRDSLC.cbl", new int[][] {{647, 725}}, "COCRDSLC.spp", "viewCardDetail"));
        OPS.put("cardupdate", new Entry("Card update (COCRDUPC)", "app/cbl/COCRDUPC.cbl", new int[][] {{806, 912}}, "COCRDUPC.spp", "updateCard"));
        OPS.put("txnlist", new Entry("Transaction list (COTRN00C)", "app/cbl/COTRN00C.cbl", new int[][] {{279, 332}}, "COTRN00C.spp", "browseCardTransactions"));
        OPS.put("txnview", new Entry("Transaction view (COTRN01C)", "app/cbl/COTRN01C.cbl", new int[][] {{144, 196}}, "COTRN01C.spp", "viewCardTransaction"));
        OPS.put("txnadd", new Entry("Transaction add (COTRN02C)", "app/cbl/COTRN02C.cbl", new int[][] {{193, 234}, {442, 470}}, "COTRN02C.spp", "routeTransactionAdd, assessTransactionAdd, reportTransactionAdd"));
        OPS.put("billpay", new Entry("Bill payment (COBIL00C)", "app/cbl/COBIL00C.cbl", new int[][] {{154, 248}}, "COBIL00C.spp", "assessBillPayment, settleBillPayment"));
        OPS.put("types", new Entry("Transaction types (COTRTLIC, Db2)", "app/app-transaction-type-db2/cbl/COTRTLIC.cbl", new int[][] {{1096, 1165}, {1603, 1660}}, "COTRTLIC.spp", "browseTransactionTypes"));
    }


    // Declaration names mapped to the COBOL paragraphs they implement.
    // Paragraph names/starts are checked against the specification and the pinned listing.
    private static final Map<String, String> DECLARATIONS = Map.of(
            "signon", """
                    findSignOnUser READ-USER-SEC-FILE
                    assessSignOnCredentials PROCESS-ENTER-KEY
                    verifySignOnPassword READ-USER-SEC-FILE
                    signOn PROCESS-ENTER-KEY READ-USER-SEC-FILE
                    """,
            "account", """
                    assessAccountView 2210-EDIT-ACCOUNT 9000-READ-ACCT
                    viewCardAccount 2210-EDIT-ACCOUNT 9000-READ-ACCT
                    """,
            "cardlist", """
                    prepareCardList 2210-EDIT-ACCOUNT 2220-EDIT-CARD
                    readForwardCardPage 9000-READ-FORWARD 9500-FILTER-RECORDS
                    readPreviousCardPage 9100-READ-BACKWARDS 9500-FILTER-RECORDS
                    planCardList 2210-EDIT-ACCOUNT 2220-EDIT-CARD
                    completeCardList 9000-READ-FORWARD 9100-READ-BACKWARDS 9500-FILTER-RECORDS
                    """,
            "cardview", """
                    findCardMasterRow 9100-GETCARD-BYACCTCARD
                    validateCardDetail 2210-EDIT-ACCOUNT 2220-EDIT-CARD
                    projectCardDetail 9100-GETCARD-BYACCTCARD 1200-SETUP-SCREEN-VARS
                    viewCardDetail 2210-EDIT-ACCOUNT 2220-EDIT-CARD 9000-READ-DATA
                    """,
            "cardupdate", """
                    lockCardMasterRow 9200-WRITE-PROCESSING
                    routeCardUpdate 1210-EDIT-ACCOUNT 1220-EDIT-CARD 2000-DECIDE-ACTION
                    reportCardUpdateLookup 9100-GETCARD-BYACCTCARD
                    reviewCardUpdate 1230-EDIT-NAME 1240-EDIT-CARDSTATUS 1250-EDIT-EXPIRY-MON 1260-EDIT-EXPIRY-YEAR 2000-DECIDE-ACTION
                    checkLockedCardUpdate 9200-WRITE-PROCESSING 9300-CHECK-CHANGE-IN-REC
                    applyApprovedCardUpdate 9200-WRITE-PROCESSING
                    reportCardUpdateSaved 9200-WRITE-PROCESSING
                    reportCardUpdateWriteFailure 9200-WRITE-PROCESSING
                    updateCard 1200-EDIT-MAP-INPUTS 2000-DECIDE-ACTION 9000-READ-DATA 9200-WRITE-PROCESSING
                    """,
            "txnlist", """
                    preserveTransactionBrowseState PROCESS-ENTER-KEY PROCESS-PF7-KEY PROCESS-PF8-KEY
                    planTransactionBrowse STARTBR-TRANSACT-FILE PROCESS-PAGE-FORWARD PROCESS-PAGE-BACKWARD
                    finishTransactionBrowse PROCESS-PAGE-FORWARD PROCESS-PAGE-BACKWARD
                    browseCardTransactions PROCESS-PAGE-FORWARD PROCESS-PAGE-BACKWARD
                    """,
            "txnview", """
                    findCardJournalRows READ-TRANSACT-FILE
                    assessTransactionView PROCESS-ENTER-KEY
                    projectTransactionView PROCESS-ENTER-KEY READ-TRANSACT-FILE
                    viewCardTransaction PROCESS-ENTER-KEY READ-TRANSACT-FILE
                    """,
            "txnadd", """
                    selectTransactionAddKey VALIDATE-INPUT-KEY-FIELDS
                    requireTransactionAddFields VALIDATE-INPUT-DATA-FIELDS
                    validateTransactionAddFields VALIDATE-INPUT-DATA-FIELDS
                    planTransactionAdd READ-CXACAIX-FILE READ-CCXREF-FILE COPY-LAST-TRAN-DATA
                    assignTransactionAddId ADD-TRANSACTION
                    completeTransactionAdd WRITE-TRANSACT-FILE
                    routeTransactionAdd VALIDATE-INPUT-KEY-FIELDS
                    assessTransactionAdd VALIDATE-INPUT-DATA-FIELDS ADD-TRANSACTION READ-CXACAIX-FILE READ-CCXREF-FILE
                    reportTransactionAdd WRITE-TRANSACT-FILE
                    """,
            "billpay", """
                    planBillPayment PROCESS-ENTER-KEY READ-ACCTDAT-FILE
                    assessBillPayment PROCESS-ENTER-KEY READ-ACCTDAT-FILE
                    settleBillPayment PROCESS-ENTER-KEY WRITE-TRANSACT-FILE UPDATE-ACCTDAT-FILE
                    """,
            "types", """
                    readForwardTransactionTypes 8000-READ-FORWARD 9400-OPEN-FORWARD-CURSOR
                    readPreviousTransactionTypes 8100-READ-BACKWARDS 9500-OPEN-BACKWARD-CURSOR
                    initializeTypeBrowse 0000-MAIN
                    inspectTypeBrowseSelection 1210-EDIT-ARRAY 1211-EDIT-ARRAY-DESC 1290-CROSS-EDITS
                    filterTransactionTypes 9400-OPEN-FORWARD-CURSOR 9500-OPEN-BACKWARD-CURSOR
                    editTypeBrowseFilters 1220-EDIT-TYPECD 1230-EDIT-DESC 9100-CHECK-FILTERS
                    decideTypeBrowseAction 0000-MAIN
                    assignTypeDescription 9200-UPDATE-RECORD
                    reportTypeWriteSuccess 9200-UPDATE-RECORD 9300-DELETE-RECORD
                    reportMissingTypeWrite 9200-UPDATE-RECORD 9300-DELETE-RECORD
                    reportTypeWriteError 9200-UPDATE-RECORD 9300-DELETE-RECORD
                    listForwardTypePage 8000-READ-FORWARD
                    listPreviousTypePage 8100-READ-BACKWARDS
                    finishTypeBrowse 2500-SETUP-MESSAGE
                    browseTransactionTypes 0000-MAIN 8000-READ-FORWARD 8100-READ-BACKWARDS 9200-UPDATE-RECORD 9300-DELETE-RECORD
                    """);

    private static final Pattern DECLARATION = Pattern.compile(
            "^\\s*(?:(?:readonly\\s+)?Scenario\\s+\\w+|atomic\\s+(?:calculate|query))\\s+(\\w+)\\s*\\(");

    private final Map<String, ObjectNode> descriptions = new HashMap<>();
    private final Map<String, byte[]> listings = new HashMap<>();

    Sources() throws IOException {
        JsonNode manifest = Engine.MAPPER.readTree(resource("/cobol/manifest.json"));
        for (JsonNode page : manifest.required("pages")) {
            String name = page.asText();
            listings.put(name, resource("/cobol/listings/" + name));
        }
        for (var op : OPS.entrySet()) {
            Entry entry = op.getValue();
            descriptions.put(op.getKey(), describe(op.getKey(), entry,
                    manifest.required("programs").required(entry.cobolPath())));
        }
    }

    ObjectNode describe(String op) {
        return descriptions.get(op);
    }

    byte[] listing(String name) {
        return listings.get(name);
    }

    private static byte[] resource(String path) throws IOException {
        try (InputStream in = Sources.class.getResourceAsStream(path)) {
            if (in == null) throw new IOException("missing " + path);
            return in.readAllBytes();
        }
    }

    private static List<String> lines(String path) throws IOException {
        return new String(resource(path), StandardCharsets.UTF_8).lines().toList();
    }

    private static ObjectNode describe(String op, Entry entry, JsonNode metadata) throws IOException {
        ObjectNode out = Engine.MAPPER.createObjectNode();
        out.put("ok", true).put("title", entry.title()).put("scenarios", entry.scenarios());
        ObjectNode cobol = out.putObject("cobol");
        List<String> cobolLines = lines("/cobol/" + entry.cobolPath()).stream()
                .map(line -> line.replaceFirst("^[0-9 ]{6}", "      "))
                .map(line -> line.substring(0, Math.min(line.length(), 72))).toList();
        cobol.put("file", entry.cobolPath()).put("url", UPSTREAM + entry.cobolPath())
                .put("license", "Apache-2.0, Amazon.com, Inc. (AWS CardDemo)")
                .put("lineCount", cobolLines.size()).put("copybookLineCount", metadata.required("copybookLineCount").asInt());
        cobol.set("lines", Engine.MAPPER.valueToTree(cobolLines));
        cobol.set("links", metadata.required("links"));
        cobol.set("unavailableIncludes", metadata.required("unavailableIncludes"));

        ArrayNode highlights = cobol.putArray("highlights");
        for (int[] range : entry.cobolRanges()) {
            highlights.addObject().put("from", range[0]).put("to", range[1]);
        }
        ObjectNode spp = out.putObject("spp");
        List<String> sppLines = lines("/spp/" + entry.spp());
        spp.put("file", "spp/" + entry.spp()).put("lineCount", sppLines.size());
        spp.set("lines", Engine.MAPPER.valueToTree(sppLines));
        String spec = "/specs/" + entry.spp().replace(".spp", ".json");
        JsonNode evidence = Engine.MAPPER.readTree(resource(spec)).required("evidence").required("paragraphs");
        addDeclarationLinks(spp.putObject("links"), DECLARATIONS.get(op), sppLines, evidence,
                metadata.required("paragraphs"), cobolLines.size(), entry.cobolPath());
        return out;
    }

    private static void addDeclarationLinks(ObjectNode links, String table, List<String> sppLines,
            JsonNode evidence, JsonNode labels, int lineCount, String cobolPath) throws IOException {
        Map<String, String> declarations = new HashMap<>();
        table.lines().forEach(row -> {
            int space = row.indexOf(' ');
            declarations.put(row.substring(0, space), row.substring(space + 1));
        });
        Map<String, String> locations = new HashMap<>();
        evidence.forEach(paragraph -> locations.put(paragraph.required("name").asText(), paragraph.required("at").asText()));
        TreeSet<Integer> starts = new TreeSet<>();
        labels.forEach(label -> starts.add(label.asInt()));
        starts.add(lineCount + 1);
        String file = cobolPath.substring(cobolPath.lastIndexOf('/') + 1);
        for (int i = 0; i < sppLines.size(); i++) {
            var declaration = DECLARATION.matcher(sppLines.get(i));
            if (!declaration.find()) continue;
            String paragraphs = declarations.remove(declaration.group(1));
            if (paragraphs == null) continue;
            ArrayNode ranges = links.putArray(Integer.toString(i + 1)).addObject()
                    .put("start", declaration.start(1)).put("end", declaration.end(1)).putArray("ranges");
            for (String name : paragraphs.split(" ")) {
                if (!labels.has(name)) throw new IOException("Missing COBOL paragraph " + file + ": " + name);
                int start = labels.get(name).asInt();
                if (!(file + ":" + start).equals(locations.get(name))) {
                    throw new IOException("SPEC location for " + name + " does not match " + file + ":" + start);
                }
                ranges.addObject().put("name", name).put("from", start).put("to", starts.higher(start) - 1);
            }
        }
        if (!declarations.isEmpty()) throw new IOException("Missing S++ declarations for " + file + ": " + declarations.keySet());
    }
}
