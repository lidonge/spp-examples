domain insurance;
tables entities { table CLAIM_FUNDS(ClaimFunds) { primarykey(ClaimFunds.accountId); } }
scope {
    local(in requestContext, out responseContext) {
        runClaim;
        settleClaim;
        triageClaim; assessClaim; preparePayout; confirmPayout;
        quantum resource(claimResource, ClaimFunds.available, ClaimFunds.reserved, ClaimFunds.paid) reserveFunds;
        quantum resource(claimResource, ClaimFunds.available, ClaimFunds.reserved, ClaimFunds.paid) bookPayout;
    }
}
quantumStore providerPositions {
    attribute ClaimFunds.available;
    attribute ClaimFunds.reserved;
    attribute ClaimFunds.paid;
}
application sppApp { environment testing { deploy insurance; transactions { mode: LOCAL; resource: claimResource; } } }
