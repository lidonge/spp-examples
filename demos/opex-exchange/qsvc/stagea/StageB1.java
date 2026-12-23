package stagea;

import com.fasterxml.jackson.databind.JsonNode;
import com.servpp.impl.quantum.hosted.QServiceHostMain;
import com.servpp.service.Service;
import com.servpp.service.server.DefaultServiceContainer;
import com.servpp.service.ngr.QuantumStores;
import com.servpp.service.transaction.*;

import java.math.BigDecimal;
import java.net.URI;
import java.nio.file.Path;
import java.time.Duration;
import java.util.*;

/** Demo layer smoke: custody scenarios through the hosted group (replay, conflict, net-out, bounds). */
public final class StageB1 {
    static Object ledgerObj(String trader) throws Exception {
        JsonNode n = StageA.JSON.readTree(StageA.post("/hosted/push/query", StageA.JSON.writeValueAsString(Map.of("type", "CreditLedger", "key", trader))));
        BigDecimal allowance = new BigDecimal(n.path("row").path("allowance").asText("0"));
        return StageA.value("CreditLedger", Map.of("trader", trader, "allowance", allowance));
    }

    static String move(String scenario, String trader, String asset, String tid, String amount, BigDecimal forceAllowance) throws Exception {
        Object ledger = ledgerObj(trader);
        if (forceAllowance != null) StageA.set(ledger, "Allowance", forceAllowance);
        String payAsset = asset.equals("CREDIT") ? "CREDIT" : asset;
        StageA.prefetch(trader + "|" + payAsset);
        Object pay = StageA.position(trader + "|" + payAsset, trader);
        Object gateway = StageA.value("Gateway", Map.of("asset", asset, "balance", BigDecimal.ZERO));
        StageA.set(gateway, "Mirror", StageA.position("gateway|" + asset, "gateway"));
        Object move = StageA.value("MoveRequest", Map.of("transferId", tid, "trader", trader, "asset", asset, "amount", new BigDecimal(amount)));
        Object outcome = StageA.value("MoveOutcome", Map.of());
        try {
            return StageA.execute(scenario, "move", move, "gateway", gateway, "pay", pay, "ledger", ledger, "outcome", outcome);
        } catch (RuntimeException e) {
            Throwable r = e;
            while (r.getCause() != null) r = r.getCause();
            return "EXC " + r.getMessage();
        }
    }

    static String dump(String account, String trader) throws Exception {
        JsonNode p = StageA.JSON.readTree(StageA.post("/hosted/push/query", StageA.JSON.writeValueAsString(Map.of("type", "Position", "key", account))));
        JsonNode l = StageA.JSON.readTree(StageA.post("/hosted/push/query", StageA.JSON.writeValueAsString(Map.of("type", "CreditLedger", "key", trader))));
        return account + "=" + p.path("row").path("balance").asText() + " allowance=" + l.path("row").path("allowance").asText();
    }

    public static void main(String[] args) throws Exception {
        var host = QServiceHostMain.start(QServiceHostMain.Config.load(Path.of(args[0])));
        StageA.base = "http://127.0.0.1:" + host.port();
        StageA.journal = new InMemoryQuantumJournalStore();
        QuantumStores.process().setQuantumJournalStore(StageA.journal);
        // NGR: the generated application constructs every service with its callees; register the ones this driver calls.
        var registered = List.of(args[1].split(","));
        new com.servpp.generated.Opexv11AppApplication(new com.servpp.generated.Opexv11AppApplication.DataSources()).services().forEach((qualified, service) -> {
            String name = qualified.substring(qualified.indexOf('.') + 1);
            if (registered.contains(name)) {
                DefaultServiceContainer.getInstance().registerService("opexv11." + name, service);
                DefaultServiceContainer.getInstance().registerService(name, service);
            }
        });
        QServiceHostedPush.install(StageB1.class.getClassLoader(), "opexv11", "OrderBook", URI.create(StageA.base), host.release,
                Duration.ofSeconds(10), QServiceClientSecurity.insecure());
        StageA.position("gateway|CREDIT", "gateway", "0");
        StageA.provision("gw1", Map.of("type", "Gateway", "key", "CREDIT", "facts", Map.of("asset", "CREDIT"), "balances", Map.of("balance", StageA.bal("0")),
                "references", Map.of("mirror", Map.of("type", "Position", "key", "gateway|CREDIT"))));
        StageA.position("gateway|JOY", "gateway", "0");
        StageA.provision("gw2", Map.of("type", "Gateway", "key", "JOY", "facts", Map.of("asset", "JOY"), "balances", Map.of("balance", StageA.bal("0")),
                "references", Map.of("mirror", Map.of("type", "Position", "key", "gateway|JOY"))));
        StageA.position("alice|CREDIT", "alice", "0");
        StageA.position("alice|JOY", "alice", "0");
        StageA.provision("led", Map.of("type", "CreditLedger", "key", "alice", "facts", Map.of("trader", "alice"), "balances", Map.of("allowance", StageA.bal("0"))));
        System.out.println("grant        " + move("enrollGrant", "alice", "JOY", "grant|alice", "1000000", null) + "|");
        System.out.println("grant again  " + move("enrollGrant", "alice", "JOY", "grant|alice", "1000000", null));
        System.out.println("grant wrong  " + move("enrollGrant", "alice", "JOY", "grant2|alice", "5", null));
        System.out.println("in T1 100    " + move("moveCreditIn", "alice", "CREDIT", "T1", "100", null) + "|");
        System.out.println("in T1 again  " + move("moveCreditIn", "alice", "CREDIT", "T1", "100", null));
        System.out.println("in T1 200    " + move("moveCreditIn", "alice", "CREDIT", "T1", "200", null));
        System.out.println("in bad scale " + move("moveCreditIn", "alice", "CREDIT", "T9", "1.234", null));
        System.out.println("in JOY       " + move("moveCreditIn", "alice", "JOY", "T8", "1", null));
        System.out.println("out T2 30    " + move("moveCreditOut", "alice", "CREDIT", "T2", "30", null) + "|");
        System.out.println("out T3 80    " + move("moveCreditOut", "alice", "CREDIT", "T3", "80", null));
        System.out.println("out T4 80 (stale allowance, bounds) " + move("moveCreditOut", "alice", "CREDIT", "T4", "80", new BigDecimal("1000")));
        System.out.println("out T5 70    " + move("moveCreditOut", "alice", "CREDIT", "T5", "70", null) + "|");
        System.out.println(dump("alice|CREDIT", "alice") + " JOY=" + StageA.balance("alice|JOY"));
        host.close();
        System.exit(0);
    }
}
