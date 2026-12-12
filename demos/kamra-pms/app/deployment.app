domain hospitality;

application hotel {
    environment testing {
        deploy hospitality;
        transactions { mode: LOCAL; resource: hotelResource; }
    }
}

header requestContext { unique String globalSerialNumber; }
header responseContext { String status; }
transactions { default at resource hotelResource; }

scope {
    local(in requestContext, out responseContext) { bookStay; quoteStay; quoteCancellation; repriceFolio; }
}
