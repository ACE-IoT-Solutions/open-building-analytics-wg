use super::*;
use serde_json::json;

#[test]
fn known_unavailable_and_unknown_precede_malformed_requests() {
    let definitions: Value = serde_json::from_str(include_str!("data/conditions.json")).unwrap();
    for id in definitions.as_object().unwrap().keys() {
        if crate::describe(id).is_err() {
            assert_eq!(preflight(id).unwrap_err().code, "not_implemented");
            let actual: Value = serde_json::from_str(&evaluate_json(id, "not-json")).unwrap();
            assert_eq!(actual["error"]["code"], "not_implemented");
        }
    }
    assert_eq!(preflight("unknown").unwrap_err().code, "unknown_rule");
}

#[test]
fn typed_completed_output_retains_only_ten_fields_and_native_priority() {
    let id = "aircx.air.low-sat";
    let binding = native::controls::binding(id, "airside");
    let frame = native::controls::empty_frame(&binding);
    let output = evaluate_admitted(id, &frame, None, &binding).unwrap();
    let serialized = serde_json::to_value(output).unwrap();
    assert_eq!(serialized.as_object().unwrap().len(), 10);
    for key in ["raw", "confirmed", "timeline", "summary", "sourceSummary"] {
        assert!(serialized.get(key).is_none());
    }
    assert_eq!(serialized["inputCount"], 0);
    assert_eq!(
        evaluate_admitted(id, &Value::Null, Some(&json!({"bad": 1})), &Value::Null)
            .unwrap_err()
            .path,
        "/binding"
    );
    assert_eq!(
        evaluate_admitted(id, &Value::Null, Some(&json!({"bad": 1})), &binding)
            .unwrap_err()
            .path,
        "/parameters/bad"
    );
}
