use oba_source_profile_harness::openfdd_profile::{evaluate, Input, Timestamp};
use serde_json::{json, Value};
use std::{collections::BTreeMap, fs, path::PathBuf};
fn fixture(number: u8) -> (Value, Input) {
    let root = &std::env::var_os("OBA_SOURCE_CORPUS_ROOT")
        .map(PathBuf::from)
        .unwrap_or_else(|| {
            PathBuf::from(env!("CARGO_MANIFEST_DIR"))
                .ancestors()
                .nth(3)
                .unwrap()
                .to_path_buf()
        })
        .join("rules/openfdd")
        .join(format!("fc{number}"));
    let card: Value =
        serde_json::from_str(&fs::read_to_string(root.join("card.yaml")).unwrap()).unwrap();
    let rows = 3;
    let columns = card["roles"]["required"]
        .as_array()
        .unwrap()
        .iter()
        .chain(card["roles"]["optional"].as_array().unwrap())
        .map(|v| {
            (
                v["name"].as_str().unwrap().to_string(),
                vec![Value::Null; rows],
            )
        })
        .collect::<BTreeMap<_, _>>();
    let mut input = Input {
        timestamps: vec![
            Timestamp::Utc("2026-01-01T00:00:00Z".into()),
            Timestamp::Utc("2026-01-01T00:01:00Z".into()),
            Timestamp::Utc("2026-01-01T00:02:00Z".into()),
        ],
        columns,
    };
    set(&mut input, "supply_fan_operating_status", json!(1));
    set(&mut input, "supply_fan_command", json!(1));
    set(&mut input, "operating_status", json!(1));
    if number == 1 {
        set(&mut input, "discharge_air_static_pressure", json!(100));
        set(
            &mut input,
            "discharge_air_static_pressure_setpoint",
            json!(250),
        );
        set(&mut input, "supply_fan_speed_command", json!(100));
    }
    (card, input)
}
fn set(input: &mut Input, key: &str, v: Value) {
    input
        .columns
        .insert(key.into(), vec![v; input.timestamps.len()]);
}
#[test]
fn public_canonical_params_reject_non_numbers() {
    let (card, input) = fixture(1);
    for value in [
        json!(true),
        json!("2"),
        Value::Null,
        json!(-1),
        json!(10000000),
    ] {
        let error =
            evaluate(&card, &input, Some(&json!({"confirmationSeconds":value}))).unwrap_err();
        assert_eq!(error.code, "invalid_parameter");
        assert_eq!(error.path, "/params/confirmationSeconds");
    }
    for value in [json!(false), json!([])] {
        assert_eq!(
            evaluate(&card, &input, Some(&value)).unwrap_err().code,
            "invalid_parameter"
        );
    }
    assert_eq!(
        evaluate(&card, &input, None).unwrap(),
        evaluate(&card, &input, Some(&Value::Null)).unwrap()
    );
}
#[test]
fn unknown_controls_and_bounds_refused() {
    let (card, input) = fixture(1);
    for params in [
        json!({"imaginary":0}),
        json!({"pollSeconds":0}),
        json!({"pollSeconds":86401}),
    ] {
        assert_eq!(
            evaluate(&card, &input, Some(&params)).unwrap_err().code,
            "invalid_parameter"
        );
    }
    let huge: Value =
        serde_json::from_str(&format!("{{\"confirmationSeconds\":{}}}", "9".repeat(401))).unwrap();
    assert_eq!(
        evaluate(&card, &input, Some(&huge)).unwrap_err().code,
        "invalid_parameter"
    );
}
#[test]
fn immutable_card_units_defaults_bounds_pipeline() {
    let (card, input) = fixture(1);
    for kind in 0..4 {
        let mut changed = card.clone();
        match kind {
            0 => changed["roles"]["required"][0]["unit"] = json!("kPa"),
            1 => changed["parameters"][0]["default"] = json!(999),
            2 => changed["parameters"][0]["max"] = json!(999999),
            _ => changed["pipeline"]["profile"]["sourceRuleId"] = json!("FC2"),
        };
        assert_eq!(
            evaluate(&changed, &input, None).unwrap_err().code,
            "invalid_card"
        );
    }
}
#[test]
fn required_shape_then_all_lengths_then_clock() {
    let (card, mut input) = fixture(1);
    input.timestamps[0] = Timestamp::Utc("invalid".into());
    input.columns.remove("discharge_air_static_pressure");
    assert_eq!(
        evaluate(&card, &input, None).unwrap_err().code,
        "missing_column"
    );
    set(&mut input, "discharge_air_static_pressure", json!(100));
    input.columns.insert("extra".into(), vec![]);
    assert_eq!(
        evaluate(&card, &input, None).unwrap_err().code,
        "invalid_input"
    );
    input.columns.remove("extra");
    assert_eq!(
        evaluate(&card, &input, None).unwrap_err().code,
        "invalid_timestamp"
    );
}
#[test]
fn lexical_clock_refusals_and_order() {
    let (card, input) = fixture(1);
    for stamp in [
        "2026-01-01T00:00:00.0000001Z",
        "2026-01-01T00:00:00",
        "2026-02-30T00:00:00Z",
        "2026-01-01T00:00:00.١Z",
    ] {
        let mut bad = input.clone();
        bad.timestamps[0] = Timestamp::Utc(stamp.into());
        assert!(evaluate(&card, &bad, None).is_err());
    }
    let mut duplicate = input.clone();
    duplicate.timestamps[1] = duplicate.timestamps[0].clone();
    assert_eq!(
        evaluate(&card, &duplicate, None).unwrap_err().code,
        "invalid_timestamp"
    );
}
#[test]
fn exact_microseconds_and_f64_transport_equal_utc() {
    let (card, input) = fixture(1);
    let params = json!({"confirmationSeconds":0});
    let expected = evaluate(&card, &input, Some(&params)).unwrap();
    let mut typed = input.clone();
    typed.timestamps = vec![
        Timestamp::Microseconds(1767225600000000),
        Timestamp::Microseconds(1767225660000000),
        Timestamp::Microseconds(1767225720000000),
    ];
    assert_eq!(evaluate(&card, &typed, Some(&params)).unwrap(), expected);
    typed.timestamps = vec![
        Timestamp::Seconds(1767225600.0),
        Timestamp::Seconds(1767225660.0),
        Timestamp::Seconds(1767225720.0),
    ];
    assert_eq!(evaluate(&card, &typed, Some(&params)).unwrap(), expected);
}
#[test]
fn typed_text_and_bool_role_cells_remain_missing() {
    let (card, input) = fixture(1);
    for value in [json!("100"), json!(true), Value::Null] {
        let mut missing = input.clone();
        set(&mut missing, "discharge_air_static_pressure", value);
        let result = evaluate(&card, &missing, Some(&json!({"confirmationSeconds":0}))).unwrap();
        assert_eq!(result["raw"], json!([false, false, false]));
        assert_eq!(result["summary"]["coveredSeconds"], json!(120.0));
    }
}
#[test]
fn status_precedence_and_optional_absence() {
    let (card, mut input) = fixture(1);
    let params = json!({"confirmationSeconds":0});
    input.columns.remove("supply_fan_operating_status");
    let result = evaluate(&card, &input, Some(&params)).unwrap();
    assert_eq!(result["raw"], json!([true, true, true]));
    set(&mut input, "supply_fan_operating_status", json!(0));
    assert_eq!(
        evaluate(&card, &input, Some(&params)).unwrap()["raw"],
        json!([false, false, false])
    );
}
#[test]
fn empty_is_explicit_no_data() {
    let (card, mut input) = fixture(1);
    input.timestamps.clear();
    for v in input.columns.values_mut() {
        v.clear();
    }
    let result = evaluate(&card, &input, None).unwrap();
    assert_eq!(result["summary"]["reason"], "no_data");
    assert!(result["sourceSummary"].is_null());
}
#[test]
fn source_float_overflow_refuses_not_healthy() {
    let (card, mut input) = fixture(8);
    set(&mut input, "discharge_air_temperature", json!(1e308));
    set(&mut input, "mixed_air_temperature", json!(-1e308));
    set(
        &mut input,
        "outdoor_air_intake_damper_position_command",
        json!(50),
    );
    set(&mut input, "cooling_valve_position_command", json!(0));
    let error = evaluate(
        &card,
        &input,
        Some(&json!({"pollSeconds":3600,"confirmationSeconds":0})),
    )
    .unwrap_err();
    assert_eq!(error.code, "float_overflow");
    assert_eq!(error.path, "/rows/0");
}
#[test]
fn wire_underflow_refuses_typed() {
    let (card, input) = fixture(1);
    let params = json!({"confirmationSeconds":f64::from_bits(1)});
    assert_eq!(
        evaluate(&card, &input, Some(&params)).unwrap_err().code,
        "invalid_parameter"
    );
}
#[test]
fn one_equipment_only() {
    let (card, mut input) = fixture(1);
    input.columns.insert(
        "equipment_id".into(),
        vec![json!("a"), json!("b"), json!("a")],
    );
    assert_eq!(
        evaluate(&card, &input, None).unwrap_err().code,
        "invalid_input"
    );
}

#[test]
fn actual_binary_refusals_are_structured_and_nonzero() {
    use std::{
        io::Write,
        process::{Command, Stdio},
    };
    let (card, input) = fixture(1);
    for kind in 0..6 {
        let mut card = card.clone();
        let mut input = input.clone();
        let mut params = json!({});
        match kind {
            0 => params = json!({"confirmationSeconds":true}),
            1 => params = json!({"confirmationSeconds":"2"}),
            2 => input.timestamps[0] = Timestamp::Utc("2026-01-01T00:00:00.0000001Z".into()),
            3 => {
                input.columns.remove("discharge_air_static_pressure");
            }
            4 => card["roles"]["required"][0]["unit"] = json!("kPa"),
            _ => params = json!({"imaginary":0}),
        }
        let request = json!({"card":card,"input":input,"params":params});
        let mut child = Command::new(env!("CARGO_BIN_EXE_oba-source-profile-harness"))
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .unwrap();
        child
            .stdin
            .take()
            .unwrap()
            .write_all(format!("{request}\n").as_bytes())
            .unwrap();
        let output = child.wait_with_output().unwrap();
        assert_eq!(output.status.code(), Some(2));
        let envelope: Value = serde_json::from_slice(&output.stdout).unwrap();
        assert!(envelope["error"]["code"].is_string());
        assert!(envelope["error"]["path"].is_string());
        assert!(envelope["error"]["message"].is_string());
        assert!(envelope.get("raw").is_none());
    }
}
