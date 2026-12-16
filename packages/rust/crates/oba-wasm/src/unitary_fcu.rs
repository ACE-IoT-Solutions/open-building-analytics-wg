//! Availability-first raw FCU wire transport. No browser-side fault evaluation.
use wasm_bindgen::prelude::*;

/// Refuse unavailable or inconsistent cards without reading a browser payload.
#[wasm_bindgen]
pub fn preflight_unitary_fcu(id: &str) -> String {
    match oba_rules::unitary_fcu::ensure_available(id) {
        Ok(()) => "{}".into(),
        Err(error) => error.to_string(),
    }
}

/// Preserve original JSON text and numeric lexemes until the native strict parser.
#[wasm_bindgen]
pub fn run_unitary_fcu(id: &str, request_json: JsValue) -> String {
    if let Err(error) = oba_rules::unitary_fcu::ensure_available(id) {
        return error.to_string();
    }
    let Some(raw) = request_json.as_string() else {
        return oba_rules::unitary_fcu::evaluate_request(id, "null").to_string();
    };
    oba_rules::unitary_fcu::evaluate_request(id, &raw).to_string()
}
