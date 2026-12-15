//! Source-derived expectations frozen before this module is run:
//! TRIM constant raw1 at times0,5,10s, confirm.1min=6s: holds5,5,0;
//! elapsed5,10,10; confirmed0,1,1. Fault5/covered10/active10 seconds.
//! Proof threshold is strict>.05; gate enabled at>=.5; fan stop threshold<=.05.
use super::kernel::response;
use serde_json::{json, Value};
fn request(params: Value, rows: Value) -> Value {
    json!({"profile_id":"openfdd-reset-trim-pg17.12-fixed-v1","rule_id":"TRIM-1","poll_seconds":300,"parameters":params,"history":rows})
}
fn row(second: u8, proof: Value, fan: Value) -> Value {
    json!({"equipment_id":"ahu","timestamp_utc":format!("2000-01-01T00:00:{second:02}Z"),"values":{"operating_status":proof,"supply_fan_operating_status":fan,"discharge_air_static_pressure":400,"discharge_air_static_pressure_reset_request_count":0}})
}
#[test]
fn restore_original_order_and_current_confirmation_only() {
    let r = response(&request(
        json!({"confirm_min":0.1}),
        json!([
            row(10, json!(1), Value::Null),
            row(0, json!(1), Value::Null),
            row(5, json!(1), Value::Null)
        ]),
    ));
    for (index, seconds, confirmed) in [(0, 10.0, 1), (1, 5.0, 0), (2, 10.0, 1)] {
        assert_eq!(
            r["timeline"][index]["streak_elapsed"].as_f64(),
            Some(seconds)
        );
        assert_eq!(r["timeline"][index]["confirmed"], confirmed);
    }
    assert_eq!(
        r["source_summary"][0]["fault_hours"],
        "0.00138888888888888889"
    );
    assert_eq!(
        r["source_summary"][0]["covered_hours"],
        "0.00277777777777777778"
    );
    assert_eq!(r["source_summary"][0]["fault_pct"], "50.0000000000000000");
}
#[test]
fn strict_operating_and_fan_thresholds() {
    for (gate, proof, fan, raw, active) in [
        (0.5, 0.05, Value::Null, 0, 0),
        (0.499, 0.05, Value::Null, 1, 1),
        (0.5, 0.05000000000000001, Value::Null, 1, 1),
        (0.5, 1.0, json!(0.05), 0, 1),
        (0.5, 1.0, json!(0.05000000000000001), 1, 1),
    ] {
        let r = response(&request(
            json!({"require_run_proof":gate}),
            json!([row(0, json!(proof), fan)]),
        ));
        assert_eq!(r["timeline"][0]["raw_fault"], raw);
        assert_eq!(r["timeline"][0]["proof_active"], active);
    }
}
