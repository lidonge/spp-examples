package com.servpp.bankdepositdemo;

import java.math.BigDecimal;
import java.sql.*;

/** Single-thread timing of depositCash (generated, local H2) and a hand-written JDBC floor for its quantum posting. Not a test. */
public final class BankDepositPerf {
    public static void main(String[] a) throws Exception {
        String mode = a[0];
        int warm = Integer.parseInt(a[1]), n = Integer.parseInt(a[2]);
        if (mode.equals("floor")) { floor(warm, n); return; }
        try (var demo = new BankDepositTestSupport()) {
            BankDepositTransactionTest.open(demo);
            Object[] reqs = new Object[warm + n];
            for (int i = 0; i < reqs.length; i++) reqs[i] = demo.request("depositCash", BankDepositTransactionTest.deposit(1));
            long t0 = 0;
            int bad = 0;
            for (int i = 0; i < reqs.length; i++) {
                if (i == warm) t0 = System.nanoTime();
                try { demo.execute("depositCash", reqs[i]); } catch (IllegalStateException e) { bad++; }
            }
            long dt = System.nanoTime() - t0;
            System.out.println("RESULT mode=" + mode + " n=" + n + " ns/op=" + (dt / n) + " failures=" + bad);
        }
    }

    /** Floor: one deposit posting = lock 2 positions, 1 journal insert, 2 balance updates, commit; H2 in-memory, same table shape as the journal store. */
    static void floor(int warm, int n) throws Exception {
        try (Connection c = DriverManager.getConnection("jdbc:h2:mem:floor;DB_CLOSE_DELAY=-1")) {
            c.setAutoCommit(false);
            try (Statement s = c.createStatement()) {
                s.execute("create table v(id varchar(64) primary key, val varchar(40) not null)");
                s.execute("create table j(id varchar(64) primary key, src varchar(64), dst varchar(64), amt varchar(40))");
                s.execute("insert into v values ('cash','0'),('base','0')");
                c.commit();
            }
            PreparedStatement lock = c.prepareStatement("select val from v where id=? for update");
            PreparedStatement ins = c.prepareStatement("insert into j values (?,?,?,?)");
            PreparedStatement upd = c.prepareStatement("update v set val=? where id=?");
            long t0 = 0;
            BigDecimal cash, base;
            for (int i = 0; i < warm + n; i++) {
                if (i == warm) t0 = System.nanoTime();
                lock.setString(1, "base");
                try (var r = lock.executeQuery()) { r.next(); base = new BigDecimal(r.getString(1)); }
                lock.setString(1, "cash");
                try (var r = lock.executeQuery()) { r.next(); cash = new BigDecimal(r.getString(1)); }
                ins.setString(1, "t" + i); ins.setString(2, "cash"); ins.setString(3, "base"); ins.setString(4, "1");
                ins.executeUpdate();
                upd.setString(1, base.add(BigDecimal.ONE).toPlainString()); upd.setString(2, "base"); upd.executeUpdate();
                upd.setString(1, cash.subtract(BigDecimal.ONE).toPlainString()); upd.setString(2, "cash"); upd.executeUpdate();
                c.commit();
            }
            System.out.println("RESULT mode=floor n=" + n + " ns/op=" + ((System.nanoTime() - t0) / n));
        }
    }
}
