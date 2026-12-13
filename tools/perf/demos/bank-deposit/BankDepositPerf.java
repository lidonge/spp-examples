package com.servpp.bankdepositdemo;

import perf.DemoBench;

/**
 * bank-deposit scenario: depositCash, one deposit of 1 USD into one account, repeated (the admission, fee, accrual and
 * posting path of a cash deposit, ending in one quantum posting). Generated services only, PostgreSQL through the
 * spp.bankdeposit.* system properties (the PHY keeps its H2 defaults; nothing here changes business logic).
 * Same package as the demo tests: it reuses their package-private input builders.
 */
public final class BankDepositPerf implements DemoBench.Workload {
    BankDepositTestSupport demo;
    @Override public String demo() { return "bank-deposit"; }
    @Override public String scenario() { return "depositCash (cash deposit, 1 posting)"; }
    @Override public void setup() throws Exception {
        String url = System.getProperty("spp.bankdeposit.datasource-url"), ledger = System.getProperty("spp.bankdeposit.testing.ledger-url", url);
        demo = new BankDepositTestSupport(url, ledger);
        BankDepositTransactionTest.open(demo);
    }
    @Override public DemoBench.Op[] prepare(int n) throws Exception {
        DemoBench.Op[] ops = new DemoBench.Op[n];
        for (int i = 0; i < n; i++) { Object r = demo.request("depositCash", BankDepositTransactionTest.deposit(1)); ops[i] = () -> demo.execute("depositCash", r); }
        return ops;
    }
    @Override public void close() { demo.close(); }
    public static void main(String[] a) throws Exception { System.exit(DemoBench.run(new BankDepositPerf())); }
}
