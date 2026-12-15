use super::*;
use serde_json::json;
fn binding(channel: &str) -> Value {
    let c = admission::Channel::select(channel).unwrap();
    let mut roles = serde_json::Map::new();
    for (key, column, unit) in c.roles() {
        roles.insert((*key).into(), json!({"column":column,"unit":unit}));
    }
    let (error, quantity, unit, structural) = match channel {
        "vpacc.airflow" => (
            "signed-flow-minus-active-target-v1",
            "volumeFlowRate",
            "m³/s",
            json!({"pressureIndependent":true}),
        ),
        "vpacc.zone-temperature" => (
            "zone-cold-negative-6994-eq5c-v1",
            "temperatureDifference",
            "K",
            json!({"usableHeating":true}),
        ),
        _ => (
            "closed-command-downstream-minus-upstream-v1",
            "temperatureDifference",
            "K",
            json!({"reheatInstalled":true,"dischargeSensorInstalled":true}),
        ),
    };
    json!({"policyId":POLICY,"channel":channel,"hardwareId":"box","structural":structural,
        "occupancyEncoding":{"kind":"boolean"},"roles":roles,
        "temperaturePair":{"kind":"own-reheat-path","description":"own selected path","servingAhuId":null},
        "calibration":{"hardwareId":"box","channel":channel,"errorDefinition":error,"quantity":quantity,"unit":unit,
            "cadenceSeconds":60,"mu":0,"sigma":1,"kPlus":0,"kMinus":0,"hPlus":1,"hMinus":1,
            "provenance":{"kind":"educational-hand-fixture","trainingInterval":"own fixture","estimator":"hand choices"}}})
}
fn frame(channel: &str, n: usize) -> Value {
    let c = admission::Channel::select(channel).unwrap();
    let mut columns = serde_json::Map::new();
    for (role, name, _) in c.roles() {
        columns.insert(
            (*name).into(),
            Value::Array(
                (0..n)
                    .map(|_| {
                        if *role == "occupied" {
                            json!(true)
                        } else {
                            json!(0)
                        }
                    })
                    .collect(),
            ),
        );
    }
    json!({"timestamps":(0..n).map(|i| i as u64 *60).collect::<Vec<_>>(),"equipment_ids":vec!["box";n],"columns":columns})
}
fn set(f: &mut Value, column: &str, i: usize, value: Value) {
    f["columns"][column][i] = value;
}
#[test]
fn current_observation_strict_crossing_and_endpoint_hold() {
    let mut f = frame("vpacc.airflow", 63);
    for i in 60..63 {
        set(&mut f, "terminal_air_volume_flow_rate", i, json!(1));
    }
    let r = evaluate_candidate("vpacc.airflow", &f, None, &binding("vpacc.airflow")).unwrap();
    assert_eq!(r["raw"][59], Value::Null);
    assert_eq!(r["raw"][60], false);
    assert_eq!(r["raw"][61], true);
    assert_eq!(r["raw"][62], true);
    assert_eq!(r["diagnostics"]["upperCusum"][62], 3.0);
    assert_eq!(r["diagnostics"]["upperCrossingCount"], 1);
    assert_eq!(r["diagnostics"]["validSampleCount"], 3);
    assert_eq!(r["summary"]["faultSeconds"], 60.0);
    assert_eq!(r["summary"]["coveredSeconds"], 120.0);
}
#[test]
fn finite_facts_survive_normalization_and_atomic_update_failures() {
    let mut f = frame("vpacc.airflow", 62);
    let mut b = binding("vpacc.airflow");
    b["calibration"]["mu"] = json!(-f64::MAX);
    set(&mut f, "terminal_air_volume_flow_rate", 60, json!(f64::MAX));
    let r = evaluate_candidate("vpacc.airflow", &f, None, &b).unwrap();
    assert_eq!(r["diagnostics"]["error"][60], json!(f64::MAX));
    assert!(r["diagnostics"]["normalizedScore"][60].is_null());
    assert_eq!(r["diagnostics"]["rowReason"][60], "arithmetic_unavailable");
    b["calibration"]["mu"] = json!(0);
    b["calibration"]["kMinus"] = json!(f64::MAX);
    let r = evaluate_candidate("vpacc.airflow", &f, None, &b).unwrap();
    assert_eq!(r["diagnostics"]["normalizedScore"][60], json!(f64::MAX));
    assert_eq!(r["diagnostics"]["upperCusum"][60], 0.0);
    assert_eq!(r["diagnostics"]["upperPeak"], 0.0);
}
#[test]
fn reheat_open_does_not_read_bad_temperatures() {
    let mut f = frame("vpacc.reheat-differential", 62);
    set(&mut f, "terminal_reheat_position_command", 60, json!(5));
    set(
        &mut f,
        "terminal_reheat_entering_air_temperature_reference",
        60,
        json!("missing"),
    );
    let r = evaluate_candidate(
        "vpacc.reheat-differential",
        &f,
        None,
        &binding("vpacc.reheat-differential"),
    )
    .unwrap();
    assert_eq!(r["raw"][60], false);
    assert_eq!(r["diagnostics"]["error"][60], 0.0);
    assert_eq!(
        r["diagnostics"]["resetReasons"][60],
        json!(["commanded_open_reset"])
    );
    assert!(r["diagnostics"]["rowReason"][60].is_null());
}
#[test]
fn cold_zone_sign_and_missing_channel_repair() {
    let mut f = frame("vpacc.zone-temperature", 64);
    set(&mut f, "zone_air_temperature", 60, json!(-2));
    set(&mut f, "zone_air_temperature", 61, Value::Null);
    set(&mut f, "zone_air_temperature", 62, json!(-2));
    let r = evaluate_candidate(
        "vpacc.zone-temperature",
        &f,
        None,
        &binding("vpacc.zone-temperature"),
    )
    .unwrap();
    assert_eq!(r["diagnostics"]["lowerCusum"][60], -2.0);
    assert_eq!(r["diagnostics"]["lowerCusum"][61], 0.0);
    assert_eq!(r["diagnostics"]["lowerCusum"][62], -2.0);
    assert_eq!(r["diagnostics"]["lowerCrossingCount"], 2);
    assert_eq!(r["diagnostics"]["occupiedState"][62], "ready");
}
#[test]
fn admission_priority_and_structural_shortcircuit() {
    let mut b = binding("vpacc.airflow");
    b["structural"]["pressureIndependent"] = json!(false);
    b["roles"] = Value::Null;
    b["calibration"] = json!("ignored");
    let r = evaluate_candidate("vpacc.airflow", &Value::Null, None, &b).unwrap();
    assert_eq!(r["summary"]["reason"], "structural_unavailable");
    let e = evaluate_candidate(
        "vpacc.airflow",
        &Value::Null,
        Some(&json!({"coverageFloor":2})),
        &b,
    )
    .unwrap_err();
    assert_eq!(e.path, "/params/coverageFloor");
    assert_eq!(
        evaluate_candidate("other", &Value::Null, Some(&json!(false)), &b)
            .unwrap_err()
            .code,
        "unknown_rule"
    );
}
#[test]
fn numeric_tokens_defer_overflow_and_allow_signed_underflow() {
    let mut f = frame("vpacc.airflow", 62);
    let overflow: Value = serde_json::from_str("1e999").unwrap();
    set(&mut f, "terminal_air_volume_flow_rate", 0, overflow.clone());
    set(&mut f, "terminal_air_volume_flow_rate", 60, overflow);
    let r = evaluate_candidate("vpacc.airflow", &f, None, &binding("vpacc.airflow")).unwrap();
    assert_eq!(r["diagnostics"]["rowReason"][0], "occupied_warmup");
    assert_eq!(r["diagnostics"]["rowReason"][60], "missing_required_input");
    let tiny: Value = serde_json::from_str("-1e-999").unwrap();
    assert_eq!(finite(&tiny).unwrap().to_bits(), (-0.0_f64).to_bits());
    assert!(serde_json::from_str::<Value>("NaN").is_err());
}
#[test]
fn exact_fractional_full_calendar_clock_and_gap_destination() {
    let first = approved::clock::parse_utc("0001-01-01T00:00:00,000001Z").unwrap();
    assert!(approved::clock::parse_utc("9999-12-31T23:59:59.999999000Z").is_ok());
    assert!(approved::clock::parse_utc("2026-01-01T00:00:00.0000001Z").is_err());
    let mut f = frame("vpacc.airflow", 2);
    f["timestamps"] = json!(["0001-01-01T00:00:00.000001Z", "0001-01-01T00:02:00.000001Z"]);
    let r = evaluate_candidate("vpacc.airflow", &f, None, &binding("vpacc.airflow")).unwrap();
    assert_eq!(r["summary"]["activeSeconds"], 0.0);
    assert_eq!(
        r["diagnostics"]["resetReasons"][1],
        json!(["clock_gap", "occupied_warmup"])
    );
    assert!(first < 0);
}
#[test]
fn header_container_and_qualified_pair_first_failures() {
    let b = binding("vpacc.airflow");
    let e = evaluate_candidate("vpacc.airflow", &json!({}), None, &b).unwrap_err();
    assert_eq!(
        (e.code, e.path.as_str()),
        ("missing_column", "/frame/columns")
    );
    let e = evaluate_candidate("vpacc.airflow", &json!({"columns":[]}), None, &b).unwrap_err();
    assert_eq!(
        (e.code, e.path.as_str()),
        ("invalid_configuration", "/frame/columns")
    );
    let mut b = binding("vpacc.reheat-differential");
    b["temperaturePair"]["kind"] = json!("qualified-serving-AHU-approximation");
    let e = evaluate_candidate("vpacc.reheat-differential", &Value::Null, None, &b).unwrap_err();
    assert_eq!(e.path, "/vpaccBinding/temperaturePair/servingAhuId");
    b["temperaturePair"]["servingAhuId"] = json!("serving-AHU");
    b["temperaturePair"]["description"] = json!("   ");
    let e = evaluate_candidate("vpacc.reheat-differential", &Value::Null, None, &b).unwrap_err();
    assert_eq!(e.path, "/vpaccBinding/temperaturePair/description");
}
#[test]
fn positive_coverage_is_exhaustive_and_endpoint_does_not_hold() {
    let mut f = frame("vpacc.airflow", 63);
    set(&mut f, "terminal_air_volume_flow_rate", 61, Value::Null);
    set(&mut f, "terminal_air_volume_flow_rate", 62, json!(2));
    let r = evaluate_candidate(
        "vpacc.airflow",
        &f,
        Some(&json!({"coverageFloor":1})),
        &binding("vpacc.airflow"),
    )
    .unwrap();
    assert_eq!(r["raw"][62], true);
    assert_eq!(r["summary"]["faultSeconds"], 0.0);
    assert_eq!(r["summary"]["coveredSeconds"], 60.0);
    assert_eq!(r["summary"]["reason"], "insufficient_coverage");
    assert_eq!(r["diagnostics"]["upperCrossingCount"], 1);
}
