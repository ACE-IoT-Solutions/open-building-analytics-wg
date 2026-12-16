//! Additive bounded transport for a complete current native result.
use super::{failure, reset_trim, JsValue, ResetTrimBatch};
use wasm_bindgen::{prelude::wasm_bindgen, JsCast};
fn error(code: &'static str, path: &str) -> JsValue {
    failure(reset_trim::Error {
        code,
        path: path.into(),
        sqlstate: None,
    })
}
fn number(value: &JsValue, minimum: f64, maximum: f64) -> Result<u64, JsValue> {
    let n = value
        .as_f64()
        .ok_or_else(|| error("invalid_window", "/window"))?;
    if !n.is_finite() || n.fract() != 0.0 || n < minimum || n > maximum {
        return Err(error("invalid_window", "/window"));
    }
    Ok(n as u64)
}
#[wasm_bindgen]
impl ResetTrimBatch {
    /// Drop only the current result, preserving the unadmitted input transport.
    pub fn invalidate_result(&mut self) {
        self.current = None;
    }
    /// Evaluate every row before validating the initial window, preserving text kinds.
    pub fn evaluate_view(
        &mut self,
        id: &str,
        request: JsValue,
        index: JsValue,
    ) -> Result<String, JsValue> {
        self.evaluate_view_request(id, request, index, false)
    }
    /// Copy the complete UTF-8 input and freshly evaluate every row before viewing it.
    pub fn evaluate_view_utf8(
        &mut self,
        id: &str,
        request: JsValue,
        index: JsValue,
    ) -> Result<String, JsValue> {
        self.evaluate_view_request(id, request, index, true)
    }
    /// Serialize the complete unchanged current result on demand.
    pub fn export_json(&self) -> Result<String, JsValue> {
        self.current
            .as_ref()
            .ok_or_else(|| error("stale_snapshot", "/token"))?
            .full_json()
            .map_err(failure)
    }
    /// Serialize original rows only; caller retains the original JS start metadata.
    pub fn window_json(
        &self,
        section: JsValue,
        start: JsValue,
        count: JsValue,
    ) -> Result<String, JsValue> {
        let output = self
            .current
            .as_ref()
            .ok_or_else(|| error("stale_snapshot", "/token"))?;
        let start = number(&start, 0.0, 9_007_199_254_740_991.0)?;
        let count = number(&count, 1.0, 200.0)?;
        let section = match section.as_string().as_deref() {
            Some("timeline") => reset_trim::OutputSection::Timeline,
            Some("source_summary") => reset_trim::OutputSection::SourceSummary,
            _ => return Err(error("worker_error", "")),
        };
        output
            .window_json(section, start, count as usize)
            .map_err(failure)
    }
}
impl ResetTrimBatch {
    fn evaluate_view_request(
        &mut self,
        id: &str,
        request: JsValue,
        index: JsValue,
        utf8: bool,
    ) -> Result<String, JsValue> {
        self.current = None;
        let result = (|| {
            reset_trim::ensure_available(id).map_err(failure)?;
            let text = if utf8 {
                let bytes = request
                    .dyn_into::<js_sys::Uint8Array>()
                    .map_err(|_| error("shape", ""))?
                    .to_vec();
                String::from_utf8(bytes).map_err(|_| error("shape", ""))?
            } else {
                request.as_string().ok_or_else(|| error("shape", ""))?
            };
            let complete = self.input.evaluate_complete(id, &text).map_err(failure)?;
            // Native errors precede invalid initial windows. Install only after all success.
            let start = number(&index, 0.0, 9_007_199_254_740_991.0)?;
            let view = complete.initial_view_json(start).map_err(failure)?;
            self.current = Some(complete);
            Ok(view)
        })();
        if result.is_err() {
            self.input.clear();
            self.current = None;
        }
        result
    }
}
