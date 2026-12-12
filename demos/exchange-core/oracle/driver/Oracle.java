import exchange.core2.core.ExchangeApi;
import exchange.core2.core.ExchangeCore;
import exchange.core2.core.common.*;
import exchange.core2.core.common.api.*;
import exchange.core2.core.common.api.binary.BatchAddSymbolsCommand;
import exchange.core2.core.common.api.reports.*;
import exchange.core2.core.common.cmd.OrderCommand;
import exchange.core2.core.common.config.ExchangeConfiguration;
import exchange.core2.core.common.config.PerformanceConfiguration;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** Drives the ORIGINAL exchange-core (ExchangeCore pipeline: risk engine R1 -> matching engine (default OrderBookNaiveImpl) -> risk engine R2)
 *  over command sequences. stdin: one sequence per line (tools/gen-cases.py, oracle text form):
 *    id|bk qk takerFee makerFee|u:base:quote,...|P u o BID|ASK TYPE price reserve size;C u o;M u o price;R u o size
 *  stdout: one JSON object per sequence: per command the result code, the matcher events in pipeline order and every user's
 *  base/quote balance after the command; at the end the open orders (by order id) and the collected fees per currency. */
public final class Oracle {
    static final int SYM = 1, BASE = 1, QUOTE = 2;
    static UUID id(long n) { return new UUID(0L, n); }

    public static void main(String[] a) throws Exception {
        ExchangeConfiguration cfg = ExchangeConfiguration.defaultBuilder()
                .performanceCfg(PerformanceConfiguration.baseBuilder().build()).build();
        ExchangeCore core = ExchangeCore.builder().resultsConsumer((cmd, seq) -> { }).exchangeConfiguration(cfg).build();
        core.startup();
        ExchangeApi api = core.getApi();
        long tx = 1;
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        PrintStream out = new PrintStream(new BufferedOutputStream(System.out), false, StandardCharsets.UTF_8);
        for (String line; (line = in.readLine()) != null; ) {
            if (line.isBlank()) continue;
            String[] f = line.split("\\|", -1);
            String[] s = f[1].trim().split(" ");
            api.submitCommandAsync(ApiReset.builder().build()).get();
            CoreSymbolSpecification spec = CoreSymbolSpecification.builder().symbolId(SYM).type(SymbolType.CURRENCY_EXCHANGE_PAIR)
                    .baseCurrency(BASE).quoteCurrency(QUOTE).baseScaleK(Long.parseLong(s[0])).quoteScaleK(Long.parseLong(s[1]))
                    .takerFee(Long.parseLong(s[2])).makerFee(Long.parseLong(s[3])).build();
            api.submitBinaryDataAsync(new BatchAddSymbolsCommand(spec)).get();
            List<Long> users = new ArrayList<>();
            for (String u : f[2].split(",")) {
                String[] p = u.split(":");
                long uid = Long.parseLong(p[0]); users.add(uid);
                api.submitCommandAsync(ApiAddUser.builder().uid(id(uid)).build()).get();
                long b = Long.parseLong(p[1]), q = Long.parseLong(p[2]);
                if (b != 0) api.submitCommandAsync(ApiAdjustUserBalance.builder().uid(id(uid)).currency(BASE).amount(b).transactionId(tx++).build()).get();
                if (q != 0) api.submitCommandAsync(ApiAdjustUserBalance.builder().uid(id(uid)).currency(QUOTE).amount(q).transactionId(tx++).build()).get();
            }
            StringBuilder j = new StringBuilder("{\"id\":\"").append(f[0]).append("\",\"steps\":[");
            String[] cmds = f[3].isEmpty() ? new String[0] : f[3].split(";");
            for (int k = 0; k < cmds.length; k++) {
                String[] c = cmds[k].trim().split(" ");
                long u = Long.parseLong(c[1]), o = Long.parseLong(c[2]);
                ApiCommand cmd = switch (c[0]) {
                    case "P" -> ApiPlaceOrder.builder().uid(id(u)).orderId(id(o)).symbol(SYM).action(OrderAction.valueOf(c[3]))
                            .orderType(OrderType.valueOf(c[4])).price(Long.parseLong(c[5])).reservePrice(Long.parseLong(c[6]))
                            .size(Long.parseLong(c[7])).build();
                    case "C" -> ApiCancelOrder.builder().uid(id(u)).orderId(id(o)).symbol(SYM).build();
                    case "M" -> ApiMoveOrder.builder().uid(id(u)).orderId(id(o)).symbol(SYM).newPrice(Long.parseLong(c[3])).build();
                    case "R" -> ApiReduceOrder.builder().uid(id(u)).orderId(id(o)).symbol(SYM).reduceSize(Long.parseLong(c[3])).build();
                    default -> throw new IllegalArgumentException(cmds[k]);
                };
                OrderCommand r = api.submitCommandAsyncFullResponse(cmd).get();
                if (k > 0) j.append(',');
                j.append("{\"code\":\"").append(r.resultCode).append("\",\"ev\":[");
                boolean first = true;
                for (MatcherTradeEvent e = r.matcherEvent; e != null; e = e.nextEvent) {
                    if (!first) j.append(',');
                    first = false;
                    j.append('"');
                    switch (e.eventType) {
                        case TRADE -> j.append("T ").append(e.matchedOrderIdLo).append(' ').append(e.size).append(' ').append(e.price)
                                .append(' ').append(e.matchedOrderCompleted ? 1 : 0).append(' ').append(e.activeOrderCompleted ? 1 : 0);
                        case REDUCE -> j.append("R ").append(e.size).append(' ').append(e.activeOrderCompleted ? 1 : 0);
                        case REJECT -> j.append("J ").append(e.size);
                        default -> j.append(e.eventType);
                    }
                    j.append('"');
                }
                j.append("],\"bal\":{");
                for (int i = 0; i < users.size(); i++) {
                    SingleUserReportResult rep = api.processReport(new SingleUserReportQuery(id(users.get(i))), (int) (tx++)).get();
                    if (i > 0) j.append(',');
                    j.append('"').append(users.get(i)).append("\":[").append(rep.getAccounts().get(BASE)).append(',')
                            .append(rep.getAccounts().get(QUOTE)).append(']');
                }
                j.append("}}");
            }
            j.append("],\"orders\":[");
            TreeMap<Long, String> open = new TreeMap<>();
            for (long uid : users) {
                SingleUserReportResult rep = api.processReport(new SingleUserReportQuery(id(uid)), (int) (tx++)).get();
                List<Order> os = rep.getOrders() == null ? null : rep.getOrders().get(SYM);
                if (os != null) for (Order o : os)
                    open.put(o.orderIdLo, "[" + uid + "," + o.orderIdLo + ",\"" + o.action + "\"," + o.price + "," + o.size + ","
                            + o.filled + "," + o.reserveBidPrice + "]");
            }
            j.append(String.join(",", open.values()));
            TotalCurrencyBalanceReportResult tot = api.processReport(new TotalCurrencyBalanceReportQuery(), (int) (tx++)).get();
            long fb = tot.getFees() == null ? 0 : tot.getFees().get(BASE), fq = tot.getFees() == null ? 0 : tot.getFees().get(QUOTE);
            j.append("],\"fees\":[").append(fb).append(',').append(fq).append("]}");
            out.println(j);
        }
        out.flush();
        core.shutdown();
        System.exit(0);
    }
}
