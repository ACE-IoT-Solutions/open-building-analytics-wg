//! Dedicated text transport preserves caller JSON number lexemes.
use oba_rules::reset_trim::{self, Error};
use wasm_bindgen::prelude::*;
fn failure(error: Error) -> JsValue {
    JsValue::from_str(&error.envelope().to_string())
}
/// Run a complete exact RESET/TRIM batch as raw JSON text.
/// Catalog availability precedes decoding the caller's JavaScript value.
#[wasm_bindgen]
pub fn run_reset_trim(id: &str, request: JsValue) -> Result<String, JsValue> {
    reset_trim::ensure_available(id).map_err(failure)?;
    let text = request.as_string().ok_or_else(|| {
        failure(Error {
            code: "shape",
            path: String::new(),
            sqlstate: None,
        })
    })?;
    let output = reset_trim::evaluate_request(id, &text).map_err(failure)?;
    serde_json::to_string(&output).map_err(super::error)
}
