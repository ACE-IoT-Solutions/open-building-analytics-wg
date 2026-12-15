#[allow(dead_code)]
mod clock;
mod config;
mod error;
mod frame;
mod kernel;
#[allow(dead_code)]
mod literals;
#[allow(dead_code, clippy::precedence)]
mod numeric;
use serde::Serialize;
use serde_json::Value;
#[derive(Debug, Serialize)]
pub struct Failure {
    pub code: String,
    pub path: String,
    pub message: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub sqlstate: Option<String>,
}
impl From<error::Error> for Failure {
    fn from(e: error::Error) -> Self {
        let sqlstate = if e.code == "source_execution_error" {
            Some("22003".into())
        } else {
            None
        };
        Self {
            code: e.code,
            path: e.path,
            message: e.message,
            sqlstate,
        }
    }
}
#[cfg(test)]
fn evaluate_candidate(
    canonical_id: &str,
    frame: &Value,
    params: Option<&Value>,
    economizer_binding: &Value,
    weather: Option<&Value>,
) -> Result<Value, Failure> {
    evaluate_native(canonical_id, frame, params, economizer_binding, weather).map_err(Into::into)
}
fn evaluate_native(
    id: &str,
    input: &Value,
    arg: Option<&Value>,
    binding: &Value,
    weather: Option<&Value>,
) -> error::Result<Value> {
    let (number, params, binding) = configuration(id, arg, binding, weather)?;
    let history = frame::decode(input, Some(&binding))?;
    let sidecar = match weather {
        None | Some(Value::Null) => None,
        Some(w) => Some(frame::decode(w, None)?),
    };
    kernel::run(number, &history, &frame::Weather::new(sidecar), &params)
}
fn configuration(
    id: &str,
    arg: Option<&Value>,
    binding: &Value,
    weather: Option<&Value>,
) -> error::Result<(usize, config::Params, config::Binding)> {
    let number = match id {
        "openfdd.econ-1" => 1,
        "openfdd.econ-2" => 2,
        "openfdd.econ-3" => 3,
        "openfdd.econ-4" => 4,
        "openfdd.econ-5" => 5,
        "openfdd.econ-6" => 6,
        _ => return Err(config::err("unknown_rule", "/ruleId")),
    };
    let meta = config::metadata(number);
    let params = config::params(meta, arg)?;
    let binding = config::binding(number, meta, binding, weather)?;
    Ok((number, params, binding))
}
#[cfg(test)]
mod tests;
impl std::fmt::Display for Failure {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{} {}: {}", self.code, self.path, self.message)
    }
}
impl std::error::Error for Failure {}
impl Failure {
    pub fn envelope(&self) -> Value {
        serde_json::to_value(self).expect("finite error envelope")
    }
}
pub const PROFILE_ID: &str = "openfdd-economizer-postgres-16b34032-v1";
pub(crate) fn owns(id: &str) -> bool {
    matches!(
        id,
        "openfdd.econ-1"
            | "openfdd.econ-2"
            | "openfdd.econ-3"
            | "openfdd.econ-4"
            | "openfdd.econ-5"
            | "openfdd.econ-6"
    )
}
pub fn ensure_available(id: &str) -> Result<(), Failure> {
    crate::require_native(id).map_err(|message| Failure {
        code: if message.starts_with("Unknown rule") {
            "unknown_rule"
        } else {
            "not_implemented"
        }
        .into(),
        path: "/ruleId".into(),
        message,
        sqlstate: None,
    })?;
    let trusted = trusted_rule(id)?;
    let card = crate::catalog_card(id).expect("availability checked");
    check_identity(card, trusted)
}
fn check_identity(card: &Value, trusted: &Value) -> Result<(), Failure> {
    if card["id"] != trusted["cardId"] {
        return Err(config::err("invalid_configuration", "/card/id").into());
    }
    if card["family"] != "openfdd" {
        return Err(config::err("invalid_configuration", "/card/family").into());
    }
    if card["specVersion"] != "0.4.0" {
        return Err(config::err("invalid_configuration", "/card/specVersion").into());
    }
    let pipeline = &card["pipeline"];
    if pipeline.as_object().is_none_or(|p| p.len() != 1)
        || pipeline["economizerScreening"]
            .as_object()
            .is_none_or(|p| p.len() != 3)
        || pipeline["economizerScreening"]["profileId"] != PROFILE_ID
        || pipeline["economizerScreening"]["sourceId"] != trusted["sourceId"]
        || pipeline["economizerScreening"]["pollSecondsParameter"] != "pollSeconds"
    {
        return Err(config::err("invalid_configuration", "/card/pipeline").into());
    }
    for key in ["roles", "parameters"] {
        if card[key] != trusted[key] {
            return Err(config::err("invalid_configuration", &format!("/card/{key}")).into());
        }
    }
    if card["logic"]["kind"] != "procedural" || card["logic"]["steps"] != trusted["steps"] {
        return Err(config::err("invalid_configuration", "/card/logic").into());
    }
    Ok(())
}
fn trusted_rule(id: &str) -> Result<&'static Value, Failure> {
    use std::{collections::BTreeMap, sync::OnceLock};
    static REGISTRY: OnceLock<Value> = OnceLock::new();
    static INDEX: OnceLock<BTreeMap<&'static str, &'static Value>> = OnceLock::new();
    let registry = REGISTRY.get_or_init(|| {
        serde_json::from_str(include_str!("bindings/registry.json")).expect("immutable registry")
    });
    INDEX
        .get_or_init(|| {
            registry["rules"]
                .as_array()
                .expect("registry rules")
                .iter()
                .map(|rule| (rule["cardId"].as_str().expect("cardId"), rule))
                .collect()
        })
        .get(id)
        .copied()
        .ok_or_else(|| config::err("unknown_rule", "/ruleId").into())
}
/// Exact five-field Source batch, with original JSON clocks and labels.
pub fn evaluate(
    id: &str,
    frame: &Value,
    params: Option<&Value>,
    binding: &Value,
    weather: Option<&Value>,
) -> Result<Value, Failure> {
    ensure_available(id)?;
    evaluate_native(id, frame, params, binding, weather).map_err(Into::into)
}
/// Catalog availability and trusted identity precede request field inspection.
pub fn evaluate_request(id: &str, request: &Value) -> Result<Value, Failure> {
    ensure_available(id)?;
    request_identity(id, request)?;
    evaluate_native(
        id,
        &request["frame"],
        request.get("params"),
        &request["economizerBinding"],
        request.get("weather"),
    )
    .map_err(Into::into)
}
fn request_identity(id: &str, request: &Value) -> Result<(), Failure> {
    if !request.is_object() {
        return Err(config::err("invalid_input", "/input").into());
    }
    if request
        .get("ruleId")
        .is_some_and(|value| value.as_str() != Some(id))
    {
        return Err(config::err("invalid_input", "/ruleId").into());
    }
    Ok(())
}
/// Validate actual configuration before any caller CSV/history decoding, without a fake row.
pub fn preflight(
    id: &str,
    params: Option<&Value>,
    binding: &Value,
    weather: Option<&Value>,
) -> Result<(), Failure> {
    ensure_available(id)?;
    configuration(id, params, binding, weather)
        .map(|_| ())
        .map_err(Into::into)
}
/// Request-fragment configuration preflight; frame/weather contents are never decoded.
pub fn preflight_request(id: &str, request: &Value) -> Result<(), Failure> {
    ensure_available(id)?;
    request_identity(id, request)?;
    configuration(
        id,
        request.get("params"),
        &request["economizerBinding"],
        request.get("weather"),
    )
    .map(|_| ())
    .map_err(Into::into)
}
/// Refuse canonical/streaming transport only after ordinary catalog availability.
pub fn reject_generic(id: &str) -> Result<(), String> {
    crate::require_native(id)?;
    if owns(id) {
        ensure_available(id).map_err(|error| error.to_string())?;
        return Err("batch_only: use run_economizer / economizer_screening::evaluate with exact JSON clocks and economizerBinding".into());
    }
    Ok(())
}
#[cfg(test)]
mod public_controls;
