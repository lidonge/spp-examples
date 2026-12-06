package demo.genapp;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Side-by-side listings: the public IBM GENAPP COBOL (pinned commit) and the S++ that replaces it. */
final class Sources {
    static final String PIN = "f6f3f4b2580d31b7d8dcc31ce3e3676f4cceaaaa";
    static final String UPSTREAM = "https://github.com/cicsdev/cics-genapp/blob/" + PIN + "/base/src/";

    /** Programs involved in each operation, front end first. */
    static final Map<String, List<String>> CHAINS = new LinkedHashMap<>();
    static final Map<String, String> TITLES = new LinkedHashMap<>();
    static {
        String[][] programs = {
            {"LGACUS01", "Add customer (business entry)"}, {"LGACDB01", "Add customer (Db2)"}, {"LGACDB02", "Add customer security row (Db2)"},
            {"LGACVS01", "Add customer (VSAM mirror)"}, {"LGICUS01", "Inquire customer (business entry)"}, {"LGICDB01", "Inquire customer (Db2)"},
            {"LGUCUS01", "Update customer (business entry)"}, {"LGUCDB01", "Update customer (Db2)"}, {"LGUCVS01", "Update customer (VSAM mirror)"},
            {"LGTESTC1", "Customer menu (headless front end)"}, {"LGTESTP1", "Motor policy menu"}, {"LGTESTP2", "Endowment policy menu"},
            {"LGTESTP3", "House policy menu"}, {"LGTESTP4", "Commercial policy menu"},
            {"LGAPOL01", "Add policy (business entry)"}, {"LGAPDB01", "Add policy (Db2)"}, {"LGAPVS01", "Add policy (VSAM mirror)"},
            {"LGIPOL01", "Inquire policy (business entry)"}, {"LGIPDB01", "Inquire policy (Db2)"}, {"LGIPVS01", "Policy key lookup (VSAM)"},
            {"LGUPOL01", "Update policy (business entry)"}, {"LGUPDB01", "Update policy (Db2)"}, {"LGUPVS01", "Update policy (VSAM mirror)"},
            {"LGDPOL01", "Delete policy (business entry)"}, {"LGDPDB01", "Delete policy (Db2)"}, {"LGDPVS01", "Delete policy (VSAM mirror)"},
            {"LGICVS01", "Customer sample lookup (VSAM)"}, {"LGASTAT1", "Transaction statistics"}, {"LGSETUP", "Initialisation"},
            {"LGSTSQ", "Diagnostic queue"}, {"LGWEBST5", "Statistics refresh"}};
        for (String[] p : programs) TITLES.put(p[0], p[1]);
        CHAINS.put("customer.add", List.of("LGTESTC1", "LGACUS01", "LGACDB01", "LGACDB02", "LGACVS01"));
        CHAINS.put("customer.inquire", List.of("LGTESTC1", "LGICUS01", "LGICDB01"));
        CHAINS.put("customer.update", List.of("LGTESTC1", "LGICUS01", "LGUCUS01", "LGUCDB01", "LGUCVS01"));
        String[][] menus = {{"motor", "LGTESTP1"}, {"endowment", "LGTESTP2"}, {"house", "LGTESTP3"}, {"commercial", "LGTESTP4"}};
        for (String[] m : menus) {
            CHAINS.put(m[0] + ".add", List.of(m[1], "LGAPOL01", "LGAPDB01", "LGAPVS01"));
            CHAINS.put(m[0] + ".inquire", List.of(m[1], "LGIPOL01", "LGIPDB01", "LGIPVS01"));
            CHAINS.put(m[0] + ".update", List.of(m[1], "LGIPOL01", "LGUPOL01", "LGUPDB01", "LGUPVS01"));
            CHAINS.put(m[0] + ".delete", List.of(m[1], "LGDPOL01", "LGDPDB01", "LGDPVS01"));
        }
    }

    private static byte[] resource(String path) throws IOException {
        try (InputStream in = Sources.class.getResourceAsStream(path)) {
            if (in == null) return null;
            return in.readAllBytes();
        }
    }

    ObjectNode summary() throws IOException {
        return (ObjectNode) Engine.MAPPER.readTree(resource("/summary.json"));
    }

    /** One program, COBOL beside S++. COBOL is shown in fixed-form columns 1-72, as in the upstream listing. */
    ObjectNode describe(String program) throws IOException {
        if (!TITLES.containsKey(program)) return null;
        ObjectNode out = Engine.MAPPER.createObjectNode();
        out.put("ok", true).put("program", program).put("title", TITLES.get(program));
        ObjectNode cobol = out.putObject("cobol");
        List<String> lines = new String(resource("/cobol/" + program + ".cbl"), StandardCharsets.ISO_8859_1).lines()
                .map(l -> l.substring(0, Math.min(l.length(), 72))).toList();
        cobol.put("file", "base/src/" + program.toLowerCase() + ".cbl").put("url", UPSTREAM + program.toLowerCase() + ".cbl")
                .put("license", "EPL-2.0, IBM Corp. (IBM CICS GENAPP)").put("lineCount", lines.size());
        cobol.set("lines", Engine.MAPPER.valueToTree(lines));
        ObjectNode spp = out.putObject("spp");
        List<String> sppLines = new String(resource("/spp/" + program + ".spp"), StandardCharsets.UTF_8).lines().toList();
        spp.put("file", "spp/" + program + ".spp").put("lineCount", sppLines.size());
        spp.set("lines", Engine.MAPPER.valueToTree(sppLines));
        JsonNode counts = summary().path("programs").path(program);
        spp.set("counts", counts);
        return out;
    }
}
