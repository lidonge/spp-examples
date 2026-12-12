domain loyalty;
application sppApp {
    environment testing {
        deploy loyalty;
        transactions { mode: LOCAL; resource: loyaltyResource; }
    }
}
transactions { default at resource loyaltyResource; }
header requestContext { unique String globalSerialNumber; }
header responseContext { String status; }
tables entities {
    table POINT_POSITIONS(PointPosition) { primarykey(PointPosition.reference, PointPosition.bucketCode); }
}
scope {
    local {
        quantum resource(loyaltyResource, PointPosition.points) postMoves;
        planEarn; planRedeem; planExpire; planReverse; creditSpendable; debitLots; expireDueLot;
        findPointPosition;
    }
    local(in requestContext, out responseContext) { runEarn; runRedeem; runExpire; runReverse; }
}
