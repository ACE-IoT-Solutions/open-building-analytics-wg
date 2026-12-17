//! CHW-1 raw-request transport; the native core owns admission and aggregate science.
use js_sys::Uint8Array;
use oba_rules::chilled_water::{self, ChilledWaterError};
use wasm_bindgen::prelude::*;

#[wasm_bindgen(inline_js = r#"
const ChwBytes = Uint8Array;
const chwTypedArrayTag = Object.getOwnPropertyDescriptor(
  Object.getPrototypeOf(ChwBytes.prototype), Symbol.toStringTag
).get;
export function oba_chw1_copy_bytes(value) {
  try {
    if (chwTypedArrayTag.call(value) !== "Uint8Array") return undefined;
    return new ChwBytes(value);
  } catch {
    return undefined;
  }
}
export function oba_chw1_well_formed(value) {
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
    fn oba_chw1_copy_bytes(value: &JsValue) -> JsValue;
    fn oba_chw1_well_formed(value: &JsValue) -> bool;
}

fn selected(id: &JsValue) -> Result<String, ChilledWaterError> {
    // The fixed physical gate precedes selector conversion and every payload operation.
    chilled_water::preflight(chilled_water::RULE)?;
    let selected = id.as_string().unwrap_or_default();
    chilled_water::preflight(&selected)?;
    Ok(selected)
}

fn refusal(error: ChilledWaterError) -> String {
    error.envelope().to_string()
}

/// Check actual physical CHW-1 qualification before inspecting a browser request.
#[wasm_bindgen]
pub fn preflight_chilled_water(id: JsValue) -> String {
    match selected(&id) {
        Ok(_) => "{}".into(),
        Err(error) => refusal(error),
    }
}

/// Evaluate original UTF-8 bytes or well-formed JavaScript JSON text in the native core.
/// Returns the complete aggregate or diagnostic, including an optional source SQLSTATE.
#[wasm_bindgen]
pub fn run_chilled_water(id: JsValue, request: JsValue) -> String {
    let id = match selected(&id) {
        Ok(id) => id,
        Err(error) => return refusal(error),
    };
    let copied = oba_chw1_copy_bytes(&request);
    let bytes = if let Some(array) = copied.dyn_ref::<Uint8Array>() {
        array.to_vec()
    } else if oba_chw1_well_formed(&request) {
        // Scan UTF-16 before wasm-bindgen could replace a literal lone surrogate.
        request.as_string().unwrap_or_default().into_bytes()
    } else {
        // The existing native parser supplies its complete strict_json diagnostic.
        Vec::new()
    };
    match chilled_water::evaluate_raw(&id, &bytes) {
        Ok(envelope) => envelope.to_string(),
        Err(error) => refusal(error),
    }
}
