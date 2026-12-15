This teller demo opens accounts, posts cash deposits and reverses eligible deposits by their original receipts. A deposit can reduce outstanding interest and principal and add to the customer's interest-bearing balance. The receipt records how the cash was allocated.

## Run the cash deposit and reversal examples

Install the [S++ Community toolchain](https://github.com/lidonge/spp-basic) and run the acceptance tests from the examples repository root. One opens an account, posts cash and reverses the same day's deposit. The other verifies that a reversal preview leaves the persisted facts untouched.

```bash
mvn -pl :bank-deposit-demo -am test \
  -Dtest='BankDepositTransactionTest#zeroOpeningThenCashDepositAndSameDayReversal,BankDepositReversalPreviewTest#previewsCurrentFactsWithoutCommittingAndAllowsLaterReversal' \
  -Dsurefire.failIfNoSpecifiedTests=false
```

## Follow the browser controls

The [local web launcher](https://github.com/lidonge/spp-examples/blob/main/demos/bank-deposit/docs/running-demo.md) still references a server entry point removed from the current Community SDK. Use the acceptance tests above with the current SDK. In a running workbench, follow these steps.

1. In **Open account**, use **Open bank recipient accounts** if the demo database is new, then choose **Open customer and cash settlement accounts** with fresh account numbers. Keep the same account identifiers and business date throughout this exercise.
2. Choose **Cash deposit**, enter a positive **Deposit amount** in the selected currency and choose **Submit cash deposit**. Record the deposit receipt number. In **Accounting inquiry**, use **Look up deposit receipt** to inspect it.
3. Choose **Cash reversal** and enter the original receipt number. Select **Preview reversal without updates** to inspect the result. For an eligible deposit, select **Submit cash reversal** and confirm. Then use **Look up balances** or look up the new reversal receipt in **Accounting inquiry**.

## Apply the planned cash movements

[Deposit settlement](/sources/bank-deposit-demo/bankdeposit/deposit/bankdeposit-00-agreements.spp/#L118)

```spp
    if (cashDepositAgreement.interestBaseDelta >= 0) {
        cashSettlementAccount.balance -> depositAccount.interestBase : cashDepositAgreement.interestBaseDelta;
    } else {
        depositAccount.interestBase -> cashSettlementAccount.balance : -cashDepositAgreement.interestBaseDelta;
    }
    cashSettlementAccount.balance -> depositAccount.overdraftInterest : cashDepositAgreement.interestPaid;
    cashSettlementAccount.balance -> depositAccount.collectionInterest : cashDepositAgreement.collectionPaid;
    cashSettlementAccount.balance -> depositAccount.overdraftPrincipal : cashDepositAgreement.principalPaid;
```

The plan supplies a signed change to the interest-bearing balance and separate amounts for overdraft interest, collection interest and principal. The signs on the positions matter. The debt positions have a zero upper bound in the [deposit transaction](/sources/bank-deposit-demo/bankdeposit/deposit/bankdeposit-scene-depositCash.spp/#L90), so a payment reduces what is owed without pushing the position above zero.

## Validate the original receipt

[Original-movement checks](/sources/bank-deposit-demo/bankdeposit/reversal/bankdeposit-00-rules.spp/#L25)

```spp
    require(
        cashDepositAgreement.amount == cashDepositAgreement.interestBaseDelta
            + cashDepositAgreement.interestPaid
            + cashDepositAgreement.collectionPaid
            + cashDepositAgreement.principalPaid,
        RejectionCode.ORIGINAL_DEPOSIT_MOVEMENT_NOT_BALANCED
    );
    require(!cashDepositAgreement.reversed, RejectionCode.DEPOSIT_ALREADY_REVERSED);
    require(cashDepositAgreement.fee >= 0, RejectionCode.INVALID_ORIGINAL_DEPOSIT_FEE);
```

Before reversal, the recorded allocations must add up to the original amount. The original also has to be unreversed, and its fee must be nonnegative.

## Reverse the original movements

[Reversal settlement](/sources/bank-deposit-demo/bankdeposit/reversal/bankdeposit-00-rules.spp/#L116)

```spp
    if (cashDepositAgreement.interestBaseDelta >= 0) {
        depositAccount.interestBase -> cashSettlementAccount.balance : cashDepositAgreement.interestBaseDelta;
    } else {
        cashSettlementAccount.balance -> depositAccount.interestBase : -cashDepositAgreement.interestBaseDelta;
    }
    depositAccount.overdraftInterest -> cashSettlementAccount.balance : cashDepositAgreement.interestPaid;
    depositAccount.collectionInterest -> cashSettlementAccount.balance : cashDepositAgreement.collectionPaid;
    depositAccount.overdraftPrincipal -> cashSettlementAccount.balance : cashDepositAgreement.principalPaid;
```

These arrows run in the opposite directions. They use the amounts booked on the original agreement. That preserves the original allocation even if a new deposit today would be split differently.

## What the repository verifies

The [demo README](https://github.com/lidonge/spp-examples/tree/main/demos/bank-deposit) records **90 Java acceptance tests** that drive the generated services. The [validation guide](https://github.com/lidonge/spp-examples/blob/main/demos/bank-deposit/docs/validation-guide.md) describes the generated-service and runtime checks for this S++ example.
