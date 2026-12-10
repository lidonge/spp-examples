#!/usr/bin/env python3
"""Writes parts/decls.spp (interface: enums, roles) and parts/checks.spp. Currency items come from cases/currencies.json (oracle list)."""
import json, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root); os.makedirs("parts", exist_ok=True)
cur = json.load(open("cases/currencies.json"))
def en(name, items): return "Enum %s { %s }\n" % (name, ", ".join(items))
def up(s): return s.upper()
ATT = "started authentication_failed router_declined authentication_pending authentication_successful authorized authorization_failed charged authorizing cod_initiated voided voided_post_charge void_initiated capture_initiated capture_failed void_failed auto_refunded partial_charged partially_authorized partial_charged_and_chargeable unresolved pending failure payment_method_awaited confirmation_awaited device_data_collection_pending integrity_failure expired capture_review".split()
INT = "succeeded failed cancelled cancelled_post_capture processing requires_customer_action requires_merchant_action requires_payment_method requires_confirmation requires_capture partially_captured partially_captured_and_capturable partially_authorized_and_requires_capture partially_captured_and_processing conflicted expired review".split()
PMS = "active inactive processing awaiting_data new redacted".split()
POS = "success failed cancelled initiated expired reversed pending ineligible requires_creation requires_confirmation requires_payout_method_data requires_fulfillment requires_review requires_vendor_account_creation not_permitted".split()
REL = "created pending success failure".split()
ACT = "confirm confirm_customer cancel reject approve cancel_post_capture extend_authorization increment_authorization update_metadata update recurrence".split()
d = "domain payments;\n\n"
d += "// ISO 4217 currency of the payment amount (hyperswitch common_enums::Currency)\n" + en("Currency", [up(c) for c in cur])
d += "// the status of a payment attempt, of the payment intent, of a stored payment method, of a payout, of a relay\n"
d += en("AttemptStatus", [up(c) for c in ATT]) + en("IntentStatus", [up(c) for c in INT]) + en("PaymentMethodStatus", [up(c) for c in PMS]) + en("PayoutStatus", [up(c) for c in POS]) + en("RelayStatus", [up(c) for c in REL])
d += "// the payment operations whose precondition checks the intent status (confirm_customer = confirm from a customer facing call, which also refuses REQUIRES_CUSTOMER_ACTION)\n" + en("PaymentAction", [up(c) for c in ACT])
d += "Enum RejectionCode { AMOUNT_NOT_U32, DECIMAL_TO_I64_FAILED, INVALID_PERCENTAGE, UNABLE_TO_APPLY_PERCENTAGE, PRECONDITION_FAILED }\n\n"
d += """const int I64_DIGITS_MAX = 0;

// An amount in minor units (i64 in the original) and the same amount in the major unit of its currency. digits is the exponent of the currency (0, 2 or 3), scale the number of decimals the
// connector text shows; the text itself is APP display. zeroCheck selects to_currency_base_unit_with_zero_decimal_check (no decimals for a zero decimal currency).
Role Money {
    Currency currency;
    boolean zeroCheck;
    int digits;
    int scale;
    BigDecimal(40,0,DOWN) minor;
    BigDecimal(70,28,DOWN) major;
}

// A percentage with at most two significant decimals (Percentage<2>) applied to an amount. fractionDigits = decimals of the text after trailing zeros are dropped (APP normalisation of the text).
Role Pct {
    BigDecimal(12,6,DOWN) percentage;
    int fractionDigits;
    BigDecimal(40,0,DOWN) base;
    BigDecimal(40,0,DOWN) amount;
}

// the surcharge decided for a payment: a fixed amount or a rate, and an optional rate for the tax on the surcharge
Role Surcharge {
    boolean isRate;
    BigDecimal(40,0,DOWN) fixedAmount;
    BigDecimal(12,6,DOWN) ratePercentage;
    int rateFractionDigits;
    boolean hasTax;
    BigDecimal(12,6,DOWN) taxPercentage;
    int taxFractionDigits;
}

// the amounts of a payment attempt (NetAmount) before the surcharge decision (previous surcharge and its tax may already be on it) and the outcome of the decision
Role Charge {
    BigDecimal(40,0,DOWN) order;
    BigDecimal(40,0,DOWN) shipping;
    BigDecimal(40,0,DOWN) orderTax;
    BigDecimal(40,0,DOWN) prevSurcharge;
    BigDecimal(40,0,DOWN) prevTaxOnSurcharge;
    BigDecimal(40,0,DOWN) interest;
    BigDecimal(40,0,DOWN) offer;
    BigDecimal(40,0,DOWN) base;
    BigDecimal(40,0,DOWN) surcharge;
    BigDecimal(40,0,DOWN) taxOnSurcharge;
    BigDecimal(40,0,DOWN) totalSurcharge;
    BigDecimal(40,0,DOWN) netTotal;
    BigDecimal(40,0,DOWN) additional;
}

// facts derived from the status of a payment attempt
Role AttemptState {
    AttemptStatus status;
    IntentStatus intent;
    boolean terminal;
    boolean terminalFailure;
    boolean success;
    boolean authorizationSuccess;
    boolean updatePaymentMethod;
    PaymentMethodStatus paymentMethod;
    RelayStatus relayVoid;
}

Role IntentState {
    IntentStatus status;
    boolean terminal;
    boolean manualRetry;
    boolean forceSync;
}

Role PaymentMethodMove {
    PaymentMethodStatus fromStatus;
    PaymentMethodStatus toStatus;
    boolean allowed;
}

Role PayoutState {
    PayoutStatus status;
    boolean failure;
    boolean terminal;
    boolean nonTerminal;
}

// an operation on a payment and the status of its intent; allowed is the outcome of the precondition (processingVoid: the connector supports voiding a processing payment)
Role PaymentGate {
    PaymentAction action;
    IntentStatus status;
    boolean processingVoid;
    boolean allowed;
}
"""
d = d.replace("const int I64_DIGITS_MAX = 0;\n\n", "const int TWO_DECIMALS = 2;\nconst int THREE_DECIMALS = 3;\nconst int UNITS_PER_100 = 100;\nconst int UNITS_PER_1000 = 1000;\nconst int PERCENT_MAX = 100;\nconst int PERCENT_DECIMALS = 2;\n\n")
open("parts/decls.spp", "w").write(d)
open("parts/checks.spp", "w").write("""// to_currency_base_unit: u32::try_from(amount) fails outside 0..=4294967295
atomic check checkU32Range(Money) {
    require(Money.minor >= 0 && Money.minor <= 4294967295, RejectionCode.AMOUNT_NOT_U32);
}

// Decimal::to_i64 fails when the converted amount does not fit an i64
atomic check checkI64Range(Money) {
    require(Money.minor >= -9223372036854775808 && Money.minor <= 9223372036854775807, RejectionCode.DECIMAL_TO_I64_FAILED);
}

// Percentage::from_string: 0..=100 and at most 2 significant decimals
atomic check checkPercentage(Pct) {
    require(Pct.percentage >= 0 && Pct.percentage <= PERCENT_MAX && Pct.fractionDigits <= PERCENT_DECIMALS, RejectionCode.INVALID_PERCENTAGE);
}

// the same check for the rate and the tax rate of a surcharge (the tax rate only when there is one)
atomic check checkSurchargeRates(Surcharge) {
    require(!Surcharge.isRate || (Surcharge.ratePercentage >= 0 && Surcharge.ratePercentage <= PERCENT_MAX && Surcharge.rateFractionDigits <= PERCENT_DECIMALS), RejectionCode.INVALID_PERCENTAGE);
    require(!Surcharge.hasTax || (Surcharge.taxPercentage >= 0 && Surcharge.taxPercentage <= PERCENT_MAX && Surcharge.taxFractionDigits <= PERCENT_DECIMALS), RejectionCode.INVALID_PERCENTAGE);
}

// apply_and_ceil_result refuses amounts above i64::MAX / 10000
atomic check checkApplicable(Pct) {
    require(Pct.base <= 922337203685477, RejectionCode.UNABLE_TO_APPLY_PERCENTAGE);
}

// validate_payment_status_against_(not_)allowed_statuses
atomic check checkGate(PaymentGate) {
    require(PaymentGate.allowed, RejectionCode.PRECONDITION_FAILED);
}
""")
open("parts/scenarios.spp", "w").write("""readonly Scenario serial currencyExponent(Money) {
    currencyDigits;
}

readonly Scenario serial majorString(Money) {
    currencyDigits;
    majorFromMinor;
}

readonly Scenario serial baseUnit(Money) {
    checkU32Range;
    currencyDigits;
    baseUnitFromMinor;
}

readonly Scenario serial minorFromMajor(Money) {
    currencyDigits;
    minorOfMajor;
    checkI64Range;
}

readonly Scenario serial percentageValid(Pct) {
    checkPercentage;
}

readonly Scenario serial applyPercentage(Pct) {
    checkPercentage;
    checkApplicable;
    ceilPercentage;
}

readonly Scenario serial surchargeDetails(Charge, Surcharge, Pct) {
    checkSurchargeRates;
    chargeBase;
    rateSurcharge;
    checkApplicable;
    taxOnSurcharge;
    checkApplicable;
    chargeTotals;
}

readonly Scenario serial attemptStatusFacts(AttemptState) {
    attemptIntent;
    attemptFlags;
    attemptSuccessFlags;
    attemptPaymentMethod;
    relayVoidStatus;
}

readonly Scenario serial intentStatusFacts(IntentState) {
    intentFlags;
}

readonly Scenario serial paymentMethodTransition(PaymentMethodMove) {
    pmCanTransition;
}

readonly Scenario serial payoutStatusFacts(PayoutState) {
    payoutFlags;
}

readonly Scenario serial gateAction(PaymentGate) {
    gateDenyList;
    gateAllowList;
    checkGate;
}
""")
open("parts/payments.app", "w").write("domain payments;\n\napplication paymentsApp {\n    environment testing {\n        deploy payments;\n    }\n}\n")
