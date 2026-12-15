//! Expectations fixed before execution: at admitted slope100, OA=-MAX and SAT=MAX,
//! delta/prediction stay finite near -MAX, final SAT-prediction overflows. Exact
//! whole-batch refusal is22003. Proof/fan/NULL earlier CASE arms suppress it.
use super::kernel::response;
use serde_json::{json, Value};
fn row(values: Value) -> Value {
    json!({"equipment_id":"ahu","timestamp_utc":"2000-01-01T00:00:00Z","values":values})
}
fn request(history: Value) -> Value {
    json!({"profile_id":"openfdd-reset-trim-pg17.12-fixed-v1","rule_id":"RESET-1","poll_seconds":300,"parameters":{"reset_slope":100},"history":history})
}
fn danger() -> Value {
    json!({"operating_status":1,"supply_fan_operating_status":1,"discharge_air_temperature_setpoint":f64::MAX,"outdoor_air_intake_temperature":-f64::MAX})
}
#[test]
fn reached_overflow_is_atomic() {
    assert_eq!(
        response(&request(json!([row(danger())]))),
        json!({"error":{"code":"source_execution_error","path":"/history","sqlstate":"22003"}})
    );
}
#[test]
fn prior_case_arms_are_lazy() {
    for (key, value) in [
        ("operating_status", json!(0)),
        ("operating_status", Value::Null),
        ("supply_fan_operating_status", json!(0)),
        ("discharge_air_temperature_setpoint", Value::Null),
    ] {
        let mut values = danger();
        values[key] = value;
        let r = response(&request(json!([row(values)])));
        assert_eq!(r["timeline"][0]["raw_fault"], 0);
        assert!(r.get("error").is_none());
    }
    let mut values = danger();
    values
        .as_object_mut()
        .unwrap()
        .remove("supply_fan_operating_status");
    let r = response(&request(json!([row(values)])));
    assert_eq!(r["source_summary"][0]["fault_hours"], Value::Null);
    assert_eq!(r["timeline"][0]["raw_fault"], 0);
}
#[test]
fn all_admission_precedes_source_execution() {
    let r = response(&request(json!([row(danger()), {}])));
    assert_eq!(r["error"]["code"], "shape");
    assert!(r["error"].get("sqlstate").is_none());
}
