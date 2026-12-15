mod admission;
#[allow(dead_code, clippy::precedence)]
mod approved;
mod config;
mod evaluate;
use serde_json::Value;
pub const POLICY: &str = "oba-vpacc-6964-corrected-60s-v1";
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Refusal {
    pub code: &'static str,
    pub path: String,
}
pub(crate) type Result<T> = std::result::Result<T, Refusal>;
pub(crate) fn refuse(code: &'static str, path: impl Into<String>) -> Refusal {
    Refusal {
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
pub fn evaluate_candidate(
    rule_id: &str,
    frame: &Value,
    params: Option<&Value>,
    binding: &Value,
) -> Result<Value> {
    let channel = admission::Channel::select(rule_id)?;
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
#[cfg(test)]
mod tests;
