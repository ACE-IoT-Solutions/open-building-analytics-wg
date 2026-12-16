//! Additional local controls derive type refusals directly from the plain-JSON source ABI.
use super::{ingress, tests::response, PROFILE_ID};
use serde_json::{json, Value};
fn request(rule: &str, parameters: &str, values: Option<&str>) -> String {
    let history = values.map_or("[]".into(), |values| {
        format!(
            r#"[{{"equipment_id":"ahu","timestamp_utc":"2000-01-01T00:00:00Z","values":{values}}}]"#
        )
    });
    format!(
        r#"{{"profile_id":"{PROFILE_ID}","rule_id":"{rule}","poll_seconds":300,"parameters":{parameters},"history":{history}}}"#
    )
}
#[test]
fn known_numeric_fields_reject_all_object_and_array_payloads() {
    let payloads = [
        r#"{"$serde_json::private::Number":"1"}"#,
        r#"{"$serde_json::private::Number":{"$serde_json::private::Number":"1"}}"#,
        r#"{"nested":[{"$serde_json::private::Number":"1"}]}"#,
        r#"[{"$serde_json::private::Number":"1"}]"#,
    ];
    for payload in payloads {
        for (rule, parameter) in [
            ("RESET-1", "require_run_proof"),
            ("RESET-1", "reset_slope"),
            ("TRIM-1", "require_run_proof"),
            ("TRIM-1", "duct_hi"),
        ] {
            let parameters = format!(r#"{{"{parameter}":{payload}}}"#);
            assert_eq!(
                response(&request(rule, &parameters, None)),
                json!({"error":{"code":"parameter_number","path":format!("/parameters/{parameter}")}})
            );
        }
        for role in super::admission::ROLES {
            let values = format!(r#"{{"{role}":{payload}}}"#);
            assert_eq!(
                response(&request("RESET-1", "{}", Some(&values))),
                json!({"error":{"code":"role_number","path":format!("/history/0/values/{role}")}})
            );
        }
        let parameters =
            format!(r#"{{"require_operational_gate":{payload},"require_run_proof":0}}"#);
        assert_eq!(
            response(&request("RESET-1", &parameters, None)),
            json!({"timeline":[],"source_summary":[]})
        );
    }
}
#[test]
fn scalar_number_lexemes_keep_original_parser_numeric_behavior() {
    for token in [
        "-0.0",
        "9007199254740993",
        "1.0000000000000002",
        "1e9999",
        "5e-324",
        "1.00",
        "1E+2",
    ] {
        let (actual, _) = ingress::parse(token).unwrap();
        let original: Value = serde_json::from_str(token).unwrap();
        assert!(actual.is_number(), "{token}");
        assert_eq!(actual.to_string(), original.to_string(), "{token}");
        assert_eq!(
            actual.as_f64().map(f64::to_bits),
            original.as_f64().map(f64::to_bits),
            "{token}"
        );
    }
    for token in ["true", "false", "null", r#""1""#, "[]", "{}"] {
        let (actual, _) = ingress::parse(token).unwrap();
        assert!(!actual.is_number(), "{token}");
    }
    let (object, _) = ingress::parse(
        r#"{"$serde_json::private::Number":[{"$serde_json::private::Number":"1"}]}"#,
    )
    .unwrap();
    assert!(object.is_object());
    assert!(object["$serde_json::private::Number"].is_array());
    assert!(object["$serde_json::private::Number"][0].is_object());
}
#[test]
fn container_recursion_limit_matches_the_original_parser() {
    for depth in 124..=130 {
        let text = format!("{}0{}", "[".repeat(depth), "]".repeat(depth));
        assert_eq!(
            ingress::parse(&text).is_ok(),
            serde_json::from_str::<Value>(&text).is_ok(),
            "depth {depth}"
        );
    }
}
