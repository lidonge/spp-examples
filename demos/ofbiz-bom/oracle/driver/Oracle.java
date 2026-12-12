import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.io.BufferedReader;
import java.io.FileReader;
import java.io.PrintWriter;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.math.BigDecimal;
import java.sql.Timestamp;
import java.util.*;
import org.apache.ofbiz.entity.Delegator;
import org.apache.ofbiz.entity.GenericValue;
import org.apache.ofbiz.entity.condition.EntityCondition;
import org.apache.ofbiz.entity.model.ModelEntity;
import org.apache.ofbiz.entity.model.ModelField;
import org.apache.ofbiz.entity.util.EntityUtil;
import org.apache.ofbiz.manufacturing.bom.BOMNode;
import org.apache.ofbiz.manufacturing.bom.BOMTree;
import org.apache.ofbiz.service.LocalDispatcher;

/** Drives the ORIGINAL BOMTree / BOMNode (explosion, print, sumQuantities, isConfigured) on an in-memory Delegator built from the jsonl fixture of a case.
 *  Usage: Oracle cases.jsonl expected.jsonl.  Delegator and LocalDispatcher are java.lang.reflect proxies; the entity condition engine (EntityCondition, EntityUtil) is the original one. */
public class Oracle {
    static final long DAY = 86400000L;
    static final ObjectMapper M = new ObjectMapper();
    static final Map<String, ModelEntity> MODELS = new HashMap<>();

    static ModelEntity model(String name, String... fields) {
        ModelEntity me = new ModelEntity();
        me.setEntityName(name);
        for (String f : fields) me.addField(ModelField.create(me, f, "x", false));
        return me;
    }
    static void models() {
        MODELS.put("Product", model("Product", "productId", "isVirtual", "productTypeId", "defaultShipmentBoxTypeId", "facilityId", "productWidth"));
        MODELS.put("ProductAssoc", model("ProductAssoc", "productId", "productIdTo", "productAssocTypeId", "fromDate", "thruDate", "sequenceNum", "quantity", "scrapFactor", "estimateCalcMethod"));
        MODELS.put("ProductManufacturingRule", model("ProductManufacturingRule", "ruleId", "productId", "productIdFor", "productIdIn", "productFeature", "ruleOperator", "productIdInSubst", "quantity", "ruleSeqId", "fromDate", "thruDate"));
        MODELS.put("ProductFeatureAppl", model("ProductFeatureAppl", "productId", "productFeatureId", "productFeatureApplTypeId", "fromDate", "thruDate"));
        MODELS.put("ProductFeature", model("ProductFeature", "productFeatureId", "productFeatureTypeId"));
    }

    static class Db {
        Delegator delegator;
        Map<String, List<GenericValue>> rows = new HashMap<>();
        GenericValue make(String entity, Object... kv) {
            GenericValue v = GenericValue.create(MODELS.get(entity));
            v.setDelegator(delegator);
            for (int i = 0; i < kv.length; i += 2) v.dangerousSetNoCheckButFast(MODELS.get(entity).getField((String) kv[i]), kv[i + 1]);
            return v;
        }
        List<GenericValue> all(String e) { return rows.computeIfAbsent(e, k -> new ArrayList<>()); }
    }

    static Timestamp ts(JsonNode n) { return n == null || n.isNull() ? null : new Timestamp(n.asLong() * DAY); }
    static String str(JsonNode n) { return n == null || n.isNull() ? null : n.asText(); }
    static BigDecimal dec(JsonNode n) { return n == null || n.isNull() ? null : new BigDecimal(n.asText()); }

    static Db load(JsonNode c) {
        Db db = new Db();
        db.delegator = (Delegator) Proxy.newProxyInstance(Oracle.class.getClassLoader(), new Class<?>[] {Delegator.class}, new Handler(db));
        for (JsonNode p : c.get("products")) db.all("Product").add(db.make("Product", "productId", p.get("id").asText(), "isVirtual", p.get("virtual").asBoolean() ? "Y" : "N", "productTypeId", p.get("type").asText()));
        for (JsonNode a : c.get("assocs")) db.all("ProductAssoc").add(db.make("ProductAssoc", "productId", a.get("productId").asText(), "productIdTo", a.get("productIdTo").asText(),
                "productAssocTypeId", a.get("type").asText(), "fromDate", ts(a.get("fromDay")), "thruDate", ts(a.get("thruDay")), "sequenceNum", a.get("seq").isNull() ? null : Long.valueOf(a.get("seq").asLong()),
                "quantity", dec(a.get("quantity")), "scrapFactor", dec(a.get("scrap"))));
        for (JsonNode r : c.get("rules")) db.all("ProductManufacturingRule").add(db.make("ProductManufacturingRule", "ruleId", "r" + db.all("ProductManufacturingRule").size(), "productId", str(r.get("productId")),
                "productIdFor", str(r.get("productIdFor")), "productIdIn", str(r.get("productIdIn")), "productFeature", str(r.get("productFeature")), "ruleOperator", str(r.get("ruleOperator")),
                "productIdInSubst", str(r.get("productIdInSubst")), "quantity", dec(r.get("quantity")), "ruleSeqId", str(r.get("ruleSeqId")), "fromDate", ts(r.get("fromDay")), "thruDate", ts(r.get("thruDay"))));
        for (JsonNode f : c.get("features")) {
            db.all("ProductFeatureAppl").add(db.make("ProductFeatureAppl", "productId", c.get("query").get("productId").asText(), "productFeatureId", f.asText(), "productFeatureApplTypeId", "STANDARD_FEATURE"));
            db.all("ProductFeature").add(db.make("ProductFeature", "productFeatureId", f.asText(), "productFeatureTypeId", "T" + f.asText().charAt(0)));
        }
        return db;
    }

    static class Handler implements InvocationHandler {
        final Db db;
        Handler(Db db) { this.db = db; }
        @SuppressWarnings("unchecked")
        public Object invoke(Object proxy, Method m, Object[] a) throws Throwable {
            switch (m.getName()) {
            case "getDelegatorName": return "default";
            case "getDelegator": return proxy;
            case "getModelEntity": return MODELS.get((String) a[0]);
            case "findList": {
                String entity = (String) a[0];
                List<GenericValue> res = new ArrayList<>(db.all(entity));
                EntityCondition cond = (EntityCondition) a[1];
                if (cond != null) res = EntityUtil.filterByCondition(res, cond);
                for (Object o : a) if (o instanceof List) { List<String> ob = (List<String>) o; if (!ob.isEmpty()) res = EntityUtil.orderBy(res, ob); }
                return res;
            }
            case "getRelated": {
                String rel = (String) a[0]; Map<String, Object> by = (Map<String, Object>) a[1]; List<String> ob = (List<String>) a[2]; GenericValue v = (GenericValue) a[3];
                List<GenericValue> res = new ArrayList<>();
                String col = rel.equals("MainProductAssoc") ? "productId" : rel.equals("AssocProductAssoc") ? "productIdTo" : null;
                if (col == null) return res;   // ProductFacility, SupplierProduct: not part of the slice
                for (GenericValue r : db.all("ProductAssoc")) {
                    if (!Objects.equals(r.get(col), v.get("productId"))) continue;
                    boolean ok = true;
                    if (by != null) for (Map.Entry<String, Object> e : by.entrySet()) if (!Objects.equals(r.get(e.getKey()), e.getValue())) ok = false;
                    if (ok) res.add(r);
                }
                if (ob != null && !ob.isEmpty()) res = EntityUtil.orderBy(res, ob);
                return res;
            }
            case "getRelatedOne": {
                GenericValue v = (GenericValue) a[1];
                for (GenericValue f : db.all("ProductFeature")) if (Objects.equals(f.get("productFeatureId"), v.get("productFeatureId"))) return f;
                return null;
            }
            default:
                Class<?> rt = m.getReturnType();
                if (rt == boolean.class) return false;
                if (rt == int.class) return 0;
                if (rt == long.class) return 0L;
                throw new UnsupportedOperationException("Delegator." + m.getName());
            }
        }
    }

    static LocalDispatcher dispatcher() {
        return (LocalDispatcher) Proxy.newProxyInstance(Oracle.class.getClassLoader(), new Class<?>[] {LocalDispatcher.class}, (p, m, a) -> {
            if (m.getName().equals("runSync")) {
                Map<String, Object> r = new HashMap<>();
                r.put("responseMessage", "success");
                r.put("products", new ArrayList<GenericValue>());   // getProductVariant: no variant product (service framework is out of scope)
                return r;
            }
            Class<?> rt = m.getReturnType();
            if (rt == boolean.class) return false;
            return null;
        });
    }

    public static void main(String[] args) throws Exception {
        models();
        int n = 0;
        try (BufferedReader in = new BufferedReader(new FileReader(args[0])); PrintWriter out = new PrintWriter(args[1])) {
            String line;
            while ((line = in.readLine()) != null) {
                if (line.isBlank()) continue;
                JsonNode c = M.readTree(line);
                ObjectNode res = M.createObjectNode();
                res.put("id", c.get("id").asText());
                try {
                    Db db = load(c);
                    JsonNode q = c.get("query");
                    Date day = new Date(q.get("day").asLong() * DAY);
                    BOMTree tree = new BOMTree(q.get("productId").asText(), q.get("bomType").asText(), day, q.get("type").asInt(), db.delegator, dispatcher(), null);
                    if (tree.getRoot() == null) {
                        res.put("status", "NO_ROOT");
                    } else {
                        tree.setRootQuantity(new BigDecimal(q.get("rootQuantity").asText()));
                        List<BOMNode> arr = new LinkedList<>();
                        tree.print(arr, 0, q.get("excludeWips").asBoolean());
                        ArrayNode nodes = res.putArray("nodes");
                        for (BOMNode b : arr) {
                            ObjectNode o = nodes.addObject();
                            o.put("product", b.getProduct().getString("productId"));
                            o.put("depth", b.getDepth());
                            o.put("quantity", b.getQuantity().toPlainString());
                            o.put("multiplier", b.getQuantityMultiplier().toPlainString());
                            o.put("scrap", b.getScrapFactor().toPlainString());
                            o.put("subst", b.getSubstitutedNode() == null ? "" : b.getSubstitutedNode().getProduct().getString("productId"));
                            o.put("rule", b.getRuleApplied() == null ? "" : b.getRuleApplied().getString("ruleSeqId"));
                        }
                        Map<String, BOMNode> sums = new LinkedHashMap<>();
                        tree.sumQuantities(sums);
                        ObjectNode so = res.putObject("sums");
                        for (Map.Entry<String, BOMNode> e : sums.entrySet()) so.put(e.getKey(), e.getValue().getQuantity().toPlainString());
                        res.put("configured", tree.isConfigured());
                        res.put("status", "OK");
                    }
                } catch (NullPointerException e) {
                    res.put("status", "NPE");
                    StackTraceElement t = e.getStackTrace()[0];
                    res.put("npeAt", t.getClassName().replaceAll(".*\\.", "") + "." + t.getMethodName());
                } catch (Throwable e) {
                    res.put("status", "ERR");
                    if (System.getenv("ORACLE_TRACE") != null) e.printStackTrace();
                    res.put("error", e.toString());
                }
                out.println(M.writeValueAsString(res));
                n++;
            }
        }
        System.out.println("cases " + n);
    }
}
