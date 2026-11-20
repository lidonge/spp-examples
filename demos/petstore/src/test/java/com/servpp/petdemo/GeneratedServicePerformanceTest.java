package com.servpp.petdemo;

import org.junit.Test;
import java.util.*;
import static org.junit.Assert.*;
import static org.junit.Assume.assumeTrue;

/** Opt-in timings of real generated services on synthetic H2 data. */
public class GeneratedServicePerformanceTest {
    @Test public void generatedServiceBaseline() throws Exception {
        assumeTrue(Boolean.getBoolean("spp.perf"));
        String url="jdbc:h2:mem:pet_perf_"+UUID.randomUUID()+";DB_CLOSE_DELAY=-1;QUERY_STATISTICS=TRUE;QUERY_STATISTICS_MAX_ENTRIES=10000";
        long start=System.nanoTime();
        try(var shop=new PetstoreTestSupport(url)) {
            System.out.printf(java.util.Locale.ROOT,"PERF petstore.runtime_init_ms=%.3f%n",(System.nanoTime()-start)/1e6);
            var session=shop.openStore("PERF",false);
            measure("petstore.catalogue",()->assertEquals(4,shop.call("browseShopProducts",Map.of("selection",Map.of(),"products",List.of())).path("products").size()));
            measure("petstore.customer",()->assertEquals(session.customerId,shop.customer(session).path("membershipNumber").asText()));
            measure("petstore.update_profile",()->{var command=session.command("Profile",UUID.randomUUID().toString()); command.put("name","Profile "+UUID.randomUUID()); shop.command("updateShopCustomer",command);});
            int noise = Integer.getInteger("spp.perf.noise", 2000);
            try(var c=java.sql.DriverManager.getConnection(url); var statement=c.prepareStatement(
                    "insert into petstore_records (object_type,object_id,payload_json,updated_at,revision_token) select 'PerfNoise', 'noise-' || X, ?, CURRENT_TIMESTAMP, 'noise' from system_range(1, ?)")) {
                statement.setString(1,"{\"padding\":\""+"x".repeat(4096)+"\"}"); statement.setInt(2,noise);
                if(noise > 0) statement.executeUpdate();
            }
            measure("petstore.customer_after_unrelated_rows",()->assertEquals(session.customerId,shop.customer(session).path("membershipNumber").asText()));
            measure("petstore.catalogue_after_unrelated_rows",()->assertEquals(4,shop.call("browseShopProducts",Map.of("selection",Map.of(),"products",List.of())).path("products").size()));
            sqlStats(url);
        }
    }

    interface Action { void run() throws Exception; }
    static void measure(String label, Action action) throws Exception {
        int warmup = Integer.getInteger("spp.perf.warmup", 10);
        int count = Integer.getInteger("spp.perf.samples", 40);
        if (warmup < 0 || count < 1) throw new IllegalArgumentException("Invalid sample count");
        for (int i=0;i<warmup;i++) action.run();
        long[] times = new long[count];
        for (int i=0;i<count;i++) { long start=System.nanoTime(); action.run(); times[i]=System.nanoTime()-start; }
        java.util.Arrays.sort(times);
        System.out.printf(java.util.Locale.ROOT,"PERF %s n=%d p50_ms=%.3f p95_ms=%.3f max_ms=%.3f%n",
                label,count,times[(count-1)/2]/1e6,times[(int)Math.ceil(count*.95)-1]/1e6,times[count-1]/1e6);
    }
    static void sqlStats(String url) throws Exception {
        try (var c=java.sql.DriverManager.getConnection(url); var s=c.createStatement();
             var rows=s.executeQuery("select SQL_STATEMENT, EXECUTION_COUNT, CUMULATIVE_EXECUTION_TIME, CUMULATIVE_ROW_COUNT from information_schema.query_statistics order by CUMULATIVE_EXECUTION_TIME desc fetch first 12 rows only")) {
            while(rows.next()) System.out.printf(java.util.Locale.ROOT,"SQL count=%d total_ms=%.3f rows=%d %s%n",rows.getLong(2),rows.getDouble(3),rows.getLong(4),rows.getString(1).replaceAll("\\s+"," "));
        }
    }
}
