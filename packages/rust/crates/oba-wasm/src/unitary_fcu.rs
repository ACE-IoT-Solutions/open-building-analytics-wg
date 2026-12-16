//! Availability-first raw FCU wire transport. No browser-side fault evaluation.
use wasm_bindgen::prelude::*;

// Run one native-JS scan before wasm-bindgen's lossy UTF-16 to UTF-8 conversion.
// Non-string values never expose properties or invoke user conversion hooks.
#[wasm_bindgen(inline_js = r#"
export function oba_fcu_well_formed(value) {
  if (typeof value !== "string") return false;
  if (String.prototype.isWellFormed) return String.prototype.isWellFormed.call(value);
  for (let i = 0; i < value.length; i++) {
    const unit = value.charCodeAt(i);
    if (unit >= 0xd800 && unit <= 0xdbff) {
      const next = value.charCodeAt(++i);
      if (!(next >= 0xdc00 && next <= 0xdfff)) return false;
    } else if (unit >= 0xdc00 && unit <= 0xdfff) return false;
  }
  return true;
}
"#)]
extern "C" {
    fn oba_fcu_well_formed(value: &JsValue) -> bool;
}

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
    if request_json.is_string() && !oba_fcu_well_formed(&request_json) {
        // Use the native strict-syntax refusal, without repairing caller text.
        return oba_rules::unitary_fcu::evaluate_request(id, "{").to_string();
    }
    let Some(raw) = request_json.as_string() else {
        return oba_rules::unitary_fcu::evaluate_request(id, "null").to_string();
    };
    oba_rules::unitary_fcu::evaluate_request(id, &raw).to_string()
}
