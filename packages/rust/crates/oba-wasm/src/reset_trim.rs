//! Dedicated text transport preserves caller JSON number lexemes.
use oba_rules::reset_trim::{self, Error};
use wasm_bindgen::prelude::*;
#[path = "reset_trim_view.rs"]
mod view;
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
    let output = reset_trim::evaluate_serializable_request(id, &text).map_err(failure)?;
    serde_json::to_string(&output).map_err(super::error)
}

/// Explicit owned RESET/TRIM input handle; every decision and output is freshly evaluated.
#[wasm_bindgen]
pub struct ResetTrimBatch {
    input: reset_trim::RetainedInput,
    current: Option<reset_trim::EvaluatedBatch>,
}
#[wasm_bindgen]
impl ResetTrimBatch {
    /// Check ordinary catalog availability before creating an empty history transport.
    #[wasm_bindgen(constructor)]
    pub fn new(id: &str) -> Result<ResetTrimBatch, JsValue> {
        reset_trim::ensure_available(id).map_err(failure)?;
        Ok(Self {
            input: Default::default(),
            current: None,
        })
    }
    /// Evaluate the full current JSON; only an identical last history token can reuse parsing.
    pub fn run(&mut self, id: &str, request: JsValue) -> Result<String, JsValue> {
        self.current = None;
        if let Err(error) = reset_trim::ensure_available(id) {
            self.input.clear();
            return Err(failure(error));
        }
        let text = match request.as_string() {
            Some(text) => text,
            None => {
                self.input.clear();
                return Err(failure(Error {
                    code: "shape",
                    path: String::new(),
                    sqlstate: None,
                }));
            }
        };
        let output = self
            .input
            .evaluate_serializable(id, &text)
            .map_err(failure)?;
        serde_json::to_string(&output).map_err(super::error)
    }
}

#[wasm_bindgen]
impl ResetTrimBatch {
    /// Evaluate explicit owned UTF-8 transport with the same fresh native evaluator.
    /// Availability precedes kind and UTF-8 decoding; caller byte storage is never retained.
    pub fn run_utf8(&mut self, id: &str, request: JsValue) -> Result<String, JsValue> {
        self.current = None;
        if let Err(error) = reset_trim::ensure_available(id) {
            self.input.clear();
            return Err(failure(error));
        }
        let shape = || {
            failure(Error {
                code: "shape",
                path: String::new(),
                sqlstate: None,
            })
        };
        let bytes = match request.dyn_into::<js_sys::Uint8Array>() {
            Ok(bytes) => bytes.to_vec(),
            Err(_) => {
                self.input.clear();
                return Err(shape());
            }
        };
        let text = match std::str::from_utf8(&bytes) {
            Ok(text) => text,
            Err(_) => {
                self.input.clear();
                return Err(shape());
            }
        };
        let output = self
            .input
            .evaluate_serializable(id, text)
            .map_err(failure)?;
        serde_json::to_string(&output).map_err(super::error)
    }
}
