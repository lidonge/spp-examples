#!/usr/bin/env bash
# Pin asc-lab/micronaut-microservices-poc and copy the compared domain classes into .scratch/src.
set -euo pipefail
cd "$(dirname "$0")/.."
commit=9871a2e482f6ff8a358b8f3c6caa460374e76c36
up=.scratch/upstream
if [ ! -d "$up/.git" ]; then
    mkdir -p "$up" && git -C "$up" init -q
    git -C "$up" remote add origin https://github.com/asc-lab/micronaut-microservices-poc
fi
git -C "$up" fetch -q --depth 1 origin "$commit"
git -C "$up" checkout -q FETCH_HEAD
grep -q "Apache License" "$up/LICENSE"
cmp oracle/UPSTREAM-LICENSE "$up/LICENSE"
P=pl/altkom/asc/lab/micronaut/poc
src=.scratch/src
rm -rf "$src" && mkdir -p "$src"
copy() { mkdir -p "$src/$(dirname "$2")" && cp "$up/$1/src/main/java/$2" "$src/$2"; }
for f in Tariff Calculation Cover BasePremiumCalculationRule BasePremiumCalculationRuleList DiscountMarkupRule DiscountMarkupRuleList PercentMarkupRule; do
    copy pricing-service $P/pricing/domain/$f.java; done
copy pricing-service $P/pricing/init/DemoTariffsFactory.java
for f in Policy PolicyVersion PolicyVersionCollection Cover CoverCollection Offer OfferStatus Person AgentRef; do
    copy policy-service $P/policy/domain/$f.java; done
copy policy-service $P/policy/domain/vo/DateRange.java
copy policy-service $P/policy/shared/exceptions/BusinessException.java
for f in PolicyAccount AccountingEntry ExpectedPayment InPayment OutPayment; do
    copy payment-service $P/payment/domain/$f.java; done
cp oracle/*.java "$src/" 2>/dev/null || true
mkdir -p "$src/$P/pricing/init" "$src/$P/policy/domain" "$src/$P/payment/domain"
mv "$src/PricingOracle.java" "$src/$P/pricing/init/"; mv "$src/PolicyOracle.java" "$src/$P/policy/domain/"; mv "$src/PaymentOracle.java" "$src/$P/payment/domain/"
