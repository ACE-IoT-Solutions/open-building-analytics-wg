//! Availability precedes payload access and private source resource loading.
use serde_json::{json, Value};
fn error(id: Option<&str>, code: &str, path: &str, message: &str) -> Value {
    json!({"transportId":"oba-unitary-szvav-json-v1", "policyId":"oba-g36-fcu-sz-60s-v1", "ruleId":id,"error":{"code":code,"path":path,"message":message}})
}
/// Fixed derived-state wire transport, requiring its own explicit card capability.
pub const TRANSPORT_ID: &str = super::admission::TRANSPORT;
/// Exact native implementation declaration. This does not promote catalog capability.
pub const IMPLEMENTATION_PATH: &str = "packages/rust/crates/oba-rules/src/unitary_szvav/mod.rs";
fn known(id: &str) -> bool {
    (2..=15).any(|n| id == format!("g36.szvav.fc{n:02}"))
}
fn profile_binding(status: &str) -> Value {
    json!({
        "schemaVersion":"oba-profile-capability-v1", "status":status,
        "path":IMPLEMENTATION_PATH, "policyId":super::admission::POLICY,
        "classifierId":"oba-g36-sz-common-oa-state-v1", "stateScope":"derived-only-v1",
        "authorityId":"oba-szvav-native-hand-20261216-v2",
        "membershipManifest":{
            "path":"spec/evaluation-profiles/szvav-derived-v1.json",
            "sha256":"0324b0ee5ed0e727e6a7ce7113796bb7adcf18c6aebde3f5a05a6a4886ebf8a5"
        }
    })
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
    let card = crate::catalog_card(id).ok();
    let status = card.and_then(|card| {
        card["implementations"]["rust"]["profiles"][TRANSPORT_ID]["status"].as_str()
    });
    if !matches!(status, Some("implemented" | "verified")) {
        return Err(error(
            Some(id),
            "not_implemented",
            "/ruleId",
            "Native SZVAV implementation is unavailable.",
        ));
    }
    validate_binding(id, card.expect("profile availability checked"))
}
fn validate_binding(id: &str, card: &Value) -> Result<(), Value> {
    let k = id
        .strip_prefix("g36.szvav.fc")
        .and_then(|n| n.parse::<u64>().ok())
        .unwrap_or(0);
    let b = &card["pipeline"]["unitary"];
    let capability = &card["implementations"]["rust"]["profiles"][TRANSPORT_ID];
    if card["id"] != id
        || card["family"] != "g36.szvav"
        || b["family"] != "szvav"
        || b["condition"].as_u64() != Some(k)
        || b.as_object().map(|o| o.len()) != Some(4)
        || b["policyId"] != super::admission::POLICY
        || b["classifierId"] != "oba-g36-sz-common-oa-state-v1"
        || capability != &profile_binding(capability["status"].as_str().unwrap_or(""))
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
    fn profile_does_not_activate_generic_routes() {
        for n in 2..=15 {
            let id = format!("g36.szvav.fc{n:02}");
            assert!(crate::require_native(&id).is_err());
            assert!(reject_generic(&id).is_err());
            assert!(crate::RuleState::new(&id, &crate::Params::new()).is_err());
        }
    }
    #[test]
    fn exact_metadata_types_and_bindings() {
        for n in 2..=15 {
            let id = format!("g36.szvav.fc{n:02}");
            let mut card = crate::describe(&id).unwrap();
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
    #[test]
    fn exact_profile_binding_and_identity() {
        let id = "g36.szvav.fc02";
        for (field, bad) in [
            ("schemaVersion", json!("unknown")),
            ("path", json!("other.rs")),
            ("policyId", json!("other")),
            ("classifierId", json!("other")),
            ("stateScope", json!("provided-state")),
            ("authorityId", json!("superseded-v1")),
            ("membershipManifest", json!({"path":"other", "sha256":"0"})),
            ("unexpected", json!(true)),
        ] {
            let mut card = crate::describe(id).unwrap();
            card["implementations"]["rust"]["profiles"][TRANSPORT_ID][field] = bad;
            assert!(validate_binding(id, &card).is_err(), "{field}");
        }
        for alias in ["g36.szvav.fc2", "g36.szvav.fc002", "g36.szvav.fc+2"] {
            assert_eq!(
                evaluate_request(alias, "{poison")["error"]["code"],
                "unknown_rule"
            );
        }
    }
}
