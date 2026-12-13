domain inventory;

application openboxesApplication {
    environment testing {
        deploy inventory;
        transactions {
            mode: LOCAL;
            resource: stockResource;
        }
    }
}

tables entities {
    table STOCK(Stock) {
        primarykey(Stock.positionCode);
    }
}

transactions {
    default at resource stockResource;
}

play Source by inventory.Stock {
    positionCode = positionCode;
    units = units;
}

play Destination by inventory.Stock {
    positionCode = positionCode;
    units = units;
}

header requestContext {
    unique String globalSerialNumber;
}

header responseContext {
    String status;
}

scope {
    local(in requestContext, out responseContext) {
        postReceipt;
        postIssue;
        transferStock;
        adjustStock;
        showAvailability;
    }
    local {
        findStock;
        checkReceipt;
        checkIssue;
        checkTransfer;
        checkAdjustment;
        replayHistory;
        readAvailability;
        quantum resource(stockResource, Stock.units) moveUnits;
        quantum resource(stockResource, Stock.units) raiseUnits;
        quantum resource(stockResource, Stock.units) lowerUnits;
    }
}
