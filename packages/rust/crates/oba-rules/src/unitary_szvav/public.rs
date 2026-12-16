//! Availability precedes payload access and private source resource loading.
use serde_json::{json, Value};
fn error(id: Option<&str>, code: &str, path: &str, message: &str) -> Value {
    json!({"transportId":"oba-unitary-szvav-json-v1", "policyId":"oba-g36-fcu-sz-60s-v1", "ruleId":id,"error":{"code":code,"path":path,"message":message}})
}
/// Fixed admitted wire transport; no additional card profile field is inferred.
pub const TRANSPORT_ID: &str = super::admission::TRANSPORT;
/// Exact native implementation declaration. This does not promote catalog capability.
pub const IMPLEMENTATION_PATH: &str = "packages/rust/crates/oba-rules/src/unitary_szvav/mod.rs";
fn known(id: &str) -> bool {
    (2..=15).any(|n| id == format!("g36.szvav.fc{n:02}"))
}
/// Availability and exact card binding precede all caller payload access.
pub fn ensure_available(id: &str) -> Result<(), Value> {
    if !known(id) {
        return Err(error(
            None,
            "unknown_rule",
            "/ruleId",
            "Unknown SZVAV rule.",
        ));
    }
    if let Err(message) = crate::require_native(id) {
        return Err(if message.starts_with("Unknown rule:") {
            error(None, "unknown_rule", "/ruleId", "Unknown SZVAV rule.")
        } else {
            error(
                Some(id),
                "not_implemented",
                "/ruleId",
                "Native SZVAV implementation is unavailable.",
            )
        });
    }
    validate_binding(id, crate::catalog_card(id).expect("availability checked"))
}
fn validate_binding(id: &str, card: &Value) -> Result<(), Value> {
    let k = id
        .strip_prefix("g36.szvav.fc")
        .and_then(|n| n.parse::<u64>().ok())
        .unwrap_or(0);
    let b = &card["pipeline"]["unitary"];
    if card["id"] != id
        || card["family"] != "g36.szvav"
        || b["family"] != "szvav"
        || b["condition"].as_u64() != Some(k)
        || b.as_object().map(|o| o.len()) != Some(4)
        || b["policyId"] != super::admission::POLICY
        || b["classifierId"] != "oba-g36-sz-common-oa-state-v1"
        || card["implementations"]["rust"]["path"] != IMPLEMENTATION_PATH
    {
        return Err(error(
            Some(id),
            "invalid_configuration",
            "/card",
            "Native card binding is inconsistent.",
        ));
    }
    Ok(())
}
/// Raw strict-JSON native SZVAV API; unavailable catalog cards refuse before decode.
pub fn evaluate_request(id: &str, raw: &str) -> Value {
    match ensure_available(id) {
        Ok(()) => super::evaluate_candidate(id, raw),
        Err(e) => e,
    }
}
/// Typed canonical, legacy and streaming APIs cannot substitute a different classifier.
pub fn reject_generic(id: &str) -> Result<(), String> {
    if known(id) {
        crate::require_native(id)?;
        ensure_available(id).map_err(|e| e.to_string())?;
        return Err("batch_only: use unitary_szvav::evaluate_request with raw JSON".into());
    }
    Ok(())
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn actual_catalog_refuses_all_payloads_and_generic_routes() {
        for n in 2..=15 {
            let id = format!("g36.szvav.fc{n:02}");
            assert_eq!(
                evaluate_request(&id, "{poison")["error"]["code"],
                "not_implemented"
            );
            assert!(reject_generic(&id).is_err());
            assert!(crate::RuleState::new(&id, &crate::Params::new()).is_err());
        }
    }
    #[test]
    fn exact_metadata_types_and_bindings() {
        for n in 2..=15 {
            let id = format!("g36.szvav.fc{n:02}");
            let mut card = crate::describe(&id).unwrap();
            card["implementations"]["rust"]["path"] = json!(IMPLEMENTATION_PATH);
            assert!(validate_binding(&id, &card).is_ok());
            for bad in [
                json!(true),
                json!(n as f64),
                json!(n.to_string()),
                Value::Null,
            ] {
                card["pipeline"]["unitary"]["condition"] = bad;
                assert!(validate_binding(&id, &card).is_err());
            }
        }
    }
}
