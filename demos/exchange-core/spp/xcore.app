domain xcore;

application xcoreApp {
    environment develop {
        deploy xcore;
        transactions {
            mode: LOCAL;
            resource: orderPool;
        }
    }
}
transactions { default at resource orderPool; }

tables entities {
    table MARKETS(Market) { primarykey(Market.symbol); }
    table POSITIONS(Position) { primarykey(Position.uid, Position.currency); }
    table BOOK_ORDERS(Order) {
        primarykey(Order.seq);
        index bookPrice(Order.side, Order.live, Order.price);
        index orderById(Order.orderId, Order.live);
        foreignkey(Order.pay) references Position;
        foreignkey(Order.receive) references Position;
        storage: fillfactor=70, autovacuum_vacuum_scale_factor=0, autovacuum_vacuum_threshold=200,
            autovacuum_analyze_scale_factor=0, autovacuum_analyze_threshold=200;
    }
}
primary {
    Market.symbol;
    Position.uid;
    Position.currency;
    PayPosition.uid;
    PayPosition.currency;
    ReceivePosition.uid;
    ReceivePosition.currency;
}
quantumStore values { attribute Position.balance; attribute Order.hold; attribute Market.fees; }

scope {
    local {
        repository market where (symbol == cmd.symbol) using orderPool for update optional findMarket;
        repository market where (symbol == cmd.symbol) using orderPool optional findOrderMarket;
        findStoredMarket;
        repository book where (symbol == cmd.symbol) using orderPool for update optional lockOrderBook;
        repository market where (symbol == range.symbol) using orderPool for update optional findBookMarket;
        repository pay where (uid == cmd.uid and currency == cmd.payCurrency) using orderPool optional findPayPosition;
        repository receive where (uid == cmd.uid and currency == cmd.receiveCurrency) using orderPool optional findReceivePosition;
        repository rest where (orderId == cmd.orderId and live == cmd.live) using orderPool for update optional findResting;
        repository asks where (side == range.askSide and live == range.live and price >= range.low) first 256 using orderPool for update findAsks;
        repository bids where (side == range.bidSide and live == range.live and price <= range.high) first 256 descending using orderPool for update findBids;
        persist asks update keys (seq) updateAsks;
        persist bids update keys (seq) updateBids;
        persist rest update keys (seq) updateResting;
        persist placed insert keys (seq) insertOrders;
        quantum resource(orderPool, Position.balance, Order.hold) record;
        quantum resource(closing, Position.balance, Order.hold, Market.fees) settleBooks;
        quantum resource(requeuing, Order.hold) requeue;
        quantum resource(orderPool, Position.balance, Order.hold) releaseAll;
        quantum resource(orderPool, Position.balance, Order.hold) releaseLots;
    }
}
