//! Original schedule/runtime JSON transport with capability-first admission.
use oba_rules::schedule_runtime;
use wasm_bindgen::prelude::*;

/// Check native capability and fixed source binding without reading caller payload.
#[wasm_bindgen]
pub fn preflight_schedule_runtime(id: &str) -> String {
    match schedule_runtime::ensure_available(id) {
        Ok(()) => "{}".into(),
        Err(error) => error.envelope(None).to_string(),
    }
}

/// Evaluate original JSON text through the actual native batch core.
#[wasm_bindgen]
pub fn run_schedule_runtime(id: &str, request_json: JsValue) -> String {
    if let Err(error) = schedule_runtime::ensure_available(id) {
        return error.envelope(None).to_string();
    }
    let Some(raw) = request_json.as_string() else {
        return r#"{"profile":"openfdd-schedule-runtime-pg17.12-source-v1","ruleId":null,"error":{"kind":"request_shape","path":"","message":"Request must be strict JSON."}}"#.into();
    };
    match schedule_runtime::evaluate_request(id, &raw) {
        Ok(output) => output.to_string(),
        Err(error) => {
            let echo = oba_rules::json_transport::from_str(&raw).ok();
            let source = echo
                .as_ref()
                .and_then(|value| value.get("ruleId"))
                .and_then(serde_json::Value::as_str);
            error.envelope(source).to_string()
        }
    }
}
