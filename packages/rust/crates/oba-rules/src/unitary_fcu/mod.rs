mod owner;
pub use owner::{evaluate_owned_result, view_error, FcuResultOwner};
mod admit;
mod bank;
mod json;
mod kernel;
mod output;
mod projection;
mod schema_order;
use serde_json::Value;
fn evaluate_typed_candidate(id: &str, raw: &str) -> Result<output::Output, Value> {
    let k = match id {
        "g36.fcu.fc01" => 1,
        "g36.fcu.fc02" => 2,
        "g36.fcu.fc03" => 3,
        "g36.fcu.fc04" => 4,
        "g36.fcu.fc05" => 5,
        _ => {
            return Err(admit::err(
                None,
                "unknown_rule",
                "/ruleId",
                "Unknown FCU rule.",
            ))
        }
    };
    admit::admit(id, k, raw).map(|r| kernel::run(id, k, r))
}
fn evaluate_candidate(id: &str, raw: &str) -> Value {
    match evaluate_typed_candidate(id, raw) {
        Ok(output) => serde_json::to_value(output).expect("native complete output"),
        Err(error) => error,
    }
}

#[cfg(test)]
mod tests;
/// Fixed admitted wire transport; no additional card profile field is inferred.
pub const TRANSPORT_ID: &str = admit::T;
/// Exact native implementation declaration. This does not promote catalog capability.
pub const IMPLEMENTATION_PATH: &str = "packages/rust/crates/oba-rules/src/unitary_fcu/mod.rs";
fn known(id: &str) -> bool {
    matches!(
        id,
        "g36.fcu.fc01" | "g36.fcu.fc02" | "g36.fcu.fc03" | "g36.fcu.fc04" | "g36.fcu.fc05"
    )
}
/// Availability and exact card binding precede all caller payload access.
pub fn ensure_available(id: &str) -> Result<(), Value> {
    if !known(id) {
        return Err(admit::err(
            None,
            "unknown_rule",
            "/ruleId",
            "Unknown FCU rule.",
        ));
    }
    if let Err(message) = crate::require_native(id) {
        return Err(if message.starts_with("Unknown rule:") {
            admit::err(None, "unknown_rule", "/ruleId", "Unknown FCU rule.")
        } else {
            admit::err(
                Some(id),
                "not_implemented",
                "/ruleId",
                "Native FCU implementation is unavailable.",
            )
        });
    }
    validate_binding(id, crate::catalog_card(id).expect("availability checked"))
}
fn validate_binding(id: &str, card: &Value) -> Result<(), Value> {
    let k = match id {
        "g36.fcu.fc01" => 1,
        "g36.fcu.fc02" => 2,
        "g36.fcu.fc03" => 3,
        "g36.fcu.fc04" => 4,
        "g36.fcu.fc05" => 5,
        _ => {
            return Err(admit::err(
                None,
                "unknown_rule",
                "/ruleId",
                "Unknown FCU rule.",
            ))
        }
    };
    let b = &card["pipeline"]["unitary"];
    if card["id"] != id
        || card["family"] != "g36.fcu"
        || b["family"] != "fcu"
        || b["condition"] != k
        || b["policyId"] != admit::P
        || b["classifierId"] != "oba-g36-fcu-state-v1"
        || card["implementations"]["rust"]["path"] != IMPLEMENTATION_PATH
    {
        return Err(admit::err(
            Some(id),
            "invalid_configuration",
            "/card",
            "Native card binding is inconsistent.",
        ));
    }
    Ok(())
}
/// Raw strict-JSON native FCU API; unavailable catalog cards refuse before decode.
pub fn evaluate_request(id: &str, raw: &str) -> Value {
    match ensure_available(id) {
        Ok(()) => evaluate_candidate(id, raw),
        Err(e) => e,
    }
}
/// Typed canonical, legacy and streaming APIs cannot substitute a different classifier.
pub fn reject_generic(id: &str) -> Result<(), String> {
    if known(id) {
        crate::require_native(id)?;
        ensure_available(id).map_err(|e| e.to_string())?;
        return Err("batch_only: use unitary_fcu::evaluate_request with raw JSON".into());
    }
    Ok(())
}
#[cfg(test)]
mod gate_tests {
    use super::*;
    use serde_json::json;
    #[test]
    fn real_catalog_refuses_poison() {
        for i in 1..=5 {
            let id = format!("g36.fcu.fc{i:02}");
            assert_eq!(
                evaluate_request(&id, "{poison")["error"]["code"],
                "not_implemented"
            );
            assert!(reject_generic(&id).is_err());
            assert!(crate::RuleState::new(&id, &crate::Params::new()).is_err());
        }
        assert_eq!(
            evaluate_request("missing.fcu", "{poison")["error"]["code"],
            "unknown_rule"
        );
    }
    #[test]
    fn exact_card_binding() {
        let mut c = crate::describe("g36.fcu.fc01").unwrap();
        assert!(validate_binding("g36.fcu.fc01", &c).is_err());
        c["implementations"]["rust"]["path"] = json!(IMPLEMENTATION_PATH);
        assert!(validate_binding("g36.fcu.fc01", &c).is_ok());
        c["pipeline"]["unitary"]["condition"] = json!(2);
        assert!(validate_binding("g36.fcu.fc01", &c).is_err());
    }
}
