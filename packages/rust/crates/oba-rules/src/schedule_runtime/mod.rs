//! Exact schedule/runtime educational screening batches, not commissioned controls.
mod error;
mod float_text;
mod ingress;
mod numeric;
mod rules;
mod transport;
pub use error::Error;
use serde_json::{json, Value};
/// Immutable source profile; this constant does not advertise catalog capability.
pub const PROFILE: &str = "openfdd-schedule-runtime-pg17.12-source-v1";
fn source_id(id: &str) -> Option<&'static str> {
    match id {
        "openfdd.sched-1" => Some("SCHED-1"),
        "openfdd.sched-247" => Some("SCHED-247"),
        "openfdd.sched-motor-offhrs" => Some("SCHED-MOTOR-OFFHRS"),
        "openfdd.short-cycle" => Some("SHORT-CYCLE"),
        _ => None,
    }
}
impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{} at {}: {}", self.kind, self.path, self.message)
    }
}
impl std::error::Error for Error {}
impl Error {
    /// Stable source-compatible public error envelope; no private database diagnostics.
    pub fn envelope(&self, source_id: Option<&str>) -> Value {
        json!({"profile":PROFILE,"ruleId":source_id,"error":{"kind":self.kind,"path":self.path,"message":if self.kind=="source_execution" {"Source execution failed."}else{&self.message}}})
    }
}
/// Require catalog capability and exact profile/source identity before parsing a payload.
pub fn ensure_available(id: &str) -> Result<(), Error> {
    crate::require_native(id).map_err(|message| {
        Error::at(
            if message.starts_with("Unknown rule:") {
                "unknown_rule"
            } else {
                "not_implemented"
            },
            "/ruleId",
            &message,
        )
    })?;
    validate_binding(id, crate::catalog_card(id).expect("availability checked"))
}
fn validate_binding(id: &str, card: &Value) -> Result<(), Error> {
    let source = source_id(id)
        .ok_or_else(|| Error::at("rule", "/ruleId", "Unknown schedule/runtime rule."))?;
    let binding = &card["pipeline"]["scheduleRuntime"];
    if binding["profileId"] != PROFILE || binding["sourceId"] != source {
        return Err(Error::at(
            "profile",
            "/profile",
            "Exact schedule/runtime source binding required.",
        ));
    }
    Ok(())
}
/// Evaluate strict raw JSON after native availability and exact metadata binding.
/// JSON numbers retain their original lexemes; ordinary objects retain their JSON kind.
pub fn evaluate_request(id: &str, raw_json: &str) -> Result<Value, Error> {
    ensure_available(id)?;
    let value = transport::decode(raw_json)
        .map_err(|_| Error::new("request_shape", "Request must be strict JSON."))?;
    let admitted = ingress::validate(&value)?;
    if Some(admitted.rule) != source_id(id) {
        return Err(Error::at(
            "rule",
            "/ruleId",
            "Request rule must match selected source rule.",
        ));
    }
    rules::evaluate(&admitted).map_err(public_error)
}
fn public_error(mut error: Error) -> Error {
    if error.kind == "source_execution" {
        error.path.clear();
        error.message = "Source execution failed.".into();
    }
    error
}
/// Reject generic and streaming projections before accessing input data.
pub fn reject_generic(id: &str) -> Result<(), String> {
    if source_id(id).is_some() {
        ensure_available(id).map_err(|error| error.to_string())?;
        return Err("batch_only: use schedule_runtime::evaluate_request with raw JSON".into());
    }
    Ok(())
}
#[cfg(test)]
fn decode(raw: &str) -> serde_json::Result<Value> {
    transport::decode(raw)
}
#[cfg(test)]
fn run(raw: &str) -> Value {
    let value = match transport::decode(raw) {
        Ok(value) => value,
        Err(_) => {
            return Error::new("request_shape", "Request must be strict JSON.").envelope(None)
        }
    };
    let source = value.get("ruleId").and_then(Value::as_str);
    match ingress::validate(&value).and_then(|request| rules::evaluate(&request)) {
        Ok(output) => output,
        Err(error) => error.envelope(source),
    }
}
#[cfg(test)]
mod availability_tests;
#[cfg(test)]
mod frozen_tests;
