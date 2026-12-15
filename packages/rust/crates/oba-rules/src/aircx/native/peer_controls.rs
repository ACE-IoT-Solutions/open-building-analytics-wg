//! Hand-derived regression controls for Root's existing-contract peer clarifications.
use crate::aircx::native::{boundary, evidence, sensor::Sensors};
use serde_json::{json, Value};
fn requests() -> Value {
    serde_json::from_str(include_str!("../data/peer-control-inputs.json")).unwrap()
}
fn evaluate(r: &Value) -> Value {
    crate::aircx::native::evaluate_condition(
        r["conditionId"].as_str().unwrap(),
        &r["frame"],
        &r["aircx_binding"],
        r.get("parameters"),
    )
}
#[test]
fn unknown_air_proof_does_not_attempt_unused_parent_means() {
    let r = &requests()["air-proof-unknown-all-means-null"];
    let result = evaluate(r);
    assert_eq!(
        result["observationEligibility"][0]["unavailableCohortIds"],
        json!(["proof"])
    );
    assert_eq!(
        result["observationEligibility"][0]["reason"],
        "proof_unknown"
    );
    let mut off = r.clone();
    off["frame"]["rows"][0]["values"]["proof"] = json!(0);
    let result = evaluate(&off);
    assert_eq!(
        result["observationEligibility"][0]["parentEligibility"],
        "unknown"
    );
    assert_eq!(
        result["observationEligibility"][0]["reason"],
        "missing_evidence"
    );
    assert_eq!(
        result["observationEligibility"][0]["unavailableCohortIds"],
        json!(["dampers", "pressure", "reheat", "supply"])
    );
}
#[test]
fn expired_required_mixing_identity_persists_then_global_clear_removes_it() {
    let mut r = requests()["continued-expiry-downstream"].clone();
    let before = evaluate(&r);
    // Last qualifying mixing pass1800s; rows5700s/6000s have ages3900s/4200s.
    for index in [33, 34] {
        assert_eq!(
            before["observationEligibility"][index]["reason"],
            "sensor_stale"
        );
    }
    let mut off = r["frame"]["rows"]
        .as_array()
        .unwrap()
        .last()
        .unwrap()
        .clone();
    off["epochMicroseconds"] = json!("6300000000");
    off["values"]["proof"] = json!(0);
    r["frame"]["rows"].as_array_mut().unwrap().push(off.clone());
    off["epochMicroseconds"] = json!("6600000000");
    off["values"]["proof"] = json!(1);
    r["frame"]["rows"].as_array_mut().unwrap().push(off);
    let result = evaluate(&r);
    assert_eq!(
        result["observationEligibility"][36]["reason"],
        "sensor_unknown"
    );
    assert_eq!(
        result["observationEligibility"][36]["sensorPassAtMicros"]["mixing"],
        Value::Null
    );
}
#[test]
fn matching_mixing_pass_repairs_expired_identity() {
    let mut r = requests()["continued-expiry-downstream"].clone();
    let row = r["frame"]["rows"]
        .as_array()
        .unwrap()
        .last()
        .unwrap()
        .clone();
    // The2100..5700s bank clears at maximum span3600s;6000s seeds the next.
    // At7920s,6000s plus19 samples6300..7920s gives20 rows/span1920s.
    for i in 0..21 {
        let mut row = row.clone();
        row["epochMicroseconds"] = json!((6_300_000_000i64 + i * 90_000_000).to_string());
        r["frame"]["rows"].as_array_mut().unwrap().push(row);
    }
    let result = evaluate(&r);
    let last = result["observationEligibility"]
        .as_array()
        .unwrap()
        .last()
        .unwrap();
    assert_eq!(last["sensorQualification"], "qualified");
    assert_eq!(last["sensorPassAtMicros"]["mixing"], "7920000000");
    assert_eq!(last["reason"], "leaf_not_applicable");
}
#[test]
fn expired_open_is_required_only_while_open_and_closed_clear_is_not_repair() {
    let r = &requests()["continued-expiry-downstream"];
    let run = boundary::admit(
        r["conditionId"].as_str().unwrap(),
        &r["frame"],
        &r["aircx_binding"],
        r.get("parameters"),
    )
    .unwrap();
    let mut row = evidence::current(&run, 0).sample;
    row.tick = 3_600_000_001;
    row.means.insert("outdoorDamperCommand".into(), 100.0);
    let mut sensors = Sensors {
        mix_pass: Some(row.tick),
        open_pass: Some(0),
        ..Default::default()
    };
    let mut completed = vec![];
    let mut aborted = vec![];
    assert_eq!(
        sensors.update(&run, &row, &mut completed, &mut aborted).0,
        "sensor_stale"
    );
    row.tick += 1;
    assert_eq!(
        sensors.update(&run, &row, &mut completed, &mut aborted).0,
        "sensor_stale"
    );
    row.tick += 1;
    row.means.insert("outdoorDamperCommand".into(), 50.0);
    assert_eq!(
        sensors.update(&run, &row, &mut completed, &mut aborted).0,
        ""
    );
    row.tick += 1;
    row.means.insert("outdoorDamperCommand".into(), 100.0);
    assert_eq!(
        sensors.update(&run, &row, &mut completed, &mut aborted).0,
        "sensor_unknown"
    );
}
#[test]
fn schedule_accepts_only_finite_integral_numeric_minutes() {
    let r = &requests()["integral-json-minute-floats"];
    assert!(evaluate(r).get("error").is_none());
    for bad in [json!(true), json!(1.5), json!("1"), Value::Null] {
        let mut r = r.clone();
        r["aircx_binding"]["schedule"]["weekly"]["1"][0]["startMinute"] = bad;
        assert_eq!(evaluate(&r)["error"]["code"], "invalid_configuration");
    }
}
