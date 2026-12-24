"""Declarations each book excerpt needs so that it compiles. Keys are `<file>#<n>`: the n-th SPP, APP or PHY
block of the file, counted from 0 (see `check_book_snippets.py --list`). A block found verbatim in a compiled
demo needs no entry. Fields: `spp`, `app`, `phy` (a prelude placed before the excerpt), `wrap` (a template with
{code}), `siblings` (other blocks that complete the domain), `extra` (files of other domains), `domain`,
`environment`, `demo` (compile inside a copy of this demo source directory), `compile` (never accept a
verbatim match, always compile)."""

BUYER_GOODS = 'Entity Buyer short buyer { String no; }\nEntity Goods short goods { String code; String name; decimal(19,2) price; }\n'
CART_LINE = BUYER_GOODS + 'Role CartLine { Buyer; Goods; int quantity; }\n'

# A one-domain application with a local quantum store. `tables` lists the entity tables.
def ledger_app(tables, plays='', repos=''):
    return f'''application bkApp {{ environment develop {{ deploy bk; transactions {{ mode: LOCAL; resource: bkRes; }} }} }}
tables entities {{ {tables} }}
transactions {{ default at resource bkRes; }}
scope {{ local {{ {repos} }} }}
{plays}
'''

LEDGER_PHY = '''phy { environment develop {
    repository records { adapter jdbcObjectRepository; config default = true; config appDdlTables = true;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; config table = "records"; }
    backend ledgerDb { adapter localJdbc; at bkRes; repository records; quantumStore q;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
    quantumStore q { adapter jdbcQuantum; config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver";
        config journalStore = "com.servpp.service.transaction.JdbcQuantumJournalStore"; config journalTable = "journal"; config valueTable = "vals"; }
} }
'''

ASYNC_SPP = 'Entity Entry { String ref; long amount; }\nContract Report short report { String ref; long amount; }\natomic calculate prepareEntry(Report, Entry) { entry.ref = report.ref; entry.amount = report.amount; }\nScenario record(Report, Entry) { prepareEntry; transaction { insertEntry; } }\n'
ASYNC_APP_BASE = 'application bkApp { environment develop { deploy bk; transactions { mode: LOCAL; resource: bkRes; } } }\ntables entities { table ENTRY(Entry) { primarykey(Entry.ref); } }\ntransactions { default at resource bkRes; }\nscope { local { persist entry insert keys (ref) insertEntry; record; } }\n'
ASYNC_HOOK = 'technical services { backgroundWrites; }\nintercept insertEntry { before: backgroundWrites; }\n'
ASYNC_PHY_HEAD = '''phy { environment develop {
    repository records { adapter jdbcObjectRepository; config default = true; config appDdlTables = true;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; config table = "records"; }
    backend ledgerDb { adapter localJdbc; at bkRes; repository records;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
'''
ASYNC_PHY_BIND = '    technical service backgroundWrites { implementation: "com.servpp.service.technical.DurableAsyncService"; }\n} }\n'

MARKET_APP = ledger_app('table MARKET(MarketAccount) { primarykey(MarketAccount.symbol); } table POT(Pot) { primarykey(Pot.code); }',
                        repos='repository market where (symbol == market.symbol) using records findMarketAccount;\n'
                              '        repository pot where (code == pot.code) using records findPot;')
# a scenario that moves quantum into an entity, so that the application needs a quantum store and its resource
MARKET_HOST = '''Entity Pot { String code; quantum decimal(32,14) cash; }
Contract Req short req { decimal(32,14) amount; }
quantum update fill(MarketAccount, Pot, Req) { pot.cash -> market.cash : req.amount; }
Scenario host(MarketAccount, Pot, Req) { transaction { fill bounds { pot.cash: [0, null]; }; } }
'''

MOVE = 'Entity Account { String code; quantum long cash; quantum long hold; }\nRole Origin short origin;   Role Dest short dest;\ntake Account as Origin;     take Account as Dest;\nContract Transfer short transfer { long amount; }\n'
MOVE_APP = ledger_app('table ACCOUNT(Account) { primarykey(Account.code); }',
                      repos='repository account where (code == account.code) using records findAccount;',
                      plays='play Origin by bk.Account { code = code; cash = cash; hold = hold; }\nplay Dest by bk.Account { code = code; cash = cash; hold = hold; }')

# A quantum store without a scenario: the quantum attributes are listed in APP and PHY gives the store.
def q_app(attrs, plays=''):
    attributes = ''.join(f'    attribute {a};\n' for a in attrs)
    return f'application bkApp {{ deploy bk; }}\nquantumStore q {{\n{attributes}}}\n{plays}\n'

Q_PHY = '''phy {
    quantumStore q {
        adapter jdbcQuantum;
        config datasourceUrl = "jdbc:h2:mem:bk;DB_CLOSE_DELAY=-1";
        config driverClassName = "org.h2.Driver";
        config journalTable = "bk_journal";
        config valueTable = "bk_values";
        config journalStore = "com.servpp.service.transaction.JdbcQuantumJournalStore";
    }
}
'''

def plain_phy(res='bkRes'):
    return PLAIN_PHY.replace('bkRes', res)


PLAIN_PHY = '''phy { environment develop {
    repository records { adapter jdbcObjectRepository; config default = true; config appDdlTables = true;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; config table = "records"; }
    backend ledgerDb { adapter localJdbc; at bkRes; repository records;
        config datasourceUrl = "jdbc:h2:mem:l;DB_CLOSE_DELAY=-1"; config driverClassName = "org.h2.Driver"; }
} }
'''

SLIP = '''Entity Slot { String owner; String kind; quantum long pieces; }
Role Giving short giving, givings;
Role Receiving short receiving, receivings;
take Slot as Giving;
take Slot as Receiving;
Role SlipLine { String kind; long units; }
Contract Slip { String giver; String taker; SlipLine[] lines; }
'''
SLIP_APP = '''application bkApp { environment develop { deploy bk; transactions { mode: LOCAL; resource: bkRes; } } }
tables entities { table SLOT(Slot) { primarykey(Slot.owner, Slot.kind); } }
transactions { default at resource bkRes; }
scope { local { repository slot where (owner == slot.owner and kind == slot.kind) using records findSlot; } }
play Giving by bk.Slot { owner = owner; kind = kind; pieces = pieces; }
play Receiving by bk.Slot { owner = owner; kind = kind; pieces = pieces; }
'''

SLIP_SCENARIO = 'Scenario s(Slip, Giving[], Receiving[]) { transaction { moveSlip bounds { givings.pieces: [0, null]; }; } }\n'

OPEX_APP_HEAD = '''decimal default (32,14) as long128;
decimal (18,10) as long;
application opexv11App { deploy opexv11; }
'''
OPEX_APP_TAIL = '''bind BookQueue.items : ring;
bind MarketAccount.bids : ring;
bind MarketAccount.asks : ring;
bind MarketAccount.fresh : ring;
quantumStore localValues {
    attribute MarketAccount.cash;
    attribute QueueItem.qty;
    attribute QueueItem.claim;
    attribute QueueItem.improvement;
    attribute Position.balance;
}
primary {
    MarketAccount.symbol;
    QueueItem.orderId;
    Position.account;
}
'''

TECH_SPP = 'Contract Doc short doc { int n; }\natomic calculate bump(Doc) { doc.n += 1; }\nScenario run(Doc) { bump; }\n'

LINES = '''Enum Status { OPEN, DONE }
Enum Phase { SAVED, DELETED, OPEN }
Role Line short line, lines { Status status; decimal(15,2) amount; }
Contract Order short order { decimal(15,2) biggest; decimal(15,2) openTotal; boolean known; String kind; Phase phase; }
'''

CART = '''Enum Kind { FEE, TAX }
Role Detail { Kind kind; decimal(15,2) total; }
Role Item { int qty; decimal(15,2) amount; String note; Date due; Detail[] details; }
Contract Cart { Item[] items; int unnoted; boolean hasGap; decimal(15,2) fees; }
'''

TOPUP = ('Entity Account { String code; quantum long balance; }\nRole Wallet; Role TopUpSource; Role Shop;\n'
         'take Account as Wallet; take Account as TopUpSource; take Account as Shop;\nContract Payment { long topUp; long price; }\n')
TOPUP_APP = ledger_app('table ACCOUNT(Account) { primarykey(Account.code); }',
                       repos='repository account where (code == account.code) using records findAccount;',
                       plays='play Wallet by bk.Account { code = code; balance = balance; }\n'
                             'play TopUpSource by bk.Account { code = code; balance = balance; }\n'
                             'play Shop by bk.Account { code = code; balance = balance; }')
FEE = ('Enum Rej { NO_AMOUNT, OVER_LIMIT, NO_FEE }\nEntity Account { String code; quantum long cash; quantum long hold; }\n'
       'Role Origin short origin;   Role Dest short dest;\ntake Account as Origin;     take Account as Dest;\n'
       'Contract Transfer short transfer { long amount; long fee; }\n'
       'atomic check positiveAmount(Transfer) { require(transfer.amount > 0, Rej.NO_AMOUNT); }\n'
       'atomic check withinDailyLimit(Transfer) { require(transfer.amount <= 10000, Rej.OVER_LIMIT); }\n'
       'atomic check feeApplies(Transfer) { require(transfer.fee > 0, Rej.NO_FEE); }\n'
       'quantum update move(Origin, Dest, Transfer) { origin.cash -> dest.cash : transfer.amount; }\n'
       'quantum update chargeFee(Origin, Dest, Transfer) { origin.cash -> dest.hold : transfer.fee; }\n')

FX = ('Entity Account { String code; quantum decimal(19,2) balance; }\n'
      'Role CustomerUsd short customerUsd;   Role BankUsd short bankUsd;   Role BankEur short bankEur;   Role CustomerEur short customerEur;\n'
      'take Account as CustomerUsd;   take Account as BankUsd;   take Account as BankEur;   take Account as CustomerEur;\n'
      'Contract Deal short deal { decimal(19,2) usd; decimal(19,2) eur; }\n')
FX_APP = ledger_app('table ACCOUNT(Account) { primarykey(Account.code); }',
                    repos='repository account where (code == account.code) using records findAccount;',
                    plays=''.join(f'play {r} by bk.Account {{ code = code; balance = balance; }}\n' for r in ('CustomerUsd', 'BankUsd', 'BankEur', 'CustomerEur')))
READ_SOURCE_SPP = ('Entity Entry short entry { String code; decimal(15,2) amount; }\nEntity Fee short fee { String code; decimal(15,2) amount; }\n'
                   'readonly Scenario show(Entry, Fee) { findEntry by entry.code = "E"; findFee by fee.code = "F"; }\n')
READ_SOURCE_APP = ('tables entities { table ENTRY(Entry) { primarykey(Entry.code); } table FEE(Fee) { primarykey(Fee.code); } }\n'
                   'scope { local { repository entry where (code == entry.code) using records findEntry;\n'
                   '        repository fee where (code == fee.code) using records findFee; } }\n')
READ_SOURCE_PHY = ('phy { repository records { adapter jdbcObjectRepository; config default = true; config appDdlTables = true; '
                   'config datasourceUrl = "jdbc:h2:mem:reads"; config driverClassName = "org.h2.Driver"; } }\n')
BILL_SPP = ('const long DisplayBase = 10;\nconst long BillAmountWidthFactor = 100000000;\n'
            'Enum BillOutcome { MISSING_ACCOUNT_ID, CANCELLED, MISSING_ACCOUNT, NOTHING_DUE, ATTEMPT_PAYMENT }\n'
            'Enum BillConfirmation { YES, NO }\nEnum BillAccountLookup { FOUND, NOT_FOUND }\n'
            'Role BillPaymentFacts { boolean accountIdPresent; BillConfirmation confirmation; BillAccountLookup lookup; }\n'
            'Role BillPaymentAccount { long balance; }\nRole BillPaymentPlan { BillOutcome outcome; long amount; }\n'
            'readonly Scenario assess = planBillPayment;\n')

CONTEXTS = {
    'java.md#0': {'demo': 'examples/tutorial-30min/src', 'environment': 'develop',
        'files': {'spp': 'transfer.spp'}, 'compile': True},
    'typescript.md#0': {'demo': 'examples/tutorial-30min/src', 'environment': 'develop',
        'files': {'spp': 'balance.spp'}, 'compile': True},
    'python.md#0': {'demo': 'examples/tutorial-30min/src', 'environment': 'develop',
        'files': {'spp': 'model.spp'}, 'compile': True},
    '06-composition-and-conservation.md#0': {'spp': TOPUP, 'app': TOPUP_APP, 'phy': LEDGER_PHY,
        'wrap': '{code}\nScenario s(Wallet, TopUpSource, Shop, Payment) { transaction { topUpAndPay bounds { wallet.balance: [0, null]; topUpSource.balance: [0, null]; }; } }'},
    '12-layers.md#0': {'siblings': ['12-layers.md#1', '12-layers.md#2']},
    '12-layers.md#1': {'siblings': ['12-layers.md#0', '12-layers.md#2']},
    '12-layers.md#2': {'siblings': ['12-layers.md#0', '12-layers.md#1']},
    '15-atomic-services.md#1': {'spp': FEE, 'app': MOVE_APP, 'phy': LEDGER_PHY},
    '14-take.md#1': {'spp': CART_LINE + 'Entity ReservationSource { String no; }\n'},
    '14-take.md#2': {'spp': 'Entity A { String k; }\nEntity B { String k; }\nEntity C { String k; }\nEntity D { String k; }\n'},
    '14-take.md#3': {'spp': 'Entity A { String k; }\nEntity B { String k; }\nRole R1; Role R2;\n'},
    '14-take.md#4': {'spp': 'Entity Product { String code; }\nEntity Package { String code; }\n'},
    '14-take.md#5': {'spp': 'Entity Goods short goods { String name; decimal(19,2) price; }\n'},
    '14-take.md#9': {'spp': CART_LINE.replace('Role CartLine { Buyer; Goods; int quantity; }', 'Role CartLine { String cartLineId; Buyer; Goods; int quantity; }')},
    '15-atomic-services.md#0': {'app': 'tables roles { table BOOKS(Book) { primarykey(Book.code, Book.edition); } }\n'},
    '16-calculation-and-rules.md#0': {'spp': 'Role OrderLine { decimal(19,2) amount; }\nContract ShopOrder { decimal(19,2) subtotal; OrderLine[] lines; }\n'},
    '16-calculation-and-rules.md#1': {'spp': 'Role QueueItem { long acceptNo; }\n' + MARKET_HOST, 'app': MARKET_APP, 'phy': LEDGER_PHY},
    '16-calculation-and-rules.md#2': {'spp': LINES + 'atomic calculate reset(Order) { order.known = false; }\n', 'wrap': 'atomic calculate t(Order) {\n{code}\n}'},
    '16-calculation-and-rules.md#3': {'spp': LINES, 'wrap': 'atomic calculate t(Order, Line[]) {\n{code}\n}'},
    '16-calculation-and-rules.md#4': {'spp': CART},
    '16-calculation-and-rules.md#5': {'spp': CART},
    '16-calculation-and-rules.md#6': {'spp': CART},
    '16-calculation-and-rules.md#7': {'spp': 'Role Line { decimal(15,2) amount; String code; }\nContract Statement { decimal(15,2) fee; Line[] lines; }\n'},
    '16-calculation-and-rules.md#8': {'spp': 'Contract Offer { decimal(15,6) annual; decimal(15,6) monthly; decimal(15,6) bid; decimal(15,6) ask; decimal(15,6) spread; decimal(15,6) growth; decimal(15,6) shown; int months; }\n'},
    '16-calculation-and-rules.md#10': {'spp': 'Contract Shift { DateTime starts; DateTime ends; DateTime breakAt; DateTime late; long minutes; long hours; long early; boolean onBreak; boolean afterLaunch; Date day; DateTime midnight; }\n'},
    '16-calculation-and-rules.md#9': {'spp': 'Contract Loan { Date startDate; Date dueDate; Date reviewDate; Date maturity; Date asOfDate; Date lastDayOfMonth; int elapsedDays; boolean overdue; boolean inGrace; }\n'},
    '17-scenarios.md#2': {'spp': 'Contract Doc { int n; }\natomic calculate summarize(Doc) { doc.n = 1; }\natomic calculate classify(Doc) { doc.n = 2; }\n'},
    '15-atomic-services.md#5': {
    # per-member collection bounds (section moved here from Chapter 16)
        'spp': 'Entity Account short account, accounts { String code; long floor; quantum long balance; }\nRole Source short source;\ntake Account as Source;\nContract Req { long amount; }\n'
               'quantum update transfer(Source, Account[]) { for (Account a : accounts) { a.balance -> source.balance : 1; } }\n',
        'wrap': 'Scenario s(Source, Account[], Req) {\n    transaction {\n        {code}\n    }\n}',
        'app': ledger_app('table ACCOUNT(Account) { primarykey(Account.code); }', repos='repository account where (code == account.code) using records findAccount;',
                          plays='play Source by bk.Account { code = code; balance = balance; }'),
        'phy': LEDGER_PHY},
    '19-transactions.md#3': {'demo': 'demos/petstore/src/main/spp', 'domain': 'petshop', 'files': {'spp': 'petshop/reservation/petshop-scene-reserveShopPet.spp'},
        'wrap': 'Scenario reserveShopPet(Buyer, Goods, StockLine[], PetReservationAgreement) {\n{code}\n}'},
    '20-quantum-execution.md#11': {'spp': SLIP + SLIP_SCENARIO, 'app': SLIP_APP, 'phy': LEDGER_PHY},
    '20-quantum-execution.md#12': {'spp': SLIP + SLIP_SCENARIO, 'app': SLIP_APP, 'phy': LEDGER_PHY},
    '20-quantum-execution.md#1': {'spp': MOVE.replace('long amount;', 'long amount; long held;') + 'Scenario host(Origin, Dest, Transfer) { transaction { move bounds { origin.cash: [0, null]; dest.cash: [0, null]; }; } }\n',
                                  'app': MOVE_APP, 'phy': LEDGER_PHY},
    '21-recovery.md#1': {'skip': 'S++ Enterprise example: APP compensation rules are refused by the Community CLI', 'spp': 'Contract Wallet short wallet { long credit; }\nContract Stock short stock { long available; }\nContract SalesOrder short salesOrder { long total; }\n'
                                + ''.join(f'atomic update {n}({p});\n' for n, p in (('reserveCredit', 'Wallet'), ('releaseCredit', 'Wallet'), ('deductInventory', 'Stock'), ('restoreInventory', 'Stock'), ('openSalesOrder', 'SalesOrder'), ('cancelSalesOrder', 'SalesOrder'))),
                         'app': 'application bkApp { environment develop { deploy bk; transactions { mode: AT; resource: shopRecords; } } }\ntransactions { default at resource shopRecords; }\n',
                         'phy': plain_phy('shopRecords'),
                         'wrap': 'scope { local {\n{code}\n} }'},
    '22-generation-and-runtime.md#0': {'spp': 'Enum Rej { FACILITY_NOT_FOUND, FACILITY_NOT_ACTIVE }\nEntity Deposit short deposit { String depositId; decimal(15,2) amount; }\nContract Order short order { String facilityId; decimal(15,2) amount; }\n'
                                       'Scenario initiateDeposit(Deposit, Order) { transaction { insertDeposit; } }\n',
                                       'app': ledger_app('table DEPOSIT(Deposit) { primarykey(Deposit.depositId); }', repos='repository deposit where (depositId == deposit.depositId) using records findDeposit;'),
                                       'phy': PLAIN_PHY},
    '22-generation-and-runtime.md#3': {'basic': 'generator/src/test/resources/opex-trading-v011', 'domain': 'opexv11', 'files': {'app': 'opexv11.app'},
                                       'app': OPEX_APP_HEAD + OPEX_APP_TAIL},
    '17-scenarios.md#3': {'app': ledger_app('table ACCOUNT(Account) { primarykey(Account.code); } table ENTRY(Entry) { primarykey(Entry.ref); }', repos='pay;',
                                            plays='play Origin by bk.Account { code = code; cash = cash; allowance = allowance; used = used; }\nplay Dest by bk.Account { code = code; cash = cash; allowance = allowance; used = used; }'),
                          'phy': LEDGER_PHY},
    '23-separation-benefits.md#4': {'spp': READ_SOURCE_SPP, 'app': READ_SOURCE_APP, 'phy': READ_SOURCE_PHY, 'siblings': ['23-separation-benefits.md#5']},
    '23-separation-benefits.md#5': {'spp': READ_SOURCE_SPP, 'app': READ_SOURCE_APP, 'phy': READ_SOURCE_PHY, 'siblings': ['23-separation-benefits.md#4']},
    '23-separation-benefits.md#10': {'siblings': ['23-separation-benefits.md#9']},
    '23-separation-benefits.md#6': {'app': ASYNC_APP_BASE + ASYNC_HOOK, 'phy': ASYNC_PHY_HEAD + ASYNC_PHY_BIND},
    '23-separation-benefits.md#7': {'spp': ASYNC_SPP, 'app': ASYNC_APP_BASE, 'phy': ASYNC_PHY_HEAD + ASYNC_PHY_BIND},
    '23-separation-benefits.md#8': {'spp': ASYNC_SPP, 'app': ASYNC_APP_BASE + ASYNC_HOOK, 'phy': ASYNC_PHY_HEAD, 'wrap': '{code}\n} }'},
    '24-performance-services.md#0': {'spp': 'Entity Fee { String code; decimal(15,2) rate; }\nContract Ask short ask { String code; }\nScenario lookup(Fee, Ask) { findFee; identify(fee); transaction { updateFee; } }\n',
                                     'app': 'application bkApp { environment develop { deploy bk; transactions { mode: LOCAL; resource: bkRes; } } }\ntransactions { default at resource bkRes; }\nscope { local { repository fee where (code == fee.code) using records findFee; lookup; } }\n',
                                     'phy': ASYNC_PHY_HEAD + '} }\n'},
    '27-operations-and-evolution.md#0': {'spp': TECH_SPP, 'siblings': ['27-operations-and-evolution.md#1']},
    '27-operations-and-evolution.md#1': {'spp': TECH_SPP, 'siblings': ['27-operations-and-evolution.md#0']},
    '36-carddemo.md#1': {'by_line': True},
    # Chapter 38 quotes the OPEX demo core (demos/opex-exchange/qsvc): pass that directory as an --excerpt-root.
    '38-opex.md#0': {'by_line': True},
    '38-opex.md#1': {'by_line': True},
    '38-opex.md#2': {'by_line': True},
    '39-claims-and-evidence.md#0': {'spp': 'Role TransferReceipt { String transferId; long amount; }\n', 'app': q_app(['CreditLedger.allowance']) + 'primary { CreditLedger.trader; }\n', 'phy': Q_PHY},
    'g-language-reference-2612.md#0': {'siblings': ['g-language-reference-2612.md#1', 'g-language-reference-2612.md#2']},
    'g-language-reference-2612.md#1': {'siblings': ['g-language-reference-2612.md#0', 'g-language-reference-2612.md#2']},
    'g-language-reference-2612.md#2': {'siblings': ['g-language-reference-2612.md#0', 'g-language-reference-2612.md#1']},
    'g-language-reference-2612.md#6': {'extra': {
        'host.spp': 'domain quantumdemo;\nScenario host(Origin, Dest, Transfer) { transaction { move bounds { origin.cash: [0, null]; dest.hold: [0, null]; }; } }\n',
        'quantumdemo.app': 'domain quantumdemo;\n' + MOVE_APP.replace('bk', 'quantumdemo'),
        'quantumdemo.phy': 'domain quantumdemo;\n' + LEDGER_PHY.replace('bk', 'quantumdemo')}},
    'h-app-keys-and-targets.md#0': {'extra': {
        'exchange-store.app': 'domain exchange;\napplication exchangeApp { deploy exchange; }\nquantumStore q { attribute MarketAccount.cash; attribute QueueItem.qty; attribute Position.balance; }\nprimary { MarketAccount.symbol; Position.code; }\n',
        'exchange.phy': 'domain exchange;\n' + Q_PHY}},
    'h-app-keys-and-targets.md#1': {'siblings': ['h-app-keys-and-targets.md#0'], 'extra': {
        'exchange-store.app': 'domain exchange;\napplication exchangeApp { deploy exchange; }\nquantumStore q { attribute MarketAccount.cash; attribute QueueItem.qty; attribute Position.balance; }\nprimary { MarketAccount.symbol; Position.code; }\n',
        'exchange.phy': 'domain exchange;\n' + Q_PHY}},
    'h-app-keys-and-targets.md#2': {'spp': 'Entity CardAccountUpdateRow { String id; long balance; }\n'},
    'h-app-keys-and-targets.md#3': {'spp': 'Entity Order { long seq; String side; boolean live; decimal(18,10) price; }\n'},
    '16-calculation-and-rules.md#11': {'spp': 'Role Clock { Date day; Date end; boolean valid; int y; int m; int d; }\n'},
}

# Book gaps of 2026-12-13: contexts for the blocks added to Chapters 14, 19, 20, 22, 23 and 27.
PLAYED_APP = 'tables entities { table ITEMS(Item) { primarykey(Item.id); } }\nscope { local {} }\n'
PLAYED_PHY = ('phy { repository records { adapter jdbcObjectRepository; config default = true; config persistenceMode = AT; '
              'config persistenceResource = records; config datasourceUrl = "jdbc:h2:mem:played"; config driverClassName = "org.h2.Driver"; } }\n')
REFUND = ('Enum OrderStatus { PAID, REFUNDED }\n'
          'Entity Buyer short buyer { String no; quantum decimal(19,2) wallet; }\n'
          'Entity Merchant short merchant { String no; quantum decimal(19,2) cash; }\n'
          'Entity ShopOrder short shopOrder { String no; decimal(19,2) total; OrderStatus status; }\n'
          'Contract RefundAgreement short refundAgreement { decimal(19,2) amount; }\n'
          'atomic calculate calculateRefund(ShopOrder, RefundAgreement) { refundAgreement.amount = shopOrder.total; shopOrder.status = OrderStatus.REFUNDED; }\n'
          'quantum update refundOrderFunds(Merchant, Buyer, RefundAgreement) { merchant.cash -> buyer.wallet : refundAgreement.amount; }\n')
REFUND_APP = ledger_app('table BUYER(Buyer) { primarykey(Buyer.no); } table MERCHANT(Merchant) { primarykey(Merchant.no); } table SHOP_ORDER(ShopOrder) { primarykey(ShopOrder.no); }',
                        repos='repository buyer where (no == buyer.no) using records findBuyer;\n'
                              '        repository merchant where (no == merchant.no) using records findMerchant;\n'
                              '        repository shopOrder where (no == shopOrder.no) using records findShopOrder;')
SWEEP = ('Entity Account { String code; quantum decimal(19,2) cash; }\nRole Wallet short wallet;   Role Savings short savings;\n'
         'take Account as Wallet;     take Account as Savings;\nContract Sweep short sweep { decimal(19,2) amount; }\n')
SWEEP_APP = ledger_app('table ACCOUNT(Account) { primarykey(Account.code); }',
                       repos='repository account where (code == account.code) using records findAccount;',
                       plays='play Wallet by bk.Account { code = code; cash = cash; }\nplay Savings by bk.Account { code = code; cash = cash; }')
FEE_PAY = ('Entity Account { String code; quantum decimal(19,2) cash; }\nRole Origin short origin;   Role Dest short dest;   Role Bank short bank;\n'
           'take Account as Origin;     take Account as Dest;     take Account as Bank;\n'
           'Contract Payment short payment { decimal(19,2) amount; decimal(9,4) rate; decimal(19,2) minimum; }\n')
FEE_PAY_APP = ledger_app('table ACCOUNT(Account) { primarykey(Account.code); }',
                         repos='repository account where (code == account.code) using records findAccount;',
                         plays='play Origin by bk.Account { code = code; cash = cash; }\nplay Dest by bk.Account { code = code; cash = cash; }\n'
                               'play Bank by bk.Account { code = code; cash = cash; }')
SHARED_ENV_SPP = ('Entity Account { String code; quantum long cash; }\nRole Origin short origin;   Role Dest short dest;\ntake Account as Origin;     take Account as Dest;\n'
                  'Contract Transfer short transfer { long amount; }\nquantum update move(Origin, Dest, Transfer) { origin.cash -> dest.cash : transfer.amount; }\n'
                  'Scenario host(Origin, Dest, Transfer) { transaction { move bounds { origin.cash: [0, null]; }; } }\n')
SHARED_ENV_APP = ('application bkApp { environment develop { deploy bk; transactions { mode: LOCAL; resource: bankRes; } } }\n'
                  'tables entities { table ACCOUNT(Account) { primarykey(Account.code); } }\n'
                  'transactions { default at resource bankRes; }\n'
                  'scope { local { repository account where (code == account.code) using records findAccount; } }\n'
                  'quantumStore ledger { attribute Account.cash; }\n'
                  'play Origin by bk.Account { code = code; cash = cash; }\nplay Dest by bk.Account { code = code; cash = cash; }\n')
SERIAL_SPP = 'Contract CashMovement { String movementCode; String branch; Date businessDate; String serialNumber; decimal(19,2) amount; }\n'
LOAN_SPP = ('Contract Receipt short receipt { String accountNumber; decimal(15,2) amount; String text; }\n'
            'atomic calculate prepareReceipt(Receipt) { receipt.amount = receipt.amount.roundHalfUp(2); }\n'
            'Scenario issueLoan(Receipt) { prepareReceipt; }\n')

CONTEXTS.update({
    '14-take.md#7': {'domain': 'shop', 'siblings': ['14-take.md#8'], 'app': PLAYED_APP, 'phy': PLAYED_PHY},
    '14-take.md#8': {'domain': 'shop', 'siblings': ['14-take.md#7'], 'app': PLAYED_APP, 'phy': PLAYED_PHY},
    '19-transactions.md#2': {'spp': REFUND, 'app': REFUND_APP, 'phy': LEDGER_PHY},
    '20-quantum-execution.md#2': {'spp': FX, 'app': FX_APP, 'phy': LEDGER_PHY,
        'wrap': '{code}\nScenario host(CustomerUsd, BankUsd, BankEur, CustomerEur, Deal) { transaction { exchange bounds { customerUsd.balance: [0, null]; bankEur.balance: [0, null]; }; } }'},
    '20-quantum-execution.md#6': {'reject': 'QUANTUM_AMOUNT_READS_POSITION', 'spp': 'Entity Account { String code; quantum long a; quantum long b; quantum long c; }\nContract Req short req { long n; }\n',
        'app': ledger_app('table ACCOUNT(Account) { primarykey(Account.code); }', repos='repository account where (code == account.code) using records findAccount;'), 'phy': LEDGER_PHY,
        'wrap': 'quantum update split(Account, Req) {\n{code}\n}\nScenario host(Account, Req) { transaction { split bounds { account.a: [0, null]; }; } }',
        'rewrite': [('a ->', 'account.a ->'), ('-> b', '-> account.b'), ('-> c', '-> account.c'), (': a /', ': account.a /')]},
    '20-quantum-execution.md#7': {'spp': SWEEP, 'app': SWEEP_APP, 'phy': LEDGER_PHY,
        'wrap': '{code}\nScenario host(Wallet, Savings, Sweep) { transaction { sweepHalf bounds { wallet.cash: [0, null]; }; } }'},
    '20-quantum-execution.md#8': {'spp': FEE_PAY, 'app': FEE_PAY_APP, 'phy': LEDGER_PHY,
        'wrap': '{code}\nScenario host(Origin, Dest, Bank, Payment) { transaction { payWithFee bounds { origin.cash: [0, null]; }; } }'},
    '22-generation-and-runtime.md#1': {'spp': SHARED_ENV_SPP, 'app': SHARED_ENV_APP, 'siblings': ['22-generation-and-runtime.md#2'], 'environment': 'develop'},
    '22-generation-and-runtime.md#2': {'spp': SHARED_ENV_SPP, 'app': SHARED_ENV_APP, 'siblings': ['22-generation-and-runtime.md#1'], 'environment': 'develop'},
    '36-carddemo.md#1': {'spp': BILL_SPP},
    '23-separation-benefits.md#2': {'spp': SERIAL_SPP, 'siblings': ['23-separation-benefits.md#3']},
    '23-separation-benefits.md#3': {'spp': SERIAL_SPP, 'siblings': ['23-separation-benefits.md#2']},
    '27-operations-and-evolution.md#2': {'spp': LOAN_SPP, 'phy': 'phy { i18n { resources: "."; } }\n',
        'extra': {'zh-CN.properties': 'LOAN_ISSUED=贷款 {account} 已发放 {amount} 元\n'}},
})

# Exchange patterns (chapter 20) and the staged-modelling example (chapter 28)
PATTERN_SPP = ('Entity Party { String code; quantum long wallet; quantum long cash; quantum long units; quantum long available; quantum long held; quantum long settled; }\n'
               'Role Buyer short buyer;   Role Merchant short merchant;   Role Seller short seller;   Role Card short card;\n'
               'take Party as Buyer;   take Party as Merchant;   take Party as Seller;   take Party as Card;\n'
               'Contract Payment short payment { long amount; }\n'
               'Contract Fill short fill { long cashAmount; long unitAmount; }\n'
               'Contract Authorization short authorization { long amount; }\n'
               'Contract Posting short posting { long actualAmount; long releasedAmount; }\n')
PATTERN_APP = ledger_app('table PARTY(Party) { primarykey(Party.code); }',
                         repos='repository party where (code == party.code) using records findParty;',
                         plays=''.join(f'play {r} by bk.Party {{ code = code; wallet = wallet; cash = cash; units = units; available = available; held = held; settled = settled; }}\n'
                                       for r in ('Buyer', 'Merchant', 'Seller', 'Card')))
WALLET_APP = ledger_app('table WALLET(Wallet) { primarykey(Wallet.code); } table FUNDING(Funding) { primarykey(Funding.code); }',
                        repos='repository wallet where (code == wallet.code) using records findWallet;\n        repository funding where (code == funding.code) using records findFunding;',
                        plays='play WalletRole by bk.Wallet { code = code; balance = balance; }\nplay FundingRole by bk.Funding { code = code; cash = cash; }')
CONTEXTS.update({
    '20-quantum-execution.md#3': {'spp': PATTERN_SPP, 'app': PATTERN_APP, 'phy': LEDGER_PHY,
        'wrap': '{code}\nScenario host(Buyer, Merchant, Payment) { transaction { payOrderFunds bounds { buyer.wallet: [0, null]; }; } }'},
    '20-quantum-execution.md#4': {'spp': PATTERN_SPP, 'app': PATTERN_APP, 'phy': LEDGER_PHY,
        'wrap': '{code}\nScenario host(Buyer, Seller, Fill) { transaction { settleFill bounds { buyer.cash: [0, null]; seller.units: [0, null]; }; } }'},
    '20-quantum-execution.md#5': {'spp': PATTERN_SPP, 'app': PATTERN_APP, 'phy': LEDGER_PHY,
        'wrap': '{code}\nScenario host(Card, Merchant, Authorization, Posting) { transaction { authorize bounds { card.available: [0, null]; }; capture bounds { card.held: [0, null]; }; } }'},
    '28-petstore-modeling.md#5': {'siblings': ['28-petstore-modeling.md#6'], 'app': WALLET_APP, 'phy': LEDGER_PHY},
    '28-petstore-modeling.md#6': {'siblings': ['28-petstore-modeling.md#5'], 'app': WALLET_APP, 'phy': LEDGER_PHY},
})
