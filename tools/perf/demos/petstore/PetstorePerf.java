package com.servpp.petdemo;

import com.servpp.petdemo.PetstoreTestSupport.Session;
import perf.DemoBench;

/**
 * petstore scenario: one complete order lifecycle for a registered, funded customer, through the generated scenes
 * setCartQuantity, placeShopOrder, payShopOrder, shipShopOrder, deliverShopOrder (5 scenario calls = 1 operation).
 * Stock and wallet are seeded large enough that no operation is rejected. PostgreSQL through spp.petstore.datasource-url.
 */
public final class PetstorePerf implements DemoBench.Workload {
    PetstoreTestSupport shop;
    Session session;
    long seq;
    @Override public String demo() { return "petstore"; }
    @Override public String scenario() { return "order lifecycle (cart, place, pay, ship, deliver)"; }
    @Override public void setup() {
        shop = new PetstoreTestSupport(System.getProperty("spp.petstore.datasource-url"));
        session = shop.openStore("PERF", false);
        shop.fund(session, "900000000000");
        shop.receive("FOOD-001", 2_000_000);
    }
    @Override public DemoBench.Op[] prepare(int n) {
        DemoBench.Op[] ops = new DemoBench.Op[n];
        for (int i = 0; i < n; i++) {
            long id = ++seq;
            ops[i] = () -> {
                shop.setQuantity(session, "FOOD", "1", "C" + id);
                shop.place(session, "P" + id);
                shop.act(session, "payShopOrder", "Pay", "Y" + id);
                shop.act(session, "shipShopOrder", "Ship", "S" + id);
                shop.act(session, "deliverShopOrder", "Confirm delivery", "D" + id);
            };
        }
        return ops;
    }
    @Override public void close() { shop.close(); }
    public static void main(String[] a) throws Exception { System.exit(DemoBench.run(new PetstorePerf())); }
}
