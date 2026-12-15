//! Exact JSON-string transport for explicitly commissioned VPACC histories.
use oba_rules::vpacc::{self, VpaccError};
use serde_json::Value;
use wasm_bindgen::prelude::*;

fn invalid() -> VpaccError {
    VpaccError {
        code: "invalid_configuration",
        path: String::new(),
    }
}
fn decode(id: &str, request: JsValue) -> Result<Value, VpaccError> {
    vpacc::preflight(id)?;
    let request = request.as_string().ok_or_else(invalid)?;
    oba_rules::json_transport::from_str(&request).map_err(|_| invalid())
}
fn envelope(result: Result<Value, VpaccError>) -> String {
    match result {
        Ok(value) => value.to_string(),
        Err(error) => error.envelope().to_string(),
    }
}
/// Evaluate an original JSON request and return the complete rich JSON envelope.
/// Availability precedes any JsValue access; lexical clocks and numbers stay native.
#[wasm_bindgen]
pub fn run_vpacc(id: &str, request_json: JsValue) -> String {
    if let Err(error) = vpacc::preflight(id) {
        return error.envelope().to_string();
    }
    let Some(request) = request_json.as_string() else {
        return invalid().envelope().to_string();
    };
    envelope(vpacc::evaluate_request(id, &request))
}
/// Owned lexical JSON syntax only. No admission, clock, configuration or result is retained.
#[wasm_bindgen]
pub struct VpaccBatch {
    request: Value,
}
#[wasm_bindgen]
impl VpaccBatch {
    /// Decode an immutable source request after the ordinary availability preflight.
    #[wasm_bindgen(constructor)]
    pub fn new(id: &str, request: JsValue) -> Result<VpaccBatch, JsValue> {
        let request = decode(id, request)
            .and_then(|value| value.is_object().then_some(value).ok_or_else(invalid))
            .map_err(|error| JsValue::from_str(&error.envelope().to_string()))?;
        Ok(Self { request })
    }
    /// Perform the full native batch using the original request parameters.
    pub fn evaluate(&self, id: &str) -> String {
        envelope(self.evaluate_params(id, self.request.get("params")))
    }
    /// Decode fresh parameter syntax and repeat every admission phase and every original row.
    pub fn run(&self, id: &str, params: JsValue) -> String {
        let result = decode(id, params).and_then(|params| self.evaluate_params(id, Some(&params)));
        envelope(result)
    }
}
impl VpaccBatch {
    fn evaluate_params(&self, id: &str, params: Option<&Value>) -> Result<Value, VpaccError> {
        vpacc::evaluate(
            id,
            self.request.get("frame").unwrap_or(&Value::Null),
            params,
            self.request.get("vpaccBinding").unwrap_or(&Value::Null),
        )
    }
}
