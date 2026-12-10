domain ledger;
application ledgerApp { deploy ledger; }
transactions { default at resource records; }
tables entities {
    table ACCOUNTS(Account) { primarykey(Account.ledger, Account.address, Account.asset); }
    table ENTRIES(Entry) { primarykey(Entry.ledger, Entry.txId, Entry.seq); }
    table TX_META(TxMeta) { primarykey(TxMeta.ledger, TxMeta.txId, TxMeta.metaKey); }
    table ACCOUNT_META(AccountMeta) { primarykey(AccountMeta.ledger, AccountMeta.address, AccountMeta.metaKey); }
}
quantumStore values { attribute Account.balance; }
scope { local {
    repository(argument(0, Account.ledger), argument(0, Account.address), argument(0, Account.asset), ordinaries) using records findOrdinaries;
    repository(argument(0, Account.ledger), argument(0, Account.address), argument(0, Account.asset), reserves) using records findReserves;
    quantum resource(movement, Account.balance) settleLegs;
    at resource(records) persist ordinaries insertIfAbsent keys (ledger, address, asset) openOrdinaries;
    at resource(records) persist reserves insertIfAbsent keys (ledger, address, asset) openReserves;
    at resource(records) persist entries insert keys (ledger, txId, seq) insertEntries;
    at resource(records) persist txMetas insert keys (ledger, txId, metaKey) insertTxMetas;
    at resource(records) persist accountMetas upsert keys (ledger, address, metaKey) saveAccountMetas;
    query volumes using mybatis "mappers/ledger.xml#accountVolumes" accountVolumes;
    query assetVolumes using mybatis "mappers/ledger.xml#aggregateVolumes" aggregateVolumes;
    query assetVolumes using mybatis "mappers/ledger.xml#groupedVolumes" groupedVolumes;
    query txRefs using mybatis "mappers/ledger.xml#transactionsByMeta" transactionsByMeta;
} }
