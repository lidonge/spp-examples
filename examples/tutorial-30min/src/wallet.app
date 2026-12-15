domain walletledger;

application walletTutorial {
    environment develop {
        deploy walletledger;
        transactions {
            mode: LOCAL;
            resource: walletResource;
        }
    }
}

play Sender by walletledger.Wallet {
    walletCode = walletCode;
    balance = balance;
}

play Recipient by walletledger.Wallet {
    walletCode = walletCode;
    balance = balance;
}

tables entities {
    table WALLET(Wallet) {
        primarykey(Wallet.walletCode);
    }
}

transactions {
    default at resource walletResource;
}

scope {
    local {
        repository walletArray where (walletCode == balanceRequest.walletCode) using records queryBalances;
    }
}
