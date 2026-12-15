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
/// Owned JSON history transport; no admission, parameters, state or result is cached.
#[wasm_bindgen]
pub struct EconomizerBatch {
    request: serde_json::Value,
}
#[wasm_bindgen]
impl EconomizerBatch {
    /// Decode an immutable source request once, after ordinary native availability.
    #[wasm_bindgen(constructor)]
    pub fn new(id: &str, request: JsValue) -> Result<EconomizerBatch, JsValue> {
        Ok(Self {
            request: decode_request(id, request)?,
        })
    }
    /// Replace parameters from fresh lexical JSON and perform the full native batch.
    /// Original history, binding and weather remain private and caller-independent.
    pub fn run(&mut self, id: &str, params: JsValue) -> Result<String, JsValue> {
        economizer_screening::ensure_available(id).map_err(failure)?;
        let invalid = |message: String| {
            failure(Failure {
                code: "invalid_parameter".into(),
                path: "/params".into(),
                message,
                sqlstate: None,
            })
        };
        let text = params
            .as_string()
            .ok_or_else(|| invalid("Expected raw JSON parameter string".into()))?;
        let params = oba_rules::json_transport::from_str(&text)
            .map_err(|error| invalid(error.to_string()))?;
        if let Some(request) = self.request.as_object_mut() {
            request.insert("params".into(), params);
        }
        let result = economizer_screening::evaluate_request(id, &self.request).map_err(failure)?;
        serde_json::to_string(&result).map_err(|error| super::error(error.to_string()))
    }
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
    let request = oba_rules::json_transport::from_str(&text).map_err(|error| {
        failure(Failure {
            code: "invalid_input".into(),
            path: "/input".into(),
            message: error.to_string(),
            sqlstate: None,
        })
    })?;
    Ok(request)
}
