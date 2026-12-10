domain ledgerq;
application ledgerqApp { deploy ledgerq; }
transactions { default at resource records; }
tables entities { table ACCOUNTS(Account) { primarykey(Account.address, Account.asset); } }
quantumStore values { attribute Account.balance; }
scope { local {
    repository(argument(0, Account.address), argument(0, Account.asset), ordinaries) using records findOrdinaries;
    repository(argument(0, Account.address), argument(0, Account.asset), reserves) using records findReserves;
    quantum resource(movement, Account.balance) settleLegs;
} }
