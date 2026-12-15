//! Stateless, explicitly commissioned VPACC screening batches with exact UTC clocks.
//!
//! Educational reference screening logic, not commissioned controls or certification.
//! The rich result retains signed CUSUM diagnostics and held reporting durations;
//! it does not use the generic streaming/timer result or infer commissioning data.
mod admission;
#[allow(dead_code, clippy::precedence)]
mod approved;
mod config;
mod evaluate;
use serde::Serialize;
use serde_json::{json, Value};

/// Adopted operational policy; its commissioned inputs remain explicit per call.
pub const POLICY: &str = "oba-vpacc-6964-corrected-60s-v1";
/// Typed native admission refusal with the stable escaped JSON pointer.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct VpaccError {
    /// Stable refusal category; availability remains a separate preflight refusal.
    pub code: &'static str,
    /// RFC6901 pointer to the first rejected field.
    pub path: String,
}
impl VpaccError {
    /// Serialize the native policy/error envelope without ordinary exception text.
    pub fn envelope(&self) -> Value {
        json!({"policyId":POLICY,"error":{"code":self.code,"path":self.path}})
    }
}
impl std::fmt::Display for VpaccError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{} at {}", self.code, self.path)
    }
}
impl std::error::Error for VpaccError {}
pub(crate) type Result<T> = std::result::Result<T, VpaccError>;
pub(crate) fn refuse(code: &'static str, path: impl Into<String>) -> VpaccError {
    VpaccError {
        code,
        path: path.into(),
    }
}
pub(crate) fn esc(key: &str) -> String {
    key.replace('~', "~0").replace('/', "~1")
}
pub(crate) fn finite(value: &Value) -> Option<f64> {
    value.as_number()?.as_f64().filter(|x| x.is_finite())
}
/// Check fixed rule identity and native card availability before accessing a request.
pub fn preflight(id: &str) -> Result<()> {
    admission::Channel::select(id)?;
    crate::require_native(id).map_err(|_| refuse("not_implemented", "/ruleId"))
}
/// Reject a metadata-declared VPACC rule from generic streaming or typed-array routes.
/// Availability precedes the batch-only refusal and all ordinary input validation.
pub fn reject_generic(id: &str) -> std::result::Result<(), String> {
    if crate::describe(id)?["pipeline"].get("vpacc").is_some() {
        crate::require_native(id)?;
        return Err(
            "batch_only: use vpacc::evaluate with explicit vpaccBinding and the rich batch result"
                .into(),
        );
    }
    Ok(())
}
/// Evaluate one complete original history with fresh state and explicit commissioning.
/// Params, binding, structure, calibration, frame, clock and rows retain their owned order.
/// JSON cells must remain `Value` numbers until the phase that consumes them.
pub fn evaluate(id: &str, frame: &Value, params: Option<&Value>, binding: &Value) -> Result<Value> {
    preflight(id)?;
    evaluate_admitted(id, frame, params, binding)
}
fn evaluate_admitted(
    id: &str,
    frame: &Value,
    params: Option<&Value>,
    binding: &Value,
) -> Result<Value> {
    let channel = admission::Channel::select(id)?;
    let floor = admission::params(params)?;
    let common = admission::common(binding, channel)?;
    if !common.available {
        return Ok(evaluate::empty("not_applicable", "structural_unavailable"));
    }
    let config = config::config(binding, channel, &common.hardware)?;
    let history = admission::frame(frame, channel, &common.hardware)?;
    Ok(evaluate::run(
        channel,
        &history,
        &config,
        common.numeric_occupancy,
        floor,
    ))
}
/// Decode an exact JSON request only after fixed-ID and public-availability checks.
/// Fields are frame, optional params and vpaccBinding. JSON numeric tokens retain
/// their kind/range until their consuming phase. An optional ruleId is transport
/// metadata: the separately supplied selected ID owns native admission.
pub fn evaluate_request(id: &str, request: &str) -> Result<Value> {
    preflight(id)?;
    let value: Value = crate::json_transport::from_str(request)
        .map_err(|_| refuse("invalid_configuration", ""))?;
    let object = value
        .as_object()
        .ok_or_else(|| refuse("invalid_configuration", ""))?;
    let absent = Value::Null;
    evaluate_admitted(
        id,
        object.get("frame").unwrap_or(&absent),
        object.get("params"),
        object.get("vpaccBinding").unwrap_or(&absent),
    )
}
#[cfg(test)]
fn evaluate_candidate(
    id: &str,
    frame: &Value,
    params: Option<&Value>,
    binding: &Value,
) -> Result<Value> {
    evaluate_admitted(id, frame, params, binding)
}
#[cfg(test)]
mod tests;
#[cfg(test)]
mod wrapper_tests;
