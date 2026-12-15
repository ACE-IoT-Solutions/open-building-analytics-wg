//! Exact completed-window JSON transport, separate from typed-array alarm APIs.
use oba_rules::aircx;
use wasm_bindgen::prelude::*;

/// Check C6 native availability before examining a request or its original clock strings.
#[wasm_bindgen]
pub fn preflight_aircx(condition_id: &str) -> Result<(), JsValue> {
    aircx::preflight(condition_id).map_err(|error| JsValue::from_str(&error.envelope().to_string()))
}

/// Evaluate an explicit JSON-string request and return the exact ten-field JSON or error envelope.
/// No serde-wasm conversion of arbitrary-precision JSON numbers, clock rounding or JS math occurs.
#[wasm_bindgen]
pub fn run_aircx(condition_id: &str, request_json: JsValue) -> String {
    if let Err(error) = aircx::preflight(condition_id) {
        return error.envelope().to_string();
    }
    let Some(request) = request_json.as_string() else {
        return r#"{"error":{"code":"invalid_shape","path":"/request"}}"#.into();
    };
    aircx::evaluate_json(condition_id, &request)
}

/// Validate raw binding and parameter JSON before CSV decoding or clock selection.
/// Availability is checked even when the configuration is not a string.
#[wasm_bindgen]
pub fn preflight_aircx_configuration(condition_id: &str, configuration_json: JsValue) -> String {
    if let Err(error) = aircx::preflight(condition_id) {
        return error.envelope().to_string();
    }
    let Some(configuration) = configuration_json.as_string() else {
        return r#"{"error":{"code":"invalid_shape","path":"/request"}}"#.into();
    };
    aircx::validate_configuration_json(condition_id, &configuration)
}
