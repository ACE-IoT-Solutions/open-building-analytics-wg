//! Bit-preserving prepared transport and full raw-path equivalence controls.
use oba_rules::apar::{evaluate, AparInput, PreparedAparInput};
use serde_json::{json, Value};
use std::{
    collections::BTreeMap,
    fs,
    path::{Path, PathBuf},
};

fn root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../..")
}
fn case() -> Value {
    serde_json::from_slice(
        &fs::read(root().join("rules/apar/r25/vectors/fault/case.json")).unwrap(),
    )
    .unwrap()
}
fn params(case: &Value) -> BTreeMap<String, Value> {
    serde_json::from_value(case["params"].clone()).unwrap()
}
fn input(supply: Value) -> AparInput {
    AparInput {
        timestamps: vec![json!(0), json!(60)],
        columns: BTreeMap::from([
            ("ahu_occupied_operation_status".into(), vec![json!(1); 2]),
            ("apar_operating_mode".into(), vec![json!(1); 2]),
            ("discharge_air_temperature".into(), vec![supply; 2]),
            (
                "discharge_air_temperature_setpoint".into(),
                vec![json!(20); 2],
            ),
            ("equipment_id".into(), vec![json!("AHU-APAR"); 2]),
        ]),
    }
}
fn exact(a: &oba_rules::RuleOutput, b: &oba_rules::RuleOutput) {
    // Identical struct serialization also distinguishes -0.0 from +0.0.
    assert_eq!(
        serde_json::to_string(a).unwrap(),
        serde_json::to_string(b).unwrap()
    );
}

#[test]
fn finite_bits_and_typed_missing_are_identical() {
    let c = case();
    let mut values = vec![
        (json!(true), None),
        (json!("23"), None),
        (Value::Null, None),
        (json!({"value":23}), None),
        (serde_json::from_str("1e400").unwrap(), None),
    ];
    for value in [
        -0.0,
        0.0,
        f64::from_bits(1),
        -f64::from_bits(1),
        f64::MIN_POSITIVE,
        -f64::MIN_POSITIVE,
        f64::MAX,
        -f64::MAX,
        1e-5,
        23.0,
    ] {
        values.push((json!(value), Some(value.to_bits())));
    }
    for (value, expected_bits) in values {
        let raw = input(value);
        let prepared = PreparedAparInput::new(raw.clone());
        let a = evaluate("apar.r25", &raw, &params(&c), &c["aparBinding"]).unwrap();
        let b = prepared
            .evaluate("apar.r25", &params(&c), &c["aparBinding"])
            .unwrap();
        exact(&a, &b);
        assert_eq!(
            b.diagnostics["averagedSupplyAirTemperature"][0].map(f64::to_bits),
            expected_bits
        );
    }
}

#[test]
fn parameters_and_binding_are_fresh_and_owned_input_is_immutable() {
    let c = case();
    let mut raw = input(json!(23));
    let prepared = PreparedAparInput::new(raw.clone());
    let mut p = params(&c);
    assert_eq!(
        prepared
            .evaluate("apar.r25", &p, &c["aparBinding"])
            .unwrap()
            .raw,
        vec![Some(true); 2]
    );
    p.insert("temperatureAllowance".into(), json!(4));
    assert_eq!(
        prepared
            .evaluate("apar.r25", &p, &c["aparBinding"])
            .unwrap()
            .raw,
        vec![Some(false); 2]
    );
    p.insert("temperatureAllowance".into(), json!(2));
    raw.columns.get_mut("discharge_air_temperature").unwrap()[0] = json!(20);
    assert_eq!(
        prepared
            .evaluate("apar.r25", &p, &c["aparBinding"])
            .unwrap()
            .raw[0],
        Some(true)
    );
    assert_eq!(
        evaluate("apar.r25", &raw, &p, &c["aparBinding"])
            .unwrap()
            .raw[0],
        Some(false)
    );
    let mut alternatives = input(json!(23));
    alternatives
        .columns
        .insert("other_occupied".into(), vec![json!(0); 2]);
    let alternate = PreparedAparInput::new(alternatives.clone());
    let mut alternate_binding = c["aparBinding"].clone();
    alternate_binding["occupancyColumn"] = json!("other_occupied");
    let changed = alternate
        .evaluate("apar.r25", &p, &alternate_binding)
        .unwrap();
    assert_eq!(changed.raw, vec![None; 2]);
    exact(
        &changed,
        &evaluate("apar.r25", &alternatives, &p, &alternate_binding).unwrap(),
    );
    let mut wrong = c["aparBinding"].clone();
    wrong["equipmentId"] = json!("another");
    let error = prepared.evaluate("apar.r25", &p, &wrong).unwrap_err();
    assert_eq!(error.code, "equipment_identity_mismatch");
    assert_eq!(error.path, "/columns/equipment_id");
    p.insert("heatingTolerance".into(), json!(0.2));
    assert_eq!(
        prepared
            .evaluate("apar.r25", &p, &c["aparBinding"])
            .unwrap_err()
            .code,
        "invalid_configuration"
    );
}

#[test]
fn validation_and_error_priority_are_unchanged() {
    let c = case();
    let p = params(&c);
    let mut inputs = Vec::new();
    for time in [json!("0"), json!(true), Value::Null, json!(60)] {
        let mut v = input(json!(23));
        v.timestamps[0] = time;
        inputs.push(v);
    }
    let mut v = input(json!(23));
    v.columns
        .get_mut("discharge_air_temperature")
        .unwrap()
        .pop();
    inputs.push(v);
    let mut v = input(json!(23));
    v.columns.remove("discharge_air_temperature");
    inputs.push(v);
    let mut v = input(json!(23));
    v.columns.get_mut("equipment_id").unwrap()[0] = json!("01");
    inputs.push(v);
    let mut v = input(json!(23));
    v.timestamps[0] = json!("bad");
    v.columns.clear();
    inputs.push(v);
    for raw in inputs {
        let prepared = PreparedAparInput::new(raw.clone());
        let a = evaluate("apar.r25", &raw, &p, &c["aparBinding"]).unwrap_err();
        let b = prepared
            .evaluate("apar.r25", &p, &c["aparBinding"])
            .unwrap_err();
        assert_eq!(a, b);
        assert_eq!(
            prepared
                .evaluate("g36.fcu.fc01", &BTreeMap::new(), &Value::Null)
                .unwrap_err()
                .code,
            "not_implemented"
        );
        let mut bad = p.clone();
        bad.insert("unknown".into(), json!(true));
        let a = evaluate("apar.r25", &raw, &bad, &Value::Null).unwrap_err();
        let b = prepared
            .evaluate("apar.r25", &bad, &Value::Null)
            .unwrap_err();
        assert_eq!(a, b);
        assert_eq!(a.path, "/parameters/unknown");
    }
}

fn csv(path: &Path) -> AparInput {
    let text = fs::read_to_string(path).unwrap();
    let mut lines = text.lines();
    let headers: Vec<_> = lines.next().unwrap().split(',').collect();
    let mut columns: BTreeMap<String, Vec<Value>> = headers[1..]
        .iter()
        .map(|name| ((*name).into(), Vec::new()))
        .collect();
    let mut timestamps = Vec::new();
    for line in lines.filter(|l| !l.is_empty()) {
        let cells: Vec<_> = line.split(',').collect();
        assert_eq!(cells.len(), headers.len());
        let t = chrono::DateTime::parse_from_rfc3339(cells[0]).unwrap();
        timestamps.push(json!(
            t.timestamp() as f64 + f64::from(t.timestamp_subsec_nanos()) / 1e9
        ));
        for (name, cell) in headers[1..].iter().zip(&cells[1..]) {
            let value = if *name == "equipment_id" {
                json!(*cell)
            } else if cell.trim().is_empty() {
                Value::Null
            } else {
                cell.parse::<f64>()
                    .map(Value::from)
                    .unwrap_or_else(|_| json!(*cell))
            };
            columns.get_mut(*name).unwrap().push(value);
        }
    }
    AparInput {
        timestamps,
        columns,
    }
}

#[test]
fn all_351_frozen_cases_have_identical_full_outputs() {
    let mut count = 0;
    for rule in fs::read_dir(root().join("rules/apar")).unwrap() {
        let rule = rule.unwrap().path();
        let card: Value =
            serde_json::from_slice(&fs::read(rule.join("card.yaml")).unwrap()).unwrap();
        let id = card["id"].as_str().unwrap();
        for vector in fs::read_dir(rule.join("vectors")).unwrap() {
            let path = vector.unwrap().path();
            let c: Value =
                serde_json::from_slice(&fs::read(path.join("case.json")).unwrap()).unwrap();
            let raw = csv(&path.join("input.csv"));
            let prepared = PreparedAparInput::new(raw.clone());
            let a = evaluate(id, &raw, &params(&c), &c["aparBinding"]).unwrap();
            let b = prepared
                .evaluate(id, &params(&c), &c["aparBinding"])
                .unwrap();
            exact(&a, &b);
            count += 1;
        }
    }
    assert_eq!(count, 351);
}
