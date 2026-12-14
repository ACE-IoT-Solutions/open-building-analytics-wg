//! Isolated candidate admission against pre-authored APAR vectors.

use oba_rules::{apar, Inputs, Summary};

use apar::{evaluate, AparInput};
use serde_json::{json, Value};
use std::{collections::BTreeMap, fs, path::PathBuf};

fn repository() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../..")
}

#[test]
fn public_errors_escape_dynamic_json_pointer_segments_before_input() {
    let case: Value = serde_json::from_slice(
        &fs::read(repository().join("rules/apar/r25/vectors/fault/case.json")).unwrap(),
    )
    .unwrap();
    let mut params: BTreeMap<String, Value> =
        serde_json::from_value(case["params"].clone()).unwrap();
    let input = AparInput {
        timestamps: vec![],
        columns: BTreeMap::new(),
    };
    params.insert("a/b~c".into(), json!(1));
    let error = evaluate("apar.r25", &input, &params, &case["aparBinding"]).unwrap_err();
    assert_eq!(error.code, "invalid_configuration");
    assert_eq!(error.path, "/parameters/a~1b~0c");
    params.remove("a/b~c");
    let mut binding = case["aparBinding"].clone();
    binding["a/b~c"] = json!(1);
    let error = evaluate("apar.r25", &input, &params, &binding).unwrap_err();
    assert_eq!(error.code, "invalid_configuration");
    assert_eq!(error.path, "/a~1b~0c");
}

fn csv_input(path: &std::path::Path) -> AparInput {
    let text = fs::read_to_string(path).unwrap();
    let mut lines = text.lines();
    let header: Vec<_> = lines.next().unwrap().split(',').collect();
    let mut timestamps = Vec::new();
    let mut columns: BTreeMap<String, Vec<Value>> = header[1..]
        .iter()
        .map(|name| ((*name).to_owned(), Vec::new()))
        .collect();
    for line in lines.filter(|line| !line.is_empty()) {
        let cells: Vec<_> = line.split(',').collect();
        assert_eq!(
            cells.len(),
            header.len(),
            "Fixture must be a plain unquoted numeric CSV"
        );
        let time = chrono::DateTime::parse_from_rfc3339(cells[0]).unwrap();
        timestamps.push(json!(
            time.timestamp() as f64 + f64::from(time.timestamp_subsec_nanos()) / 1e9
        ));
        for (name, cell) in header[1..].iter().zip(&cells[1..]) {
            let value = if *name == "equipment_id" {
                Value::String((*cell).to_owned())
            } else if cell.trim().is_empty() {
                Value::Null
            } else {
                cell.parse::<f64>()
                    .map(Value::from)
                    .unwrap_or_else(|_| Value::String((*cell).to_owned()))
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
fn all_frozen_apar_cases() {
    let root = repository();
    let mut rules: Vec<_> = fs::read_dir(root.join("rules/apar"))
        .unwrap()
        .map(|entry| entry.unwrap().path())
        .collect();
    rules.sort();
    let mut count = 0;
    let mut captures = Vec::new();
    for rule in rules {
        let card: Value =
            serde_json::from_slice(&fs::read(rule.join("card.yaml")).unwrap()).unwrap();
        let id = card["id"].as_str().unwrap();
        let mut vectors: Vec<_> = fs::read_dir(rule.join("vectors"))
            .unwrap()
            .map(|entry| entry.unwrap().path())
            .collect();
        vectors.sort();
        for vector in vectors {
            let case: Value =
                serde_json::from_slice(&fs::read(vector.join("case.json")).unwrap()).unwrap();
            let expected: Value =
                serde_json::from_slice(&fs::read(vector.join("expected.json")).unwrap()).unwrap();
            let parameters: BTreeMap<String, Value> =
                serde_json::from_value(case["params"].clone()).unwrap();
            let input = csv_input(&vector.join("input.csv"));
            let output = evaluate(id, &input, &parameters, &case["aparBinding"])
                .unwrap_or_else(|error| panic!("{id}/{}: {error}", case["id"]));
            let raw: Vec<Option<bool>> = serde_json::from_value(expected["raw"].clone()).unwrap();
            let confirmed: Vec<Option<bool>> =
                serde_json::from_value(expected["confirmed"].clone()).unwrap();
            let summary: Summary = serde_json::from_value(expected["summary"].clone()).unwrap();
            assert_eq!(output.raw, raw, "{id}/{} raw", case["id"]);
            assert_eq!(output.confirmed, confirmed, "{id}/{} confirmed", case["id"]);
            assert_eq!(output.summary, summary, "{id}/{} summary", case["id"]);
            assert_eq!(output.timeline.timestamps.len(), input.timestamps.len());
            assert_eq!(output.timeline.raw, output.raw);
            assert_eq!(output.timeline.confirmed, output.confirmed);
            captures.push(json!({"ruleId":id,"caseId":case["id"],"output":output}));
            count += 1;
        }
    }
    assert_eq!(count, 351);
    if let Ok(path) = std::env::var("OBA_APAR_CAPTURE") {
        fs::write(path, serde_json::to_vec(&captures).unwrap()).unwrap();
    }
}

fn supplied_binding(mode_column: &str, command_role: &str, heating: bool) -> Value {
    let mut commands = serde_json::Map::new();
    commands.insert(
        if heating {
            "heatingColumn"
        } else {
            "coolingColumn"
        }
        .into(),
        json!(command_role),
    );
    json!({"classifierId":"oba-apar-context-v1","equipmentId":"AHU-A","topology":"single-duct-hydronic-ahu","occupancyColumn":"occupied","tolerances":{"heating":0.02,"cooling":0.02,"mixing":0.02},"commands":commands,"mode":{"kind":"supplied","column":mode_column,"provenance":{"classifierId":"oba-apar-context-v1","policyId":"oba-apar-table-v1","tolerances":{"heating":0.02,"cooling":0.02,"mixing":0.02}}}})
}

#[test]
fn independent_conjunction_overflow_controls() {
    let controls: Value = serde_json::from_slice(
        &fs::read(
            repository().join("docs/evidence/apar-rust-candidate/boolean-controls/controls.json"),
        )
        .unwrap(),
    )
    .unwrap();
    let mut count = 0;
    for control in controls["controls"].as_array().unwrap() {
        let id = control["ruleId"].as_str().unwrap();
        let heating = id == "apar.r03";
        let role = if heating {
            "heating_valve_position_command"
        } else {
            "cooling_valve_position_command"
        };
        let raw = &control["input"];
        let input = AparInput {
            timestamps: raw["timestamps"].as_array().unwrap().clone(),
            columns: BTreeMap::from([
                (
                    "occupied".into(),
                    raw["occupied"].as_array().unwrap().clone(),
                ),
                (
                    "mode".into(),
                    raw["suppliedMode"].as_array().unwrap().clone(),
                ),
                (
                    "discharge_air_temperature".into(),
                    raw["supplyAirTemperature"].as_array().unwrap().clone(),
                ),
                (
                    "discharge_air_temperature_setpoint".into(),
                    raw["supplyAirTemperatureSetpoint"]
                        .as_array()
                        .unwrap()
                        .clone(),
                ),
                (
                    role.into(),
                    raw[if heating {
                        "heatingCommandPercent"
                    } else {
                        "coolingCommandPercent"
                    }]
                    .as_array()
                    .unwrap()
                    .clone(),
                ),
            ]),
        };
        let params = serde_json::from_value(control["parameters"].clone()).unwrap();
        let output = evaluate(
            id,
            &input,
            &params,
            &supplied_binding("mode", role, heating),
        )
        .unwrap();
        let expected = &control["expected"];
        assert_eq!(
            output.raw,
            serde_json::from_value::<Vec<Option<bool>>>(expected["raw"].clone()).unwrap()
        );
        assert_eq!(
            output.confirmed,
            serde_json::from_value::<Vec<Option<bool>>>(expected["confirmed"].clone()).unwrap()
        );
        assert_eq!(
            output.summary,
            serde_json::from_value::<Summary>(expected["summary"].clone()).unwrap()
        );
        assert_eq!(
            output.diagnostics["unrepresentableArithmetic"],
            serde_json::from_value::<Vec<Option<f64>>>(
                expected["unrepresentableArithmetic"].clone()
            )
            .unwrap()
        );
        count += 1;
    }
    assert_eq!(count, 6);
}

#[test]
fn typed_cells_are_not_coerced_and_public_dispatch_stays_closed() {
    let role = "heating_valve_position_command";
    let base = Inputs {
        timestamps: vec![0.0, 60.0],
        columns: BTreeMap::from([
            ("occupied".into(), vec![Some(1.0); 2]),
            ("mode".into(), vec![Some(1.0); 2]),
            (role.into(), vec![Some(50.0); 2]),
        ]),
    };
    let mut input = AparInput::from_numeric(&base);
    let params = serde_json::from_value(json!({"occupancyDelaySeconds":0,"modeDelaySeconds":0,"ruleDelaySeconds":0,"smoothingWeight":1})).unwrap();
    let binding = supplied_binding("mode", role, true);
    assert_eq!(
        evaluate("apar.r04", &input, &params, &binding).unwrap().raw,
        vec![Some(false); 2]
    );
    input.columns.get_mut(role).unwrap()[0] = Value::Bool(true);
    input.columns.get_mut(role).unwrap()[1] = Value::String("100".into());
    assert_eq!(
        evaluate("apar.r04", &input, &params, &binding).unwrap().raw,
        vec![None; 2]
    );
    assert!(oba_rules::evaluate("apar.r04", &base, &BTreeMap::new())
        .unwrap_err()
        .contains("apar_binding"));
}

#[test]
fn all_frozen_current_context_controls() {
    let data: Value = serde_json::from_slice(
        &fs::read(repository().join("docs/evidence/apar-intake/context-oracles.json")).unwrap(),
    )
    .unwrap();
    let mut count = 0;
    for case in data["cases"].as_array().unwrap() {
        let input = &case["input"];
        let actual = apar::classify_context(
            input["occupied"].clone(),
            input["hc"].clone(),
            input["cc"].clone(),
            input["dmp"].clone(),
            input["minimum"].clone(),
            [0.02; 3],
        )
        .unwrap();
        let expected = &case["expected"];
        assert_eq!(actual["mode"], expected["mode"], "{} mode", case["id"]);
        assert_eq!(
            actual["reason"], expected["reason"],
            "{} reason",
            case["id"]
        );
        let left: BTreeMap<String, f64> =
            serde_json::from_value(actual["normalized"].clone()).unwrap();
        let right: BTreeMap<String, f64> =
            serde_json::from_value(expected["normalized"].clone()).unwrap();
        assert_eq!(left, right, "{} normalized", case["id"]);
        count += 1;
    }
    assert_eq!(count, 27);
}

fn patch(target: &mut Value, change: &Value) {
    for (key, value) in change.as_object().unwrap() {
        if value.is_object() && target[key].is_object() && key != "minimumMixingCommand" {
            patch(&mut target[key], value);
        } else {
            target[key] = value.clone();
        }
    }
}

#[test]
fn frozen_configuration_and_clock_refusals() {
    let data: Value = serde_json::from_slice(
        &fs::read(repository().join("docs/evidence/apar-intake/configuration-controls.json"))
            .unwrap(),
    )
    .unwrap();
    let role = "heating_valve_position_command";
    let base = json!({"classifierId":"oba-apar-context-v1","equipmentId":"AHU-A","topology":"single-duct-hydronic-ahu","occupancyColumn":"occupied","tolerances":{"heating":0.02,"cooling":0.02,"mixing":0.02},"commands":{"heatingColumn":role},"mode":{"kind":"derived","heatingColumn":role,"coolingColumn":"cc","mixingColumn":"dmp","minimumMixingCommand":{"column":"minimum"}}});
    let mut count = 0;
    for case in data["cases"].as_array().unwrap() {
        let mut binding = base.clone();
        if case.get("bindingPatch").is_some() {
            patch(&mut binding, &case["bindingPatch"]);
        }
        if case.get("equipmentId").is_some() {
            binding["equipmentId"] = case["equipmentId"].clone();
        }
        let mut parameters = json!({"occupancyDelaySeconds":0,"modeDelaySeconds":0,"ruleDelaySeconds":0,"smoothingWeight":1});
        if case.get("parameterPatch").is_some() {
            patch(&mut parameters, &case["parameterPatch"]);
        }
        let times = case
            .get("timestamps")
            .cloned()
            .unwrap_or_else(|| json!([0, 60]));
        let n = times.as_array().unwrap().len();
        let mut input = AparInput {
            timestamps: times.as_array().unwrap().clone(),
            columns: BTreeMap::from([
                ("occupied".into(), vec![json!(1); n]),
                (role.into(), vec![json!(50); n]),
                ("cc".into(), vec![json!(0); n]),
                ("dmp".into(), vec![json!(20); n]),
                ("minimum".into(), vec![json!(20); n]),
            ]),
        };
        if case.get("columnValues").is_some() {
            input.columns.insert(
                "equipment_id".into(),
                case["columnValues"].as_array().unwrap().clone(),
            );
        }
        let result = evaluate(
            "apar.r04",
            &input,
            &serde_json::from_value(parameters).unwrap(),
            &binding,
        )
        .unwrap_err();
        assert_eq!(
            result.code,
            case["expectedCode"].as_str().unwrap(),
            "{} code",
            case["id"]
        );
        assert_eq!(
            result.path,
            case["expectedPath"].as_str().unwrap(),
            "{} path",
            case["id"]
        );
        count += 1;
    }
    assert_eq!(count, 13);
}

#[test]
fn independent_datetime_projection_controls() {
    let data: Value = serde_json::from_slice(
        &fs::read(
            repository().join("docs/evidence/apar-rust-candidate/clock-controls/controls.json"),
        )
        .unwrap(),
    )
    .unwrap();
    let mut count = 0;
    for case in data["controls"].as_array().unwrap() {
        let ticks: Vec<Option<i128>> = case["utcNanoseconds"]
            .as_array()
            .unwrap()
            .iter()
            .map(|value| value.as_str().map(|text| text.parse().unwrap()))
            .collect();
        let result = AparInput::from_utc_nanoseconds(&ticks, BTreeMap::new());
        if case["expected"]["accepted"] == true {
            let input = result.unwrap_or_else(|error| panic!("{}:{error}", case["id"]));
            let seconds: Vec<f64> = input
                .timestamps
                .iter()
                .map(|v| v.as_f64().unwrap())
                .collect();
            assert_eq!(
                seconds[1] - seconds[0] == 60.0,
                case["expected"]["admitted60SecondLink"].as_bool().unwrap(),
                "{}",
                case["id"]
            );
            if case["expected"].get("projectedSeconds").is_some() {
                let expected: Vec<f64> =
                    serde_json::from_value(case["expected"]["projectedSeconds"].clone()).unwrap();
                assert_eq!(
                    seconds.iter().map(|v| v.to_bits()).collect::<Vec<_>>(),
                    expected.iter().map(|v| v.to_bits()).collect::<Vec<_>>()
                );
            }
        } else {
            let error = result.unwrap_err();
            assert_eq!(
                error.code,
                case["expected"]["code"].as_str().unwrap(),
                "{}",
                case["id"]
            );
            assert_eq!(
                error.path,
                case["expected"]["path"].as_str().unwrap(),
                "{}",
                case["id"]
            );
        }
        count += 1;
    }
    assert_eq!(count, 9);
}
