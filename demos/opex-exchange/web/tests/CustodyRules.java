package demo.opexweb;

import java.math.BigDecimal;
import java.util.Map;

/**
 * Smoke test of the built exchange demo: the custody rules CR001..CR010 and the allowance bound through OpexEngine/Exchange
 * on the embedded host, then two orders that rest or expire without a fill and, with --fills, one order that fills.
 * Usage (from the output of web/build-demo.sh): java -cp "classes:lib/*" demo.opexweb.CustodyRules [--fills]
 * Exit status 0 when every answer is the expected one.
 */
public final class CustodyRules {
    static OpexEngine e;
    static Exchange x;
    static int failures;

    static void expect(String name, String actual, String expected) {
        boolean ok = actual.equals(expected);
        if (!ok) failures++;
        System.out.println((ok ? "PASS " : "FAIL ") + name + ": " + actual + (ok ? "" : " (expected " + expected + ")"));
    }

    static String move(String scenario, String name, String asset, String tid, String amount, BigDecimal forceAllowance) throws Exception {
        String trader = x.trader(name);
        String account = x.account(name, asset);
        Object pay = e.position(account, trader, e.balance(account));
        Object mv = OpexEngine.value("MoveRequest", Map.of("transferId", tid, "trader", trader, "asset", asset, "amount", new BigDecimal(amount)));
        BigDecimal allowance = forceAllowance != null ? forceAllowance : e.ledgerAllowance(trader);
        Object ledger = OpexEngine.value("CreditLedger", Map.of("trader", trader, "allowance", allowance));
        Object outcome = OpexEngine.value("MoveOutcome", Map.of());
        try {
            String d = e.execute(scenario, "move", mv, "gateway", e.gateway(asset), "pay", pay, "ledger", ledger, "outcome", outcome);
            return d.isEmpty() ? "OK" : d;
        } catch (RuntimeException ex) {
            Throwable r = ex;
            while (r.getCause() != null) r = r.getCause();
            return "EXC " + r.getMessage();
        }
    }

    static String plain(BigDecimal v) {
        return v.stripTrailingZeros().toPlainString();
    }

    static String balances(String name) throws Exception {
        return "CREDIT=" + plain(e.balance(x.account(name, "CREDIT"))) + " JOY=" + plain(e.balance(x.account(name, "JOY")))
                + " allowance=" + plain(e.ledgerAllowance(x.trader(name)));
    }

    static void open(String name) throws Exception {
        for (String asset : new String[] {"CREDIT", "CONV", "JOY"}) e.openPosition(x.account(name, asset), x.trader(name), BigDecimal.ZERO);
        e.openLedger(x.trader(name));
    }

    public static void main(String[] args) throws Exception {
        boolean fills = args.length > 0 && args[0].equals("--fills");
        e = new OpexEngine();
        x = new Exchange("t");
        x.setup(e);
        open("alice");
        String grant = "grant|" + x.trader("alice");
        expect("grant", move("enrollGrant", "alice", "JOY", grant, "1000000", null), "OK");
        expect("grant again", move("enrollGrant", "alice", "JOY", grant, "1000000", null), "CR010");
        expect("grant with a wrong reference", move("enrollGrant", "alice", "JOY", "grant2|" + x.trader("alice"), "5", null), "CR008");
        expect("in T1 100", move("moveCreditIn", "alice", "CREDIT", "T1", "100", null), "OK");
        expect("in T1 replayed", move("moveCreditIn", "alice", "CREDIT", "T1", "100", null), "CR002");
        expect("in T1 with another amount", move("moveCreditIn", "alice", "CREDIT", "T1", "200", null), "CR009");
        expect("in without reference", move("moveCreditIn", "alice", "CREDIT", "", "1", null), "CR001");
        expect("in with three decimals", move("moveCreditIn", "alice", "CREDIT", "T9", "1.234", null), "CR004");
        expect("in negative", move("moveCreditIn", "alice", "CREDIT", "T10", "-1", null), "CR004");
        expect("in JOY", move("moveCreditIn", "alice", "JOY", "T8", "1", null), "CR003");
        expect("out T2 30", move("moveCreditOut", "alice", "CREDIT", "T2", "30", null), "OK");
        expect("out T2 replayed", move("moveCreditOut", "alice", "CREDIT", "T2", "30", null), "CR002");
        expect("out above the allowance", move("moveCreditOut", "alice", "CREDIT", "T3", "80", null), "CR007");
        expect("out with a stale allowance", move("moveCreditOut", "alice", "CREDIT", "T4", "80", new BigDecimal("1000")), "QUANTUM_BOUND_REJECTED");
        expect("out T5 70", move("moveCreditOut", "alice", "CREDIT", "T5", "70", null), "OK");
        expect("alice after the moves", balances("alice"), "CREDIT=0 JOY=1000000 allowance=0");
        expect("house deposit accepted", String.valueOf(x.funds(e, "market-maker", "CREDIT", "1000", true)).contains("\"accepted\":true") + "", "true");
        expect("deposit H1 5", move("depositHouse", "market-maker", "CREDIT", "H1", "5", null), "OK");
        expect("deposit H1 replayed", move("depositHouse", "market-maker", "CREDIT", "H1", "5", null), "CR002");
        expect("deposit H1 with another amount", move("depositHouse", "market-maker", "CREDIT", "H1", "6", null), "CR002");
        expect("house move out", move("moveCreditOut", "market-maker", "CREDIT", "M1", "1", null), "CR007");
        open("bob");
        expect("bob grant", move("enrollGrant", "bob", "JOY", "grant|" + x.trader("bob"), "1000000", null), "OK");
        expect("alice in T6 50", move("moveCreditIn", "alice", "CREDIT", "T6", "50", null), "OK");
        var sell = x.place(e, "alice", "SELL", new BigDecimal("100"), new BigDecimal("10"), "GTC", false);
        expect("alice sells 10 at 100 (rests)", sell.accepted() + " " + sell.response(), "true {\"ticket\":{\"orderId\":\"OX1\",\"fills\":[],\"status\":\"NEW\"}}");
        var ioc = x.place(e, "bob", "BUY", new BigDecimal("99"), new BigDecimal("3"), "IOC", false);
        expect("bob IOC buy 3 at 99 (expires)", ioc.accepted() + " " + ioc.response(), "true {\"ticket\":{\"orderId\":\"OX2\",\"fills\":[],\"status\":\"CANCELED\"}}");
        if (fills) {
            var buy = x.place(e, "bob", "BUY", new BigDecimal("101"), new BigDecimal("4"), "GTC", false);
            expect("bob buys 4 at 101 (fills)", buy.accepted() + " " + String.valueOf(buy.response()).contains("\"status\":\"FILLED\""), "true true");
        }
        System.out.println(failures == 0 ? "all custody checks passed" : failures + " custody check(s) failed");
        System.exit(failures == 0 ? 0 : 1);
    }
}
