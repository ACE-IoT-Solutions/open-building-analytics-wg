use super::*;
use serde_json::json;
fn binding(id: usize) -> Value {
    let meta = config::metadata(id);
    let mut roles = serde_json::Map::new();
    for role in meta["registry"]["required_roles"]
        .as_array()
        .unwrap()
        .iter()
        .chain(meta["registry"]["optional_roles"].as_array().unwrap())
    {
        roles.insert(role.as_str().unwrap().into(), role.clone());
    }
    let mut b = json!({"equipmentId":"01","sourceRoleColumns":roles,"resolvedProofProvenance":{"role":"operating_status","basis":"unit assertion"}});
    if id == 3 || id == 6 {
        b["weatherAssociation"] =
            json!({"siteId":"site","historyEquipmentId":"01","source":"unit"});
    }
    if id == 5 {
        b["preheatCoilBinding"] = json!({"coilId":"coil","heatingCommandRole":"heating_valve_position_command","leavingAirTemperatureRole":"preheat_heating_coil_outlet_air_temperature","sameCoil":true,"evidenceRef":"unit"});
    }
    b
}
#[test]
fn all_default_configs_and_empty_qualification() {
    for id in 1..=6 {
        let b = binding(id);
        let mut cols = serde_json::Map::new();
        for role in b["sourceRoleColumns"].as_object().unwrap().keys() {
            cols.insert(role.clone(), json!([]));
        }
        let r = evaluate_candidate(
            &format!("openfdd.econ-{id}"),
            &json!({"timestamps":[],"columns":cols}),
            None,
            &b,
            None,
        )
        .unwrap();
        assert_eq!(r["summary"]["reason"], "no_data");
        assert!(r["sourceSummary"].is_null());
        assert_eq!(r.as_object().unwrap().len(), 5);
    }
}
#[test]
fn parameter_precedence_and_alias() {
    let meta = config::metadata(2);
    let p = config::params(
        &meta,
        Some(&json!({"require_operational_gate":"ignored","require_run_proof":0.25})),
    )
    .unwrap();
    assert!(!p.proof);
    let e = evaluate_candidate(
        "wrong",
        &Value::Null,
        Some(&json!(false)),
        &Value::Null,
        None,
    )
    .unwrap_err();
    assert_eq!(e.code, "unknown_rule");
    let e = evaluate_candidate(
        "openfdd.econ-5",
        &Value::Null,
        Some(&json!(false)),
        &Value::Null,
        None,
    )
    .unwrap_err();
    assert_eq!(e.code, "invalid_parameter");
    let e = config::params(
        &meta,
        Some(&json!({"confirmationSeconds":f64::from_bits(1)})),
    )
    .err()
    .unwrap();
    assert_eq!(e.path, "/params/confirmationSeconds");
}
#[test]
fn scalar_utc_literals_and_numeric() {
    assert_eq!(
        clock::parse_utc("2026-01-01T00:00:00.000001Z").unwrap(),
        1_767_225_600_000_001
    );
    assert!(clock::parse_utc("2026-01-01T00:00:00.000001001Z").is_err());
    assert_eq!(literals::Literal::from_f64(1e-5).unwrap().text, "1e-05");
    assert_eq!(
        numeric::Numeric::parse("300.000000")
            .unwrap()
            .div(&numeric::Numeric::parse("3600.0").unwrap())
            .unwrap()
            .text(),
        "0.08333333333333333333"
    );
}
#[test]
fn variablewise_max_and_asof() {
    let f = frame::decode(
        &json!({"timestamps":[300,0,0],"columns":{frame::DB:[null,10,12],frame::DP:[9,5,null]}}),
        None,
    )
    .unwrap();
    let w = frame::Weather::new(Some(f));
    assert_eq!(w.at(frame::DB, 300_000_000), Some(12.0));
    assert_eq!(w.at(frame::DP, 300_000_000), Some(9.0));
    assert_eq!(w.at(frame::DB, 1_500_000_001), None);
}
#[test]
fn hand_scalar_predicate_and_lazy_overflow() {
    let mut cols = std::collections::BTreeMap::new();
    for (r, v) in [
        ("mixed_air_temperature", f64::MAX),
        ("return_air_temperature", -f64::MAX),
        ("outdoor_air_intake_temperature", 10.0),
    ] {
        cols.insert(r.into(), vec![Some(v)]);
    }
    let f = frame::Frame {
        ticks: vec![0],
        columns: cols,
    };
    let w = frame::Weather::new(None);
    let p = config::params(&config::metadata(4), None).unwrap();
    let r = kernel::run(4, &f, &w, &p).unwrap();
    assert_eq!(r["raw"], json!([false]));
    let mut f = f;
    f.columns
        .insert("supply_fan_command".into(), vec![Some(1.0)]);
    f.columns.insert("operating_status".into(), vec![Some(1.0)]);
    let p = config::params(&config::metadata(4), Some(&json!({"pollSeconds":600}))).unwrap();
    assert_eq!(
        kernel::run(4, &f, &w, &p).unwrap_err().code,
        "source_execution_error"
    );
}
