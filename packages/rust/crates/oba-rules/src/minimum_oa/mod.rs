//! Dedicated aggregate-only OA-1 API; availability is separate from global six-rule scope.
mod error;
mod evaluate;
mod gate;
mod input;
mod json;
mod parameters;
mod summary;
pub use error::MinimumOaError;
use MinimumOaError as Error;
type Result<T> = std::result::Result<T, Error>;
/// Exact selected profile; never supplied as a raw-request extension.
pub const PROFILE: &str = "openfdd-minimum-oa-postgres-16b34032-v1";
/// Exact source aggregate card selector.
pub const RULE: &str = "openfdd.oa-1";
/// Complete versioned profileId/equipmentId/aggregate envelope with exact decimal strings.
pub type AggregateEnvelope = serde_json::Value;
/// Validate fixed named physical admission before examining the caller selector.
pub fn preflight(selector: &str) -> std::result::Result<(), MinimumOaError> {
    gate::ensure_available()?;
    if selector != RULE {
        return Err(Error::new(
            "rule_identity",
            "",
            "Expected exact OA-1 rule selector.",
        ));
    }
    Ok(())
}
/// Evaluate untouched strict UTF-8 JSON after real physical-card/profile admission.
/// Returns only a complete exact source aggregate, never inferred row state.
pub fn evaluate_raw(
    selector: &str,
    raw: &[u8],
) -> std::result::Result<AggregateEnvelope, MinimumOaError> {
    preflight(selector)?;
    let root = json::parse(raw).map_err(|mut error| {
        error.message = "Request must be strict UTF-8 JSON.".into();
        error
    })?;
    let input = input::prepare(&root)?;
    let selected = parameters::prepare(json::required(
        &root,
        "parameterization",
        "parameters",
        "/parameterization",
    )?)?;
    let aggregate = evaluate::run(&input, &selected)?;
    Ok(serde_json::json!({"profileId":PROFILE,"equipmentId":input.equipment,"aggregate":aggregate}))
}

#[cfg(test)]
mod qualified_boundary_tests {
    fn expected(code: &str, message: &str) -> serde_json::Value {
        serde_json::json!({
            "profileId":super::PROFILE,"ruleId":super::RULE,
            "error":{"code":code,"path":"","message":message,"sourceSqlState":null}
        })
    }
    #[test]
    fn actual_qualified_preflight_and_selector_before_poison() {
        super::preflight(super::RULE).unwrap();
        let error = super::evaluate_raw("poison-unknown-selector", b"\xff{not-json").unwrap_err();
        assert_eq!(
            error.envelope(),
            expected("rule_identity", "Expected exact OA-1 rule selector.")
        );
    }
    #[test]
    fn actual_qualified_decoder_refuses_utf8_and_invalid_json() {
        for poison in [b"\xff{not-json".as_slice(), b"{not-json".as_slice()] {
            let error = super::evaluate_raw(super::RULE, poison).unwrap_err();
            assert_eq!(
                error.envelope(),
                expected("strict_json", "Request must be strict UTF-8 JSON.")
            );
        }
    }
}
