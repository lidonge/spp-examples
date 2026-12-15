AWS CardDemo is a sample credit-card servicing system. Its online flows let an operator look up accounts and cards, change card details, record transactions and pay a balance. The browser runs the converted S++ flows against sample data for your session.

[Open CardDemo](/demo/carddemo/) · [CardDemo source](https://github.com/lidonge/spp-examples/tree/main/demos/carddemo)

## Try it in the browser

1. Open **Account view** and choose **View account** with the sample account ID. Read the current balance. In **S++ request / response**, inspect the data sent to and returned by the service.
2. Open **Card update** and choose **Load card**. Change the cardholder name using letters and spaces, then choose **Review change**. Choose **Confirm and save** and open **Database rows changed** to see the saved fields. Open **COBOL vs S++ source** to compare the two versions of the rule.
3. Open **Bill payment** for the same account. Choose **Submit** with **Confirm** blank to see the amount due. Enter `Y` and choose **Submit** again to apply the payment. Reopen **Account view** to see the balance after payment. **Reset my data** restores the sample data for your session.

## Require confirmation before posting a transaction

From `spp/COTRN02C.spp`, inside `validateTransactionAddFields`.

```spp
} else if (transactionAddFacts.confirmation == TransactionAddConfirmation.YES) {
    transactionAddPlan.outcome = TransactionAddOutcome.INSERT;
} else {
    transactionAddPlan.outcome = TransactionAddOutcome.CONFIRMATION_REQUIRED;
}
```

This branch runs after the preceding validation checks pass. An affirmative confirmation produces an insert decision. That decision records what the caller should do with the transaction.

## Check that the reviewed card is still current

From `spp/COCRDUPC.spp`, inside `checkLockedCardUpdate`.

```spp
if (cardMasterRow.cvv != cardUpdateImages.beforeCard.cvv
    || cardMasterRow.foldedName != cardUpdateImages.beforeCard.foldedName
    || cardMasterRow.expiryKey != cardUpdateImages.beforeCard.expiryKey
    || cardMasterRow.active != cardUpdateImages.beforeCard.active) {
    cardUpdateResult.state = CardUpdateState.DETAILS;
    cardUpdateResult.outcome = CardUpdateOutcome.STALE;
} else {
    cardUpdateResult.persist = true;
}
```

The scenario locks the stored card and compares its current fields with the original values seen during review. If a checked field has changed, the scenario returns a stale result and skips the write. This prevents an operator from silently overwriting a concurrent edit.

## Apply the bill payment

From `spp/COBIL00C.spp`.

```spp
quantum update applyBillPayment(BillPaymentAccount, BillPaymentLeg, BillPaymentPlan) {
    billPaymentAccount.balance -> billPaymentLeg.clearing : billPaymentPlan.amount;
}
```

The arrow moves the payment amount in cents from the account balance to clearing. It represents a debit and a corresponding credit in one operation. The payment scenario calls the update inside a transaction after the planning calculation authorizes the attempt.

## Parity evidence

The repository records **3,558 differential cases across 44 programs with 0 differences**. The harness compares outcomes from the original COBOL and generated S++ on synthetic inputs, including outputs and stored data where applicable. The native S++ suite separately records **4,404 passing tests**. [Download the per-program comparison and test counts](/data/verification/carddemo-programs.csv).
