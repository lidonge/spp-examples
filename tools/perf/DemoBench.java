package perf;

import java.util.Locale;

/**
 * Single-caller throughput harness shared by every demo driver (throughput = operations per second, not latency).
 *
 * A driver implements {@link Workload}: setup() once, prepare(n) builds n operations outside the timed region,
 * each Op runs one business scenario call through the generated services. The harness runs one warm-up phase
 * (WARM_SECS, discarded) that also calibrates the pass size, then PASSES timed passes of about PASS_SECS each.
 *
 * Output lines (stdout, tab separated, parsed by tools/perf/summarize.py):
 *   RESULT demo scenario pass ops secs ops_s failures
 * env: WARM_SECS (default 15), PASS_SECS (default 10), PASSES (default 5), MAX_OPS (cap of one pass, default 2,000,000)
 */
public final class DemoBench {
    private DemoBench() { }

    public interface Op { void run() throws Exception; }

    public interface Workload extends AutoCloseable {
        String demo();
        String scenario();
        /** Create schema and seed data in the configured PostgreSQL database; may run a few untimed calls. */
        void setup() throws Exception;
        /** Build n operations; building must not be part of the timing. */
        Op[] prepare(int n) throws Exception;
        /** Business conservation / sanity check after all passes, returns null when fine, else a message. */
        /** Called before each timed pass, outside the timer (state maintenance, diagnostics). */
        default void beforePass(int pass) throws Exception { }
        default String verify() throws Exception { return null; }
        @Override default void close() throws Exception { }
    }

    static long envLong(String k, long d) { String v = System.getenv(k); return v == null || v.isBlank() ? d : Long.parseLong(v.trim()); }

    public static int run(Workload w) throws Exception {
        long warmSecs = envLong("WARM_SECS", 15), passSecs = envLong("PASS_SECS", 10), passes = envLong("PASSES", 5);
        int maxOps = (int) envLong("MAX_OPS", 2_000_000);
        long failures = 0;
        w.setup();
        // warm-up: batches of 10 until WARM_SECS elapsed; the pass size comes from the rate of the second half
        // (whole warm-up when the second half held no complete batch)
        long t0 = System.nanoTime(), halfMark = t0 + warmSecs * 500_000_000L, rateOps = 0, rateStart = 0, allOps = 0;
        while (System.nanoTime() - t0 < warmSecs * 1_000_000_000L) {
            Op[] ops = w.prepare(10);
            long b0 = System.nanoTime();
            for (Op op : ops) { try { op.run(); } catch (Throwable e) { failures++; firstFailure(e); } }
            allOps += ops.length;
            if (b0 >= halfMark) { if (rateStart == 0) rateStart = b0; rateOps += ops.length; }
        }
        long end = System.nanoTime();
        double rate = rateOps > 0 && end > rateStart ? rateOps * 1e9 / (end - rateStart) : allOps * 1e9 / (end - t0);
        int n = (int) Math.max(20, Math.min(maxOps, rate * passSecs));
        System.err.printf(Locale.ROOT, "calibrated %s/%s: warm-up rate %.1f ops/s, pass size %d ops%n", w.demo(), w.scenario(), rate, n);
        long warmFailures = failures;
        for (int p = 1; p <= passes; p++) {
            w.beforePass(p);
            Op[] ops = w.prepare(n);
            System.gc();
            long pf = 0;
            long[] lat = new long[ops.length];
            long wall0 = System.currentTimeMillis(); long s = System.nanoTime();
            for (int i = 0; i < ops.length; i++) { long o0 = System.nanoTime(); try { ops[i].run(); } catch (Throwable e) { pf++; firstFailure(e); } lat[i] = System.nanoTime() - o0; }
            long dt = System.nanoTime() - s; long wall1 = System.currentTimeMillis();
            java.util.Arrays.sort(lat);
            failures += pf;
            System.out.printf(Locale.ROOT, "RESULT\t%s\t%s\t%d\t%d\t%.3f\t%.1f\t%d%n", w.demo(), w.scenario(), p, n, dt / 1e9, n * 1e9 / dt, pf);
            System.out.printf(Locale.ROOT, "LAT\t%s\t%d\t%.1f\t%.1f\t%.1f\t%d\t%d%n", w.demo(), p, lat[lat.length / 2] / 1e3, lat[(int) Math.min(lat.length - 1, Math.ceil(lat.length * 0.99) - 1)] / 1e3, lat[lat.length - 1] / 1e3, wall0, wall1);
            System.out.flush();
        }
        String v = w.verify();
        System.out.println("VERIFY\t" + w.demo() + "\t" + (v == null ? "OK" : "FAIL " + v) + "\twarmup_failures=" + warmFailures);
        w.close();
        return v == null && failures == warmFailures ? 0 : 3;
    }

    private static boolean reported;
    private static void firstFailure(Throwable e) {
        if (reported) return;
        reported = true;
        System.err.println("FIRST_FAILURE " + e);
        for (Throwable c = e.getCause(); c != null; c = c.getCause()) System.err.println("  CAUSE " + c);
    }
}
