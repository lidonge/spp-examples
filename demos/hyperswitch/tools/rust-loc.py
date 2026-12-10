#!/usr/bin/env python3
"""Rust lines of the translated scope: non-blank, non-comment lines of the listed functions/impls of the pinned checkout.
Usage: tools/rust-loc.py [HYPERSWITCH_SRC] (default .upstream/hyperswitch) -> evidence/loc-rust.txt"""
import re, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, ".upstream", "hyperswitch"), "crates") + os.sep
ITEMS = [  # file, regex of the header line (the item ends at the matching closing brace)
 ("common_enums/src/enums.rs", r"pub fn is_zero_decimal_currency"), ("common_enums/src/enums.rs", r"pub fn is_three_decimal_currency"),
 ("common_enums/src/enums.rs", r"pub fn to_currency_base_unit\("), ("common_enums/src/enums.rs", r"pub fn to_currency_base_unit_asf64"), ("common_enums/src/enums.rs", r"pub fn to_currency_base_unit_with_zero_decimal_check"),
 ("common_enums/src/enums.rs", r"pub fn is_terminal_status\(self\) -> bool \{\n        match self \{\n            Self::RouterDeclined"), ("common_enums/src/enums.rs", r"pub fn is_payment_terminal_failure"),
 ("common_enums/src/enums.rs", r"pub fn is_success\(self\)"), ("common_enums/src/enums.rs", r"pub fn is_authorization_success"), ("common_enums/src/enums.rs", r"pub fn should_update_payment_method"),
 ("common_enums/src/enums.rs", r"pub fn is_eligible_for_manual_retry"), ("common_enums/src/enums.rs", r"pub fn is_in_terminal_state"), ("common_enums/src/enums.rs", r"pub fn should_force_sync_with_connector"),
 ("common_enums/src/enums.rs", r"impl From<AttemptStatus> for PaymentMethodStatus"), ("common_enums/src/enums.rs", r"pub fn can_transition_to"),
 ("common_enums/src/enums.rs", r"pub fn is_payout_failure"), ("common_enums/src/enums.rs", r"pub fn is_non_terminal_status\(&self\) -> bool \{\n        !self"), ("common_enums/src/enums.rs", r"pub fn is_terminal_status\(&self\) -> bool \{\n        matches!\(\n            self,\n            Self::Success"),
 ("common_enums/src/enums.rs", r"pub fn get_void_status"), ("common_enums/src/transformers.rs", r"impl From<AttemptStatus> for IntentStatus"),
 ("common_utils/src/types.rs", r"pub fn from_string\(value: String\) -> CustomResult<Self, PercentageError>"), ("common_utils/src/types.rs", r"pub fn apply_and_ceil_result"),
 ("common_utils/src/types.rs", r"fn is_valid_string_value"), ("common_utils/src/types.rs", r"fn is_valid_float_string"), ("common_utils/src/types.rs", r"fn is_valid_range"), ("common_utils/src/types.rs", r"fn is_valid_precision_length"),
 ("common_utils/src/types.rs", r"fn to_major_unit_as_string"), ("common_utils/src/types.rs", r"pub fn to_major_unit_as_f64"), ("common_utils/src/types.rs", r"impl AmountConvertor for StringMajorUnitForCore"),
 ("common_utils/src/types.rs", r"fn to_minor_unit_as_i64\(\n        &self,\n        currency: enums::Currency,\n    \) -> Result<MinorUnit, error_stack::Report<ParsingError>> \{\n        let amount_decimal = Decimal::from_str\(&self.0\)"),
 ("hyperswitch_domain_models/src/payments/payment_attempt.rs", r"pub fn get_total_amount\(&self\) -> MinorUnit \{\n        self.order_amount"), ("hyperswitch_domain_models/src/payments/payment_attempt.rs", r"pub fn get_additional_amount\(&self\) -> MinorUnit \{\n        self.get_total_amount\(\) - self.get_order_amount"),
 ("hyperswitch_domain_models/src/payments/payment_attempt.rs", r"pub fn set_surcharge_details"),
 ("router/src/core/payment_methods/surcharge_decision_configs.rs", r"#\[cfg\(feature = \"v1\"\)\]\nfn get_surcharge_details_from_surcharge_output"),
 ("router/src/core/payments/helpers.rs", r"pub\(crate\) fn validate_payment_status_against_allowed_statuses"), ("router/src/core/payments/helpers.rs", r"pub\(crate\) fn validate_payment_status_against_not_allowed_statuses")]
tot = 0; out = []
for f, rx in ITEMS:
    s = open(R + f).read(); ms = list(re.finditer(rx, s))
    if not ms: print("NOT FOUND", f, rx); continue
    m = ms[0]
    j = s.index("{", m.start()); 
    d = 0; k = j
    while True:
        if s[k] == "{": d += 1
        elif s[k] == "}":
            d -= 1
            if d == 0: break
        k += 1
    body = s[m.start():k + 1]
    n = len([l for l in body.split("\n") if l.strip() and not l.strip().startswith("//")]); tot += n; out.append("%5d  %s  %s" % (n, f, rx.split("\\n")[0][:60]))
out.append("%5d  TOTAL Rust lines (non-blank, non-comment) of the translated functions" % tot)
os.makedirs(os.path.join(root, "evidence"), exist_ok=True); open(os.path.join(root, "evidence", "loc-rust.txt"), "w").write("\n".join(out) + "\n"); print("\n".join(out[-12:]))
