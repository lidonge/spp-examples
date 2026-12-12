import java.lang.reflect.*;
import java.math.BigDecimal;
import java.nio.file.*;
import java.util.List; import java.util.ArrayList; import java.util.HashMap; import java.util.Map; import java.util.UUID;
import org.joda.time.DateTime; import org.joda.time.DateTimeZone; import org.joda.time.LocalDate;
import org.killbill.billing.callcontext.InternalCallContext;
import org.killbill.billing.callcontext.InternalTenantContext;
import org.killbill.billing.catalog.api.*;
import org.killbill.billing.invoice.api.InvoiceItem;
import org.killbill.billing.invoice.generator.FixedAndRecurringInvoiceItemGenerator;
import org.killbill.billing.junction.BillingEvent;
import org.killbill.billing.junction.BillingEventSet;
import org.killbill.billing.subscription.api.SubscriptionBaseTransitionType;
import org.killbill.billing.util.callcontext.CallOrigin;
import org.killbill.billing.util.callcontext.UserType;
import org.killbill.billing.util.config.definition.InvoiceConfig;

/** Drives the ORIGINAL Kill Bill FixedAndRecurringInvoiceItemGenerator (processRecurringBillingEvents + processFixedBillingEvents) on one subscription's billing events.
 *  usage: Oracle cases.tsv expected.tsv ; case columns: id currency prorationFixedDays inArrearMode targetDate quantity events(; separated, fields | separated:
 *  TYPE|date|PERIOD|MODE|recurring|fixed|bcd|PHASE|trialDays) ; output rows: id seq kind start end amount rate */
public class Oracle {
    static final UUID SUB = new UUID(0, 1), BUNDLE = new UUID(0, 2), ACCOUNT = new UUID(0, 3);

    static Object dflt(Class<?> t) {
        if (t == int.class) return 0; if (t == long.class) return 0L; if (t == boolean.class) return false; return null;
    }
    @SuppressWarnings("unchecked")
    static <T> T proxy(Class<T> c, InvocationHandler h) { return (T) Proxy.newProxyInstance(Oracle.class.getClassLoader(), new Class<?>[]{c}, h); }

    static BillingEvent event(String[] f, int qty, int idx, Currency cur) {
        final SubscriptionBaseTransitionType type = SubscriptionBaseTransitionType.valueOf(f[0]);
        final DateTime eff = LocalDate.parse(f[1]).toDateTimeAtStartOfDay(DateTimeZone.UTC);
        final BillingPeriod period = BillingPeriod.valueOf(f[2]);
        final BillingMode mode = BillingMode.valueOf(f[3]);
        final BigDecimal rec = f[4].equals("-") ? null : new BigDecimal(f[4]);
        final BigDecimal fix = f[5].equals("-") ? null : new BigDecimal(f[5]);
        final int bcd = Integer.parseInt(f[6]);
        final PhaseType phaseType = PhaseType.valueOf(f[7]);
        final int trialDays = Integer.parseInt(f[8]);
        final Product product = proxy(Product.class, (p, m, a) -> m.getName().equals("getName") ? "Prod" : dflt(m.getReturnType()));
        final Plan plan = proxy(Plan.class, (p, m, a) -> switch (m.getName()) {
            case "getRecurringBillingMode" -> mode; case "getProduct" -> product; case "getName" -> "plan-" + period;
            default -> dflt(m.getReturnType()); });
        final Duration dur = proxy(Duration.class, (p, m, a) -> m.getName().equals("addToLocalDate") ? ((LocalDate) a[0]).plusDays(trialDays) : dflt(m.getReturnType()));
        final PlanPhase phase = proxy(PlanPhase.class, (p, m, a) -> switch (m.getName()) {
            case "getName" -> "plan-" + period + "-" + phaseType.name().toLowerCase(); case "getPhaseType" -> phaseType; case "getDuration" -> dur;
            default -> dflt(m.getReturnType()); });
        return proxy(BillingEvent.class, (p, m, a) -> switch (m.getName()) {
            case "getSubscriptionId" -> SUB; case "getBundleId" -> BUNDLE; case "getBillCycleDayLocal" -> bcd; case "getQuantity" -> qty;
            case "getEffectiveDate" -> eff; case "getPlanPhase" -> phase; case "getPlan" -> plan; case "getBillingPeriod" -> period;
            case "getFixedPrice" -> fix; case "getRecurringPrice" -> rec; case "getCurrency" -> cur; case "getTransitionType" -> type;
            case "getTotalOrdering" -> (long) idx; case "toString" -> "ev" + idx; case "hashCode" -> idx; case "equals" -> p == a[0];
            default -> dflt(m.getReturnType()); });
    }

    public static void main(String[] args) throws Exception {
        final List<String> lines = Files.readAllLines(Paths.get(args[0]));
        final StringBuilder out = new StringBuilder();
        int n = 0, errors = 0;
        for (String line : lines) {
            if (line.isBlank() || line.startsWith("#")) continue;
            final String[] c = line.split("\t");
            final String id = c[0];
            final Currency cur = Currency.valueOf(c[1]);
            final int fixedDays = Integer.parseInt(c[2]);
            final InvoiceConfig.InArrearMode arrear = InvoiceConfig.InArrearMode.valueOf(c[3]);
            final LocalDate target = LocalDate.parse(c[4]);
            final int qty = Integer.parseInt(c[5]);
            final List<BillingEvent> evs = new ArrayList<>();
            int i = 0;
            for (String e : c[6].split(";")) evs.add(event(e.split("\\|"), qty, i++, cur));
            final InvoiceConfig config = proxy(InvoiceConfig.class, (p, m, a) -> switch (m.getName()) {
                case "getProrationFixedDays" -> fixedDays; case "getInArrearMode" -> arrear; default -> dflt(m.getReturnType()); });
            final BillingEventSet set = proxy(BillingEventSet.class, (p, m, a) -> switch (m.getName()) {
                case "iterator" -> evs.iterator(); case "isEmpty" -> evs.isEmpty(); case "size" -> evs.size();
                case "getSubscriptionIdsWithAutoInvoiceOff" -> List.<UUID>of(); default -> dflt(m.getReturnType()); });
            final DateTime now = new DateTime(2026, 1, 1, 0, 0, DateTimeZone.UTC);
            final InternalCallContext ctx = new InternalCallContext(1L, 1L, DateTimeZone.UTC, DateTimeZone.UTC, now, UUID.randomUUID(), "t", CallOrigin.INTERNAL, UserType.SYSTEM, "r", "c", now, now);
            final FixedAndRecurringInvoiceItemGenerator gen = new FixedAndRecurringInvoiceItemGenerator(config, null);
            final List<InvoiceItem> items = new ArrayList<>();
            try {
                final Method rec = FixedAndRecurringInvoiceItemGenerator.class.getDeclaredMethod("processRecurringBillingEvents", UUID.class, UUID.class, BillingEventSet.class, LocalDate.class,
                        Currency.class, List.class, Map.class, InternalCallContext.class);
                rec.setAccessible(true);
                rec.invoke(gen, UUID.randomUUID(), ACCOUNT, set, target, cur, items, new HashMap<>(), ctx);
                final Method fix = FixedAndRecurringInvoiceItemGenerator.class.getDeclaredMethod("processFixedBillingEvents", UUID.class, UUID.class, BillingEventSet.class, LocalDate.class,
                        Currency.class, List.class, InternalCallContext.class);
                fix.setAccessible(true);
                fix.invoke(gen, UUID.randomUUID(), ACCOUNT, set, target, cur, items, ctx);
                int seq = 0;
                for (InvoiceItem it : items) {
                    out.append(id).append('\t').append(++seq).append('\t').append(it.getInvoiceItemType()).append('\t').append(it.getStartDate()).append('\t')
                       .append(it.getEndDate() == null ? "-" : it.getEndDate()).append('\t').append(it.getAmount().toPlainString()).append('\t')
                       .append(it.getRate() == null ? "-" : it.getRate().toPlainString()).append('\n');
                }
                if (seq == 0) out.append(id).append("\t0\tNONE\n");
            } catch (InvocationTargetException ex) {
                errors++; out.append(id).append("\t0\tERROR\t").append(ex.getCause().getClass().getSimpleName()).append('\n');
            }
            n++;
        }
        Files.writeString(Paths.get(args[1]), out.toString());
        System.err.println("cases " + n + " errors " + errors);
    }
}
