domain ledgerq;
application ledgerqApp { deploy ledgerq; }
transactions { default at resource records; }
tables entities { table ACCOUNTS(Account) { primarykey(Account.address, Account.asset); } }
quantumStore values { attribute Account.balance; }
scope { local {
    quantum resource(movement, Account.balance) settleLegs;
} }
