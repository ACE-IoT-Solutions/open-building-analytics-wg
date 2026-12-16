use super::kernel::{evaluate_request, response};
use serde_json::{json, Value};
fn request(rule: &str, params: Value, history: Value) -> Value {
    json!({"profile_id":"openfdd-reset-trim-pg17.12-fixed-v1","rule_id":rule,"poll_seconds":300,"parameters":params,"history":history})
}
fn row(time: &str, values: Value) -> Value {
    json!({"equipment_id":"ahu","timestamp_utc":time,"values":values})
}
fn two(gap: &str) -> Value {
    json!([
        row(
            "2000-01-01T00:00:00Z",
            json!({"discharge_air_static_pressure":400,"discharge_air_static_pressure_reset_request_count":0})
        ),
        row(
            gap,
            json!({"discharge_air_static_pressure":400,"discharge_air_static_pressure_reset_request_count":0})
        )
    ])
}
#[test]
fn empty_and_exact_max() {
    assert_eq!(
        response(&request("TRIM-1", json!({}), json!([]))),
        json!({"timeline":[],"source_summary":[]})
    );
    let r = response(&request(
        "TRIM-1",
        json!({"require_run_proof":0}),
        two("2000-01-01T01:00:00Z"),
    ));
    assert_eq!(r["timeline"][0]["held_seconds"].as_f64(), Some(3600.0));
    assert_eq!(r["timeline"][0]["confirmed"], 1);
    assert_eq!(r["timeline"][1]["confirmed"], 1);
    assert_eq!(
        r["source_summary"][0],
        json!({"equipment_id":"ahu","fault_hours":"1.00000000000000000000","covered_hours":"1.00000000000000000000","active_hours":"1.00000000000000000000","fault_pct":"100.0000000000000000"})
    );
}
#[test]
fn long_gap() {
    let r = response(&request(
        "TRIM-1",
        json!({"require_run_proof":0}),
        two("2000-01-01T01:00:00.000001Z"),
    ));
    assert_eq!(r["timeline"][0]["gap_after"], 1);
    assert_eq!(r["timeline"][1]["confirmed"], 0);
    assert_eq!(
        r["source_summary"][0]["covered_hours"],
        "0.00000000000000000000"
    );
    assert_eq!(r["source_summary"][0]["fault_pct"], "0.0");
}
#[test]
fn fan_and_global_skip() {
    let rows = json!([row("2000-01-01T00:00:00Z", json!({}))]);
    let reset = response(&request(
        "RESET-1",
        json!({"require_run_proof":0}),
        rows.clone(),
    ));
    assert_eq!(reset["source_summary"][0]["fault_hours"], Value::Null);
    assert_eq!(reset["source_summary"][0]["covered_hours"], "0.0");
    let stopped = response(&request(
        "RESET-1",
        json!({"require_run_proof":0}),
        json!([row(
            "2000-01-01T00:00:00Z",
            json!({"supply_fan_operating_status":0,"supply_fan_command":1})
        )]),
    ));
    assert_eq!(stopped["timeline"][0]["raw_fault"], 0);
    assert_eq!(stopped["timeline"][0]["proof_active"], 1);
    assert_eq!(
        stopped["source_summary"][0]["active_hours"],
        "0.00000000000000000000"
    );
    let trim = response(&request("TRIM-1", json!({}), rows));
    assert_eq!(trim["source_summary"][0]["fault_pct"], Value::Null);
}
#[test]
fn normalized_precedence() {
    let p: Value =
        serde_json::from_str(r#"{"require_operational_gate":1e1000,"require_run_proof":0}"#)
            .unwrap();
    assert!(evaluate_request(&request("TRIM-1", p, json!([]))).is_ok());
    let error = evaluate_request(&request(
        "TRIM-1",
        json!({"require_operational_gate":true}),
        json!([]),
    ))
    .unwrap_err();
    assert_eq!(
        (error.code, error.path.as_str()),
        ("parameter_number", "/parameters/require_run_proof")
    );
    let p = serde_json::from_str(
        r#"{"bogus":0,"startup_delay_min":0,"minimum_active_coverage_pct":0}"#,
    )
    .unwrap();
    assert_eq!(
        evaluate_request(&request("TRIM-1", p, json!([])))
            .unwrap_err()
            .path,
        "/parameters/minimum_active_coverage_pct"
    );
    for (p, code) in [
        (r#"{"bogus":0,"confirm_min":false}"#, "unknown_parameter"),
        (r#"{"confirm_min":false,"bogus":0}"#, "parameter_number"),
    ] {
        let text = format!(
            r#"{{"profile_id":"openfdd-reset-trim-pg17.12-fixed-v1","rule_id":"TRIM-1","poll_seconds":300,"parameters":{p},"history":[]}}"#
        );
        assert_eq!(super::tests::response(&text)["error"]["code"], code);
    }
}
#[test]
fn rows_and_clock() {
    let a = row("2000-01-01T00:00:00Z", json!({}));
    let b = row("2000-01-01T00:00:00.000000Z", json!({}));
    assert_eq!(
        evaluate_request(&request("TRIM-1", json!({}), json!([a.clone(), b.clone()])))
            .unwrap_err()
            .code,
        "duplicate_timestamp"
    );
    assert_eq!(
        evaluate_request(&request("TRIM-1", json!({}), json!([a, b, {}])))
            .unwrap_err()
            .code,
        "shape"
    );
    for (time, ok) in [
        ("1900-02-29T00:00:00Z", false),
        ("2000-02-29T00:00:00Z", true),
    ] {
        assert_eq!(
            evaluate_request(&request("TRIM-1", json!({}), json!([row(time, json!({}))]))).is_ok(),
            ok
        );
    }
    let r = response(&request(
        "TRIM-1",
        json!({"require_run_proof":0}),
        two("2000-01-01T00:00:00.000001Z"),
    ));
    assert_eq!(r["timeline"][0]["held_seconds"].as_f64(), Some(0.000001));
    let negative = row(
        "2000-01-01T00:00:00Z",
        json!({"discharge_air_static_pressure_reset_request_count":-1}),
    );
    assert_eq!(
        evaluate_request(&request("TRIM-1", json!({}), json!([negative])))
            .unwrap_err()
            .code,
        "request_count"
    );
}
#[test]
fn reset_source_expression() {
    for (sat, raw) in [(11.111111, 0), (20.0, 1)] {
        let r = response(&request(
            "RESET-1",
            json!({"require_run_proof":0}),
            json!([row(
                "2000-01-01T00:00:00Z",
                json!({"supply_fan_command":1,"discharge_air_temperature_setpoint":sat,"outdoor_air_intake_temperature":18.333333})
            )]),
        ));
        assert_eq!(r["timeline"][0]["raw_fault"], raw);
    }
}
