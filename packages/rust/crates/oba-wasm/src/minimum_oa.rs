//! OA-1 whole-request transport; aggregate science remains in the qualified core.
use js_sys::Uint8Array;
use oba_rules::minimum_oa::{self, MinimumOaError};
use wasm_bindgen::prelude::*;

#[wasm_bindgen(inline_js = r#"
const OaBytes = Uint8Array;
const oaTypedArrayTag = Object.getOwnPropertyDescriptor(
  Object.getPrototypeOf(OaBytes.prototype), Symbol.toStringTag
).get;
export function oba_oa1_copy_bytes(value) {
  // Intrinsic brand inspection does not read caller properties or proxy traps.
  try {
    if (oaTypedArrayTag.call(value) !== "Uint8Array") return undefined;
    return new OaBytes(value);
  } catch {
    // Detached/OOB backing stores have no readable request bytes. The caller
    // selects the existing native strict_json refusal, never a host exception.
    return undefined;
  }
}
export function oba_oa1_well_formed(value) {
  if (typeof value !== "string") return false;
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
    fn oba_oa1_copy_bytes(value: &JsValue) -> JsValue;
    fn oba_oa1_well_formed(value: &JsValue) -> bool;
}

fn selected(id: &JsValue) -> Result<String, MinimumOaError> {
    // Physical admission precedes even selector conversion. No caller coercion.
    minimum_oa::preflight(minimum_oa::RULE)?;
    let selected = id.as_string().unwrap_or_default();
    minimum_oa::preflight(&selected)?;
    Ok(selected)
}

fn refusal(error: MinimumOaError) -> String {
    error.envelope().to_string()
}

/// Check the exact physical profile and selector before any browser payload access.
#[wasm_bindgen]
pub fn preflight_minimum_oa(id: JsValue) -> String {
    match selected(&id) {
        Ok(_) => "{}".into(),
        Err(error) => refusal(error),
    }
}

/// Evaluate original UTF-8 bytes or unmodified scalar-value JavaScript JSON text.
/// Returns the complete aggregate or native diagnostic envelope, with decimal strings.
#[wasm_bindgen]
pub fn run_minimum_oa(id: JsValue, request: JsValue) -> String {
    let id = match selected(&id) {
        Ok(id) => id,
        Err(error) => return refusal(error),
    };
    let copied = oba_oa1_copy_bytes(&request);
    let bytes = if let Some(array) = copied.dyn_ref::<Uint8Array>() {
        array.to_vec()
    } else if oba_oa1_well_formed(&request) {
        // The scan precedes wasm-bindgen's otherwise lossy UTF-16 conversion.
        request.as_string().unwrap_or_default().into_bytes()
    } else {
        // Empty input invokes the existing full native strict_json refusal.
        Vec::new()
    };
    match minimum_oa::evaluate_raw(&id, &bytes) {
        Ok(envelope) => envelope.to_string(),
        Err(error) => refusal(error),
    }
}
