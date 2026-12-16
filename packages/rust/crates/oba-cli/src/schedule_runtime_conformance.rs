//! Shared source authority decoding and native exact-literal API execution.
use serde_json::{json, Value};
use std::{path::Path, process::Command};
type Error = Box<dyn std::error::Error>;
fn equal(a: &Value, e: &Value) -> bool {
    match (a, e) {
        (Value::Object(a), Value::Object(e)) => {
            a.len() == e.len() && e.iter().all(|(k, v)| a.get(k).is_some_and(|a| equal(a, v)))
        }
        (Value::Array(a), Value::Array(e)) => {
            a.len() == e.len() && a.iter().zip(e).all(|(a, e)| equal(a, e))
        }
        (Value::Number(a), Value::Number(e)) => {
            a.as_f64().map(f64::to_bits) == e.as_f64().map(f64::to_bits)
        }
        _ => a == e,
    }
}
pub fn run(root: &Path, id: &str, runtime: &str) -> Result<Vec<Value>, Error> {
    oba_rules::schedule_runtime::ensure_available(id)?;
    // Python is transport only: pinned original PG observations and frozen hand refusals.
    let decoded = Command::new("python3")
        .arg(root.join("conformance/schedule_runtime.py"))
        .arg(root)
        .arg(id)
        .output()?;
    if !decoded.status.success() {
        return Err(format!(
            "Schedule authority loader failed: {}",
            String::from_utf8_lossy(&decoded.stderr)
        )
        .into());
    }
    String::from_utf8(decoded.stdout)?
        .lines()
        .map(|line| {
            let case: Value = serde_json::from_str(line)?;
            let raw = case["request"].as_str().ok_or("Missing literal request")?;
            let actual =
                oba_rules::schedule_runtime::evaluate_request(id, raw).unwrap_or_else(|error| {
                    let echo = oba_rules::json_transport::from_str(raw).ok();
                    let source = echo
                        .as_ref()
                        .and_then(|v| v.get("ruleId"))
                        .and_then(Value::as_str);
                    error.envelope(source)
                });
            let pass = equal(&actual, &case["expected"]);
            Ok(
                json!({"ruleId":id,"caseId":case["id"],"level":2,"pass":pass,
            "differences":if pass {vec![]}else{vec!["full schedule/runtime response differs"]},
            "implementationVersion":env!("CARGO_PKG_VERSION"),"runtimeVersion":runtime}),
            )
        })
        .collect()
}
