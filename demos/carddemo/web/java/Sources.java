package demo.carddemo;

import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Side-by-side source excerpts: public AWS CardDemo COBOL (pinned commit) and the S++ that replaces it. */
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

    private static List<String> lines(String resource) throws IOException {
        try (InputStream in = Sources.class.getResourceAsStream(resource)) {
            if (in == null) throw new IOException("missing " + resource);
            return List.of(new String(in.readAllBytes(), StandardCharsets.UTF_8).split("\n", -1));
        }
    }

    static ObjectNode describe(String op) throws IOException {
        Entry e = OPS.get(op);
        if (e == null) return null;
        ObjectNode out = Engine.MAPPER.createObjectNode();
        out.put("title", e.title()).put("scenarios", e.scenarios());
        ObjectNode cobol = out.putObject("cobol");
        cobol.put("file", e.cobolPath()).put("license", "Apache-2.0, Amazon.com, Inc. (AWS CardDemo)");
        List<String> all = lines("/cobol/" + e.cobolPath());
        ArrayNode ranges = cobol.putArray("excerpts");
        for (int[] r : e.cobolRanges()) {
            ObjectNode x = ranges.addObject();
            x.put("from", r[0]).put("to", r[1]);
            x.put("url", UPSTREAM + e.cobolPath() + "#L" + r[0] + "-L" + r[1]);
            StringBuilder sb = new StringBuilder();
            for (int i = r[0]; i <= Math.min(r[1], all.size()); i++) {
                String line = all.get(i - 1);
                if (line.length() > 6 && line.substring(0, 6).matches("[0-9 ]{6}")) line = "      " + line.substring(6); // drop sequence numbers
                if (line.length() > 72) line = line.substring(0, 72);
                sb.append(String.format("%4d  %s%n", i, line));
            }
            x.put("text", sb.toString());
        }
        ObjectNode spp = out.putObject("spp");
        spp.put("file", "spp/" + e.spp());
        List<String> sl = lines("/spp/" + e.spp());
        StringBuilder sb = new StringBuilder();
        int n = Math.min(sl.size(), 260);
        for (int i = 1; i <= n; i++) sb.append(String.format("%4d  %s%n", i, sl.get(i - 1)));
        if (sl.size() > n) sb.append("      ... (" + (sl.size() - n) + " more lines in the repository)\n");
        spp.put("text", sb.toString());
        return out;
    }
}
