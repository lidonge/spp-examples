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
            // Requests are built here, outside the timed region; the timed Op only runs the five service calls. The three
            // calls after place address the order that place created, so only its number is set inside the Op.
            var quantity = session.command("Set quantity", "C" + id);
            quantity.put("itemId", session.store + "-FOOD"); quantity.put("quantity", "1");
            Object cart = shop.commandRequest("setCartQuantity", quantity);
            Object place = shop.commandRequest("placeShopOrder", session.command("Place order", "P" + id));
            Object[] later = { shop.commandRequest("payShopOrder", session.command("Pay", "Y" + id)),
                shop.commandRequest("shipShopOrder", session.command("Ship", "S" + id)),
                shop.commandRequest("deliverShopOrder", session.command("Confirm delivery", "D" + id)) };
            ops[i] = () -> {
                shop.run("setCartQuantity", cart);
                shop.run("placeShopOrder", place);
                String order = orderNumber(place);
                for (int k = 0; k < later.length; k++) { setOrderNumber(later[k], order); shop.run(SERVICES[k], later[k]); }
            };
        }
        return ops;
    }
    private static final String[] SERVICES = { "payShopOrder", "shipShopOrder", "deliverShopOrder" };

    /** The order the place call created: shopOrder.orderNumber of its request (the generated participant property). */
    private static String orderNumber(Object placeRequest) {
        try { Object order = placeRequest.getClass().getMethod("getShopOrder").invoke(placeRequest);
            return (String) order.getClass().getMethod("getOrderNumber").invoke(order); }
        catch (ReflectiveOperationException failure) { throw new IllegalStateException(failure); }
    }
    private static void setOrderNumber(Object request, String number) {
        try { Object order = request.getClass().getMethod("getShopOrder").invoke(request);
            order.getClass().getMethod("setOrderNumber", String.class).invoke(order, number); }
        catch (ReflectiveOperationException failure) { throw new IllegalStateException(failure); }
    }
    @Override public void close() { shop.close(); }
    public static void main(String[] a) throws Exception { System.exit(DemoBench.run(new PetstorePerf())); }
}
