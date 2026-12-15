//! Raw JSON string ABI preserves original number/calendar tokens and exact Source output.
use oba_rules::economizer_screening::{self, Failure};
use wasm_bindgen::prelude::*;
fn failure(error: Failure) -> JsValue {
    JsValue::from_str(&error.envelope().to_string())
}
/// Exact retrospective economizer batch. Availability precedes even JsValue string decoding.
#[wasm_bindgen]
pub fn run_economizer(id: &str, request: JsValue) -> Result<String, JsValue> {
    let request = decode_request(id, request)?;
    let result = economizer_screening::evaluate_request(id, &request).map_err(failure)?;
    serde_json::to_string(&result).map_err(|error| super::error(error.to_string()))
}
/// Validate actual params/binding/weather presence before parsing caller history CSV.
#[wasm_bindgen]
pub fn preflight_economizer(id: &str, request: JsValue) -> Result<String, JsValue> {
    let request = decode_request(id, request)?;
    economizer_screening::preflight_request(id, &request).map_err(failure)?;
    Ok("{}".into())
}
fn decode_request(id: &str, request: JsValue) -> Result<serde_json::Value, JsValue> {
    economizer_screening::ensure_available(id).map_err(failure)?;
    let text = request.as_string().ok_or_else(|| {
        failure(Failure {
            code: "invalid_input".into(),
            path: "/input".into(),
            message: "Expected raw JSON request string".into(),
            sqlstate: None,
        })
    })?;
    let request = serde_json::from_str(&text).map_err(|error| {
        failure(Failure {
            code: "invalid_input".into(),
            path: "/input".into(),
            message: error.to_string(),
            sqlstate: None,
        })
    })?;
    Ok(request)
}
