//! Current-request admission, duplicate containers and captured-input ownership controls.
use super::{evaluate_request, ingress, RetainedInput, PROFILE_ID};
use serde_json::{json, Value};
const HISTORY: &str = r#"[{"equipment_id":"ahu","timestamp_utc":"2000-01-01T00:00:00Z","values":{"operating_status":1,"supply_fan_operating_status":1,"discharge_air_static_pressure":400,"discharge_air_static_pressure_reset_request_count":0}}]"#;
fn text(parameters: &str, history: &str) -> String {
    format!(
        r#"{{"profile_id":"{PROFILE_ID}","rule_id":"TRIM-1","poll_seconds":300,"parameters":{parameters},"history":{history}}}"#
    )
}
fn actual(input: &mut RetainedInput, id: &str, text: &str) -> Value {
    input
        .evaluate_serializable(id, text)
        .map(|output| serde_json::to_value(output).unwrap())
        .unwrap_or_else(|error| error.envelope())
}
fn equivalent(input: &mut RetainedInput, id: &str, text: &str) -> Value {
    let expected = evaluate_request(id, text).unwrap_or_else(|error| error.envelope());
    let output = actual(input, id, text);
    assert_eq!(
        serde_json::to_string(&output).unwrap(),
        serde_json::to_string(&expected).unwrap()
    );
    output
}
#[test]
fn parameters_and_all_metadata_are_fresh_and_refusals_release_history() {
    let id = "openfdd.trim-1";
    let mut input = RetainedInput::default();
    let on = equivalent(&mut input, id, &text(r#"{"confirm_min":0}"#, HISTORY));
    assert_eq!(on["timeline"][0]["confirmed"], 1);
    assert!(input.history.is_some());
    let off = equivalent(&mut input, id, &text(r#"{"confirm_min":60}"#, HISTORY));
    assert_eq!(off["timeline"][0]["confirmed"], 0);
    assert_eq!(
        equivalent(&mut input, id, &text(r#"{"duct_hi":500}"#, HISTORY))["timeline"][0]
            ["raw_fault"],
        0
    );
    for request in [
        text("false", HISTORY),
        text(r#"{"z":0,"a":0}"#, HISTORY),
        text(
            r#"{"duct_hi":{"$serde_json::private::Number":"1"}}"#,
            HISTORY,
        ),
        text("{}", HISTORY).replace("\"poll_seconds\":300", "\"poll_seconds\":0"),
        text("{}", HISTORY).replace(PROFILE_ID, "other"),
        text("{}", HISTORY).replace("TRIM-1", "RESET-1"),
        "not JSON".into(),
    ] {
        equivalent(&mut input, id, &request);
        assert!(
            input.history.is_none(),
            "failed replacement retained history"
        );
        equivalent(&mut input, id, &text("{}", HISTORY));
    }
    equivalent(&mut input, "other", &text("{}", HISTORY));
    assert!(input.history.is_none());
    equivalent(&mut input, id, &text("{}", HISTORY));
    input.clear();
    assert!(input.history.is_none());
}
#[test]
fn last_history_reuse_never_skips_earlier_duplicate_depth_or_current_key_order() {
    let id = "openfdd.trim-1";
    let mut input = RetainedInput::default();
    let valid = text("{}", HISTORY);
    equivalent(&mut input, id, &valid);
    let nested = format!("{}0{}", "[".repeat(128), "]".repeat(128));
    let duplicate = valid.replacen(
        "\"history\":",
        &format!("\"history\":{nested},\"history\":"),
        1,
    );
    assert_eq!(
        equivalent(&mut input, id, &duplicate),
        json!({"error":{"code":"shape","path":""}})
    );
    equivalent(&mut input, id, &valid);
    for history in [
        HISTORY.replace("\"operating_status\":1", "\"operating_status\":false"),
        HISTORY.replace(
            "\"operating_status\":1",
            r#""operating_status":{"$serde_json::private::Numb\u0065r":"1"}"#,
        ),
        HISTORY.replace("\"values\":", "\"values\":{\"z\":false},\"values\":"),
        HISTORY.replace(
            "\"operating_status\":1",
            "\"operating_status\":false,\"operating_status\":1",
        ),
        HISTORY.replace("ahu", "different-equipment"),
        HISTORY.replace("2000-01-01T00:00:00Z", "bad-clock"),
    ] {
        equivalent(&mut input, id, &text("{}", &history));
        equivalent(&mut input, id, &valid);
    }
    let duplicate_parameters = valid.replacen(
        "\"parameters\":{}",
        "\"parameters\":{\"z\":0},\"parameters\":{\"duct_hi\":false,\"confirm_min\":false}",
        1,
    );
    assert_eq!(
        equivalent(&mut input, id, &duplicate_parameters),
        json!({"error":{"code":"parameter_number","path":"/parameters/duct_hi"}})
    );
}
#[test]
fn history_is_owned_and_moved_without_a_per_call_tree_clone() {
    let mut first = text("{}", HISTORY);
    let mut parsed = ingress::parse_reusing(&first, None).unwrap();
    let pointer = parsed.value["history"].as_array().unwrap().as_ptr();
    let old = parsed.take_history();
    first.clear();
    first.push_str("caller replaced all bytes");
    let second = text(r#"{"confirm_min":60}"#, HISTORY);
    let parsed = ingress::parse_reusing(&second, old).unwrap();
    assert_eq!(
        pointer,
        parsed.value["history"].as_array().unwrap().as_ptr()
    );
    assert_eq!(parsed.value["parameters"]["confirm_min"], 60);
    assert_eq!(parsed.order.parameters, ["confirm_min"]);
    assert_eq!(parsed.order.roles[0][0], "operating_status");
}
