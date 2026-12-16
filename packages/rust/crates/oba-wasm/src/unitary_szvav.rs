//! Availability-first raw SZVAV wire transport. No browser-side fault evaluation.
use wasm_bindgen::prelude::*;

// Run one native-JS scan before wasm-bindgen's lossy UTF-16 to UTF-8 conversion.
// Non-string values never expose properties or invoke user conversion hooks.
#[wasm_bindgen(inline_js = r#"
export function oba_szvav_well_formed(value) {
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
    fn oba_szvav_well_formed(value: &JsValue) -> bool;
}

/// Refuse unavailable or inconsistent cards without reading a browser payload.
#[wasm_bindgen]
pub fn preflight_unitary_szvav(id: &str) -> String {
    match oba_rules::unitary_szvav::ensure_available(id) {
        Ok(()) => "{}".into(),
        Err(error) => error.to_string(),
    }
}

/// Preserve original JSON text and numeric lexemes until the native strict parser.
#[wasm_bindgen]
pub fn run_unitary_szvav(id: &str, request_json: JsValue) -> String {
    if let Err(error) = oba_rules::unitary_szvav::ensure_available(id) {
        return error.to_string();
    }
    if request_json.is_string() && !oba_szvav_well_formed(&request_json) {
        // Use the native strict-syntax refusal, without repairing caller text.
        return oba_rules::unitary_szvav::evaluate_request(id, "").to_string();
    }
    let Some(raw) = request_json.as_string() else {
        return oba_rules::unitary_szvav::evaluate_request(id, "").to_string();
    };
    oba_rules::unitary_szvav::evaluate_request(id, &raw).to_string()
}

/// Complete immutable native result; views borrow it and full export remains lazy.
#[wasm_bindgen]
pub struct UnitarySzvavResult {
    inner: oba_rules::unitary_szvav::SzvavResultOwner,
}
#[wasm_bindgen]
impl UnitarySzvavResult {
    /// Borrow the initial bounded presentation view.
    pub fn snapshot_json(&self) -> String {
        self.inner.snapshot_json()
    }
    /// Serialize the complete native response on explicit export.
    pub fn export_json(&self) -> String {
        self.inner.export_json()
    }
    /// Validate uncoerced JavaScript arguments and borrow a bounded page.
    pub fn window_json(&self, section: JsValue, start: JsValue) -> Result<String, JsValue> {
        let section = section
            .as_string()
            .filter(|s| s == "rows" || s == "segments")
            .ok_or_else(|| {
                JsValue::from_str(
                    &oba_rules::unitary_szvav::view_error("/section", "Unknown native section.")
                        .to_string(),
                )
            })?;
        let start = start.as_f64().ok_or_else(|| {
            JsValue::from_str(
                &oba_rules::unitary_szvav::view_error(
                    "/start",
                    "Index must be a nonnegative integer.",
                )
                .to_string(),
            )
        })?;
        self.inner
            .window_json(&section, start)
            .map_err(|e| JsValue::from_str(&e.to_string()))
    }
}
/// Availability-first additive API; failures throw the unchanged native JSON envelope.
#[wasm_bindgen]
pub fn evaluate_unitary_szvav_owned(
    id: &str,
    request_json: JsValue,
) -> Result<UnitarySzvavResult, JsValue> {
    oba_rules::unitary_szvav::ensure_available(id)
        .map_err(|e| JsValue::from_str(&e.to_string()))?;
    let raw = if request_json.is_string() && !oba_szvav_well_formed(&request_json) {
        "".into()
    } else {
        request_json.as_string().unwrap_or_else(|| "".into())
    };
    oba_rules::unitary_szvav::evaluate_owned_result(id, &raw)
        .map(|inner| UnitarySzvavResult { inner })
        .map_err(|e| JsValue::from_str(&e.to_string()))
}
