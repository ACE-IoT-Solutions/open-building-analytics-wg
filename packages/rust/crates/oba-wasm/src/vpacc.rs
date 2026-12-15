//! Exact JSON-string transport for explicitly commissioned VPACC histories.
use oba_rules::vpacc::{self, VpaccError};
use wasm_bindgen::prelude::*;

/// Evaluate an original JSON request and return the complete rich JSON envelope.
/// Native availability is checked before reading the JsValue or decoding JSON.
/// Clock strings, exact equipment labels and numeric tokens never pass through
/// JavaScript date conversion, truthiness or serde-wasm numeric coercion.
#[wasm_bindgen]
pub fn run_vpacc(id: &str, request_json: JsValue) -> String {
    if let Err(error) = vpacc::preflight(id) {
        return error.envelope().to_string();
    }
    let Some(request) = request_json.as_string() else {
        return VpaccError {
            code: "invalid_configuration",
            path: String::new(),
        }
        .envelope()
        .to_string();
    };
    match vpacc::evaluate_request(id, &request) {
        Ok(value) => value.to_string(),
        Err(error) => error.envelope().to_string(),
    }
}
