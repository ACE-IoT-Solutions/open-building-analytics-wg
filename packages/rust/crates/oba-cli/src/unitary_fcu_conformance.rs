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
fn scoped_equal(actual: &Value, case: &Value) -> bool {
    let expected = &case["expected"];
    match case["scope"].as_str() {
        Some("scientific") => {
            let r = &actual["result"];
            equal(
                &json!({"policyId":r["policyId"],"raw":r["raw"],
                "unsuppressedConfirmed":r["unsuppressedConfirmed"],"confirmed":r["confirmed"],
                "summary":{"status":r["summary"]["status"],
                "activeSeconds":r["summary"]["activeSeconds"],
                "coveredSeconds":r["summary"]["coveredSeconds"],
                "faultSeconds":r["summary"]["faultSeconds"]}}),
                expected,
            )
        }
        Some("transport") if expected["kind"] == "admitted" => {
            actual.get("error").is_none()
                && actual.get("result").is_some()
                && actual.get("trace").is_some()
        }
        Some("transport") => equal(
            &json!({"code":actual["error"]["code"],
            "path":actual["error"]["path"]}),
            &json!({"code":expected["code"],"path":expected["path"]}),
        ),
        _ => equal(actual, expected),
    }
}
pub fn run(root: &Path, id: &str, runtime: &str) -> Result<Vec<Value>, Error> {
    oba_rules::unitary_fcu::ensure_available(id).map_err(|e| e.to_string())?;
    // Python is transport only: immutable independent full hand envelopes.
    let decoded = Command::new("python3")
        .arg(root.join("conformance/unitary_fcu.py"))
        .arg(root)
        .arg(id)
        .output()?;
    if !decoded.status.success() {
        return Err(format!(
            "FCU authority loader failed: {}",
            String::from_utf8_lossy(&decoded.stderr)
        )
        .into());
    }
    String::from_utf8(decoded.stdout)?
        .lines()
        .map(|line| {
            let case: Value = serde_json::from_str(line)?;
            let raw = case["request"].as_str().ok_or("Missing literal request")?;
            let actual = oba_rules::unitary_fcu::evaluate_request(id, raw);
            let pass = scoped_equal(&actual, &case);
            Ok(
                json!({"ruleId":id,"caseId":case["id"],"level":2,"pass":pass,
            "differences":if pass {vec![]}else{vec!["declared native FCU comparison scope differs"]},
            "implementationVersion":env!("CARGO_PKG_VERSION"),"runtimeVersion":runtime}),
            )
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn actual_unavailable_cards_refuse_before_authority_access() {
        for id in [
            "g36.fcu.fc01",
            "g36.fcu.fc02",
            "g36.fcu.fc03",
            "g36.fcu.fc04",
            "g36.fcu.fc05",
        ] {
            let error = run(Path::new("/not-an-existing-fcu-authority"), id, "test").unwrap_err();
            assert!(error.to_string().contains("not_implemented"));
        }
    }
    #[test]
    fn comparison_preserves_numeric_bits_and_boolean_kinds() {
        assert!(!equal(&json!(0.0), &json!(-0.0)));
        assert!(!equal(&json!(true), &json!(1)));
        assert!(!equal(&json!([1]), &json!([1, 2])));
        assert!(equal(&json!({"a": [1, null]}), &json!({"a": [1.0, null]})));
    }
}
