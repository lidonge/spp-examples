domain opexv11;
decimal default (32,14) as long128;
decimal (18,10) as long;
application opexv11App { deploy opexv11; }
push group OrderBook services recordBuy, recordSell, matchBooks, settleBooks, closeOrders, cancelOrder, creditIn, creditOut, grantJoy, recordMove;
check pushdown strict;
bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
bind MarketAccount.fresh : ring;
bind CreditLedger.receipts : ring;
group value OrderBook Market on MarketAccount.symbol;
schedule matchBooks(config, market, report) after recordBuy, recordSell;
schedule settleBooks(market, report) after matchBooks;
schedule closeOrders(market) after settleBooks;
schedule recordMove(move, ledger, outcome) after creditIn, creditOut, grantJoy;

quantumStore localValues {
    attribute MarketAccount.cash;
    attribute QueueItem.qty;
    attribute QueueItem.claim;
    attribute QueueItem.improvement;
    attribute Position.balance;
    attribute Gateway.balance;
    attribute CreditLedger.allowance;
}

primary {
    MarketAccount.symbol;
    QueueItem.orderId;
    Position.account;
    Gateway.asset;
    CreditLedger.trader;
}
