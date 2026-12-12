// Oracle driver: calls the ORIGINAL pure functions of the pinned hyperswitch crates (common_enums, common_utils) over jsonl cases (stdin -> stdout).
// Every line: {"id":..,"op":..,...}; the answer is {"id":..,...fields}.
// Ops: currencies, currency, base_unit, base_unit_zdc, major_string, minor_from_major, percentage, surcharge, attempt_facts, intent_facts, pm_transition, payout_facts, action_gate.
// "exact" fields are computed here with integer arithmetic (no floating point). Where the original (floating point) differs from them, float_artefact=true; the S++ expectation is "exact" (departure D1, README).
use common_enums::{AttemptStatus, Currency, IntentStatus, PaymentMethodStatus, PayoutStatus, RelayStatus};
use common_utils::types::{AmountConvertor, MinorUnit, Percentage, StringMajorUnit, StringMajorUnitForCore};
use serde_json::{json, Value};
use std::io::{BufRead, Write};
use strum::IntoEnumIterator;

fn cur(v: &Value) -> Currency { serde_json::from_value(v.clone()).expect("currency") }
fn snake<T: serde::Serialize>(t: &T) -> Value { serde_json::to_value(t).unwrap() }
fn err_kind<E: std::fmt::Debug + Send + Sync + 'static>(e: &error_stack::Report<E>) -> String {
    let s = format!("{:?}", e.current_context());
    s.split(|c: char| c == ' ' || c == '{' || c == '(').next().unwrap().to_string()
}

fn digits(c: Currency) -> u32 { if c.is_zero_decimal_currency() { 0 } else if c.is_three_decimal_currency() { 3 } else { 2 } }

// exact decimal text of amount / 10^d, plain digits, no float
fn exact_major(amount: i64, d: u32) -> String {
    if d == 0 { return amount.to_string(); }
    let neg = amount < 0; let a = (amount as i128).abs(); let p = 10i128.pow(d);
    format!("{}{}.{:0w$}", if neg { "-" } else { "" }, a / p, a % p, w = d as usize)
}
// amount (u32 range) / 10^d rounded half up to 2 decimals, as text with exactly 2 decimals
fn exact_two(a: i64, d: u32) -> String {
    let a = a as i128;
    let h = if d == 3 { (a + 5) / 10 } else if d == 0 { a * 100 } else { a };
    format!("{}.{:02}", h / 100, h % 100)
}

// plain decimal "d+(.d*)?" -> hundredths of a percent, exactly (None when not plain or more than 2 significant decimals)
fn pct_hundredths(s: &str) -> Option<i128> {
    let (i, f) = match s.split_once('.') { Some((i, f)) => (i, f), None => (s, "") };
    if i.is_empty() || !i.chars().all(|c| c.is_ascii_digit()) || !f.chars().all(|c| c.is_ascii_digit()) { return None; }
    let f = f.trim_end_matches('0'); if f.len() > 2 { return None; }
    Some(i.parse::<i128>().ok()? * 100 + format!("{:0<2}", f).parse::<i128>().unwrap())
}
fn ceil_div(a: i128, b: i128) -> i128 { let q = a.div_euclid(b); if a.rem_euclid(b) == 0 { q } else { q + 1 } }

// Status lists copied VERBATIM from router/src/core/payments/operations/*.rs (the router crate is not built here); the check itself is
// router/src/core/payments/helpers.rs validate_payment_status_against_(not_)allowed_statuses (message text included).
fn gate(action: &str, st: IntentStatus, processing_void: bool) -> Option<String> {
    use IntentStatus::*;
    let (allowed, list): (bool, Vec<IntentStatus>) = match action {
        "confirm" => (false, vec![Cancelled, Succeeded, Processing, RequiresCapture, RequiresMerchantAction, Review]),
        "confirm_customer" => (false, vec![Cancelled, Succeeded, Processing, RequiresCapture, RequiresMerchantAction, RequiresCustomerAction, Review]),
        "cancel" => { let mut v = vec![Failed, Succeeded, Cancelled, RequiresMerchantAction, Review]; if !processing_void { v.push(Processing); } (false, v) }
        "reject" => (false, vec![Cancelled, Failed, Succeeded, Processing, Review]),
        "approve" => (false, vec![Failed, Succeeded, Review]),
        "cancel_post_capture" => (true, vec![Succeeded, PartiallyCaptured]),
        "extend authorization" => (true, vec![RequiresCapture, PartiallyAuthorizedAndRequiresCapture]),
        "increment authorization" => (true, vec![RequiresCapture]),
        "update_metadata" => (true, vec![Succeeded, Failed, PartiallyCaptured, PartiallyCapturedAndCapturable, RequiresCapture]),
        "update" => (true, vec![RequiresPaymentMethod, RequiresConfirmation, RequiresCustomerAction]),
        "recurrence" => (true, vec![RequiresCustomerAction]),
        _ => panic!("action"),
    };
    let bad = if allowed { !list.contains(&st) } else { list.contains(&st) };
    let name = if action == "confirm_customer" { "confirm" } else { action };
    if bad { Some(format!("You cannot {name} this payment because it has status {st}")) } else { None }
}

fn main() {
    let out = std::io::stdout(); let mut out = std::io::BufWriter::new(out.lock());
    for line in std::io::stdin().lock().lines() {
        let line = line.unwrap(); if line.trim().is_empty() { continue; }
        let c: Value = serde_json::from_str(&line).unwrap();
        let id = c["id"].clone(); let op = c["op"].as_str().unwrap();
        let r: Value = match op {
            "currencies" => json!({"list": Currency::iter().map(|x| snake(&x)).collect::<Vec<_>>()}),
            "currency" => { let x = cur(&c["currency"]); json!({"zero": x.is_zero_decimal_currency(), "three": x.is_three_decimal_currency(), "four": x.is_four_decimal_currency()}) }
            "base_unit" | "base_unit_zdc" => {
                let x = cur(&c["currency"]); let a = c["amount"].as_i64().unwrap();
                let o = if op == "base_unit" { x.to_currency_base_unit(a) } else { x.to_currency_base_unit_with_zero_decimal_check(a) };
                match o {
                    Ok(s) => {
                        let e = if op == "base_unit_zdc" && x.is_zero_decimal_currency() { a.to_string() } else { exact_two(a, digits(x)) };
                        json!({"ok": true, "value": s, "exact": e, "float_artefact": s != e})
                    }
                    Err(_) => json!({"ok": false, "error": "TryFromIntError"}),
                }
            }
            "major_string" => {
                let x = cur(&c["currency"]); let a = c["amount"].as_i64().unwrap();
                match StringMajorUnitForCore.convert(MinorUnit::new(a), x) {
                    Ok(s) => { let v = s.get_amount_as_string(); let e = exact_major(a, digits(x)); json!({"ok": true, "value": v, "exact": e, "float_artefact": v != e}) }
                    Err(e) => json!({"ok": false, "error": err_kind(&e)}),
                }
            }
            "minor_from_major" => {
                let x = cur(&c["currency"]); let s = c["major"].as_str().unwrap();
                let m: StringMajorUnit = serde_json::from_value(json!(s)).unwrap();
                match StringMajorUnitForCore.convert_back(m, x) { Ok(v) => json!({"ok": true, "value": v.get_amount_as_i64()}), Err(e) => json!({"ok": false, "error": err_kind(&e)}) }
            }
            "percentage" => {
                let s = c["pct"].as_str().unwrap().to_string();
                match Percentage::<2>::from_string(s) { Ok(_) => json!({"valid": true}), Err(_) => json!({"valid": false}) }
            }
            "surcharge" => {
                // Percentage::from_string + apply_and_ceil_result (original); exact = ceil(amount * pct / 100) in integer arithmetic
                let s = c["pct"].as_str().unwrap().to_string(); let a = c["amount"].as_i64().unwrap();
                match Percentage::<2>::from_string(s.clone()) {
                    Err(_) => json!({"valid": false}),
                    Ok(p) => match p.apply_and_ceil_result(MinorUnit::new(a)) {
                        Ok(v) => {
                            let h = pct_hundredths(&s).expect("plain pct"); let e = ceil_div(a as i128 * h, 10000) as i64; let o = v.get_amount_as_i64();
                            json!({"valid": true, "ok": true, "value": o, "exact": e, "float_artefact": o != e})
                        }
                        Err(_) => json!({"valid": true, "ok": false, "error": "UnableToApplyPercentage"}),
                    },
                }
            }
            "surcharge_details" => {
                // glue of router/src/core/payment_methods/surcharge_decision_configs.rs get_surcharge_details_from_surcharge_output (v1) and hyperswitch_domain_models NetAmount
                // (get_total_amount / set_surcharge_details / get_additional_amount), copied verbatim over the ORIGINAL MinorUnit and Percentage.
                // Other crates are not built; the arithmetic is the original's.
                let g = |k: &str| MinorUnit::new(c[k].as_i64().unwrap_or(0));
                let (order, shipping, otax, psur, ptax, inter, offer) = (g("order"), g("shipping"), g("order_tax"), g("prev_surcharge"), g("prev_tax_on_surcharge"), g("installment_interest"), g("offer"));
                let total = |sur: MinorUnit, tax: MinorUnit| order + shipping + otax + sur + tax + inter - offer;
                let base = total(psur, ptax);
                let mk = |k: &str| -> Result<Option<Percentage<2>>, ()> { match c[k].as_str() { None => Ok(None), Some(s) => Percentage::<2>::from_string(s.to_string()).map(Some).map_err(|_| ()) } };
                let rate = mk("rate"); let taxp = mk("tax_pct");
                if rate.is_err() || taxp.is_err() { json!({"valid": false}) } else {
                    let (rate, taxp) = (rate.unwrap(), taxp.unwrap());
                    let surcharge_amount: Result<MinorUnit, ()> = match &rate {
                        None => Ok(g("fixed")),
                        Some(p) => p.apply_and_ceil_result(base).map_err(|_| ()),
                    };
                    let res = surcharge_amount.and_then(|sa| {
                        let tax = taxp.as_ref().map(|t| t.apply_and_ceil_result(sa).map_err(|_| ())).transpose()?.unwrap_or_default();
                        Ok((sa, tax))
                    });
                    // exact path (integer arithmetic) for the float artefact flag
                    let hp = |k: &str| c[k].as_str().map(|s| pct_hundredths(s).expect("plain pct"));
                    let (hr, ht) = (hp("rate"), hp("tax_pct"));
                    let ex = |b: i64, h: i128| -> Option<i64> { if b > i64::MAX / 10000 { None } else { Some(ceil_div(b as i128 * h, 10000) as i64) } };
                    let exs: Option<(i64, i64)> = (|| { let sa = match hr { None => c["fixed"].as_i64().unwrap_or(0), Some(h) => ex(base.get_amount_as_i64(), h)? };
                        let t = match ht { None => 0, Some(h) => ex(sa, h)? }; Some((sa, t)) })();
                    match res {
                        Ok((sa, tax)) => {
                            let (o_s, o_t) = (sa.get_amount_as_i64(), tax.get_amount_as_i64());
                            let (e_s, e_t) = exs.expect("exact path fails where original succeeds");
                            let new_total = total(sa, tax); let ne = order.get_amount_as_i64() + shipping.get_amount_as_i64() + otax.get_amount_as_i64() + e_s + e_t + inter.get_amount_as_i64() - offer.get_amount_as_i64();
                            json!({"valid": true, "ok": true, "base": base.get_amount_as_i64(), "surcharge": o_s, "tax_on_surcharge": o_t, "total_surcharge": (sa + tax).get_amount_as_i64(),
                                   "net_total": new_total.get_amount_as_i64(), "additional": (new_total - order).get_amount_as_i64(),
                                   "exact_surcharge": e_s, "exact_tax_on_surcharge": e_t, "exact_total_surcharge": e_s + e_t, "exact_net_total": ne, "exact_additional": ne - order.get_amount_as_i64(),
                                   "float_artefact": (o_s, o_t) != (e_s, e_t)})
                        }
                        Err(_) => { assert!(exs.is_none(), "original fails where exact path succeeds"); json!({"valid": true, "ok": false, "error": "UnableToApplyPercentage"}) }
                    }
                }
            }
            "attempt_facts" => {
                let st: AttemptStatus = serde_json::from_value(c["status"].clone()).unwrap();
                json!({"intent": snake(&IntentStatus::from(st)), "terminal": st.is_terminal_status(), "terminal_failure": st.is_payment_terminal_failure(), "success": st.is_success(),
                       "auth_success": st.is_authorization_success(), "update_pm": st.should_update_payment_method(), "pm_status": snake(&PaymentMethodStatus::from(st)), "relay_void": snake(&RelayStatus::get_void_status(st))})
            }
            "intent_facts" => {
                let st: IntentStatus = serde_json::from_value(c["status"].clone()).unwrap();
                json!({"terminal": st.is_in_terminal_state(), "manual_retry": st.is_eligible_for_manual_retry(), "force_sync": st.should_force_sync_with_connector()})
            }
            "pm_transition" => {
                let a: PaymentMethodStatus = serde_json::from_value(c["from"].clone()).unwrap(); let b: PaymentMethodStatus = serde_json::from_value(c["to"].clone()).unwrap();
                json!({"allowed": a.can_transition_to(b)})
            }
            "payout_facts" => {
                let st: PayoutStatus = serde_json::from_value(c["status"].clone()).unwrap();
                json!({"failure": st.is_payout_failure(), "terminal": st.is_terminal_status(), "non_terminal": st.is_non_terminal_status()})
            }
            "action_gate" => {
                let st: IntentStatus = serde_json::from_value(c["status"].clone()).unwrap();
                match gate(c["action"].as_str().unwrap(), st, c["processing_void"].as_bool().unwrap_or(false)) {
                    None => json!({"allowed": true}),
                    Some(m) => json!({"allowed": false, "code": "PreconditionFailed", "message": m}),
                }
            }
            _ => panic!("op {op}"),
        };
        let mut o = r.as_object().unwrap().clone(); o.insert("id".into(), id);
        writeln!(out, "{}", Value::Object(o)).unwrap();
    }
}
