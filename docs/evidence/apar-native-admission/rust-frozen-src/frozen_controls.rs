//! Pre-authored pointwise and isolated temporal-stage oracles.
//! Temporal tests use a test-only contract: abs(EWMA(T)-0)>5, with positive T.
//! They do not change the public APAR contract or claim new catalog vectors.

use super::{contract::Contract, engine, predicates, AparInput};
use serde_json::{json, Value};
use std::{collections::BTreeMap, fs, path::PathBuf};

fn load(name: &str) -> Value {
    let path = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../../../../docs/evidence/apar-intake")
        .join(name);
    serde_json::from_slice(&fs::read(path).unwrap()).unwrap()
}

#[test]
fn all_88_hand_comparisons() {
    let data = load("raw-comparison-oracles.json");
    let mut count = 0;
    for case in data["cases"].as_array().unwrap() {
        let mut values: BTreeMap<String, f64> =
            serde_json::from_value(data["parameters"].clone()).unwrap();
        for (key, value) in case["processedOperands"].as_object().unwrap() {
            let key = if key == "modeTransitionCount" {
                "transitionsPerHour"
            } else {
                key
            };
            values.insert(key.to_owned(), value.as_f64().unwrap());
        }
        let result = predicates::evaluate(
            case["rule"].as_u64().unwrap() as u8,
            &predicates::Operands(values),
        )
        .unwrap();
        assert_eq!(
            result,
            case["expectedComparison"].as_bool().unwrap(),
            "{}",
            case["id"]
        );
        count += 1;
    }
    assert_eq!(count, 88);
}

#[test]
fn both_hand_nonboundary_comparison_supplements() {
    let parameters = load("raw-comparison-oracles.json")["parameters"].clone();
    let data = load("card-authoring-supplement.json");
    for case in data["cases"].as_array().unwrap() {
        let mut values: BTreeMap<String, f64> = serde_json::from_value(parameters.clone()).unwrap();
        values.extend(
            serde_json::from_value::<BTreeMap<String, f64>>(case["processedOperands"].clone())
                .unwrap(),
        );
        assert_eq!(
            predicates::evaluate(
                case["rule"].as_u64().unwrap() as u8,
                &predicates::Operands(values)
            )
            .unwrap(),
            case["expectedComparison"].as_bool().unwrap()
        );
    }
    assert_eq!(data["cases"].as_array().unwrap().len(), 2);
}

#[test]
fn all_nine_hand_supplied_context_controls() {
    let data = load("supplied-mode-oracles.json");
    let binding = super::binding::Binding::parse(&supplied_binding(), [0.02; 3]).unwrap();
    for case in data["cases"].as_array().unwrap() {
        let input = stage_input(
            vec![json!(0)],
            vec![case["input"]["occupied"].clone()],
            vec![case["input"]["mode"].clone()],
            vec![json!(10)],
        );
        let context = super::context::classify(&input, &binding, 0);
        assert_eq!(
            json!(context.mode),
            case["expected"]["mode"],
            "{}",
            case["id"]
        );
        assert_eq!(
            json!(context.reason),
            case["expected"]["reason"],
            "{}",
            case["id"]
        );
        assert_eq!(context.normalized, [None; 3]);
    }
    assert_eq!(data["cases"].as_array().unwrap().len(), 9);
}

#[test]
fn all_six_hand_binding_controls() {
    let data = load("review-supplement/binding-controls.json");
    let params = BTreeMap::from([
        ("occupancyDelaySeconds".into(), json!(0)),
        ("modeDelaySeconds".into(), json!(0)),
        ("ruleDelaySeconds".into(), json!(0)),
    ]);
    let mut count = 0;
    for case in data["cases"].as_array().unwrap() {
        let mut binding = supplied_binding();
        if !case["suppliedClassifierPolicyId"].is_null() {
            binding["mode"]["provenance"]["policyId"] = case["suppliedClassifierPolicyId"].clone();
        }
        if !case["suppliedClassifierTolerances"].is_null() {
            binding["mode"]["provenance"]["tolerances"] =
                case["suppliedClassifierTolerances"].clone();
        }
        let mut input = stage_input(
            vec![json!(0), json!(60)],
            vec![json!(1); 2],
            vec![json!(1); 2],
            vec![json!(10); 2],
        );
        if !case["equipment_id"].is_null() {
            input.columns.insert(
                "equipment_id".into(),
                case["equipment_id"].as_array().unwrap().clone(),
            );
        }
        let id = if case["rule"] == 24 {
            "apar.r24"
        } else {
            "apar.r25"
        };
        if id == "apar.r24" {
            binding["commands"] = json!({"coolingColumn":"cooling_valve_position_command","mixingColumn":"outdoor_air_intake_damper_position_command","minimumMixingCommand":{"constant":0}});
            input
                .columns
                .insert("mode".into(), vec![case["suppliedMode"].clone(); 2]);
            input
                .columns
                .insert("cooling_valve_position_command".into(), vec![json!(50); 2]);
            input.columns.insert(
                "outdoor_air_intake_damper_position_command".into(),
                vec![case["rawMixingCommand"].clone(); 2],
            );
        }
        let result = super::evaluate(id, &input, &params, &binding);
        let expected = &case["expected"];
        if let Some(error) = expected["error"].as_str() {
            assert_eq!(result.unwrap_err().code, error, "{}", case["id"]);
        } else {
            let output = result.unwrap();
            if expected.as_object().unwrap().contains_key("raw") {
                assert_eq!(output.raw, vec![None; 2]);
                assert_eq!(json!(output.summary.reason), expected["reason"]);
            }
        }
        count += 1;
    }
    assert_eq!(count, 6);
}

fn supplied_binding() -> Value {
    json!({"classifierId":"oba-apar-context-v1","equipmentId":"AHU-A","topology":"single-duct-hydronic-ahu","occupancyColumn":"occupied","tolerances":{"heating":0.02,"cooling":0.02,"mixing":0.02},"commands":{},"mode":{"kind":"supplied","column":"mode","provenance":{"classifierId":"oba-apar-context-v1","policyId":"oba-apar-table-v1","tolerances":{"heating":0.02,"cooling":0.02,"mixing":0.02}}}})
}

fn stage_contract(parameters: &Value) -> Contract {
    let binding = supplied_binding();
    let mut params: BTreeMap<String, Value> = parameters
        .as_object()
        .unwrap()
        .iter()
        .filter(|(name, _)| name.as_str() != "allowedModes")
        .map(|(name, value)| (name.clone(), value.clone()))
        .collect();
    params.insert("temperatureAllowance".into(), json!(5));
    let mut contract = Contract::resolve("apar.r25", &params, &binding).unwrap();
    contract.modes = serde_json::from_value(parameters["allowedModes"].clone()).unwrap();
    contract
}

fn stage_input(
    times: Vec<Value>,
    occupied: Vec<Value>,
    mode: Vec<Value>,
    temperature: Vec<Value>,
) -> AparInput {
    AparInput {
        timestamps: times,
        columns: BTreeMap::from([
            ("occupied".into(), occupied),
            ("mode".into(), mode),
            (
                "discharge_air_temperature_setpoint".into(),
                vec![json!(0); temperature.len()],
            ),
            ("discharge_air_temperature".into(), temperature),
        ]),
    }
}

fn assert_stage(case: &Value, parameters: &Value, input: AparInput, expected: &Value) {
    let mut parameters = parameters.clone();
    if let Some(overrides) = case["parameters"].as_object() {
        for (name, value) in overrides {
            parameters[name] = value.clone();
        }
    }
    let contract = stage_contract(&parameters);
    let times = contract.validate_input(&input).unwrap();
    let output = engine::evaluate(&contract, &input, times);
    assert_eq!(
        serde_json::to_value(&output.raw).unwrap(),
        expected["raw"],
        "{} raw",
        case["id"]
    );
    assert_eq!(
        serde_json::to_value(&output.confirmed).unwrap(),
        expected["confirmed"],
        "{} confirmed",
        case["id"]
    );
    if !expected["mean"].is_null() {
        let expected_mean: Vec<Option<f64>> =
            serde_json::from_value(expected["mean"].clone()).unwrap();
        assert_eq!(
            output.diagnostics["averagedSupplyAirTemperature"], expected_mean,
            "{} mean",
            case["id"]
        );
    }
    let summary = serde_json::to_value(output.summary).unwrap();
    for (key, value) in expected.as_object().unwrap() {
        if !matches!(key.as_str(), "raw" | "confirmed" | "mean") {
            if value.is_number() {
                assert_eq!(
                    summary[key].as_f64().unwrap().to_bits(),
                    value.as_f64().unwrap().to_bits(),
                    "{} summary/{key}",
                    case["id"]
                );
            } else {
                assert_eq!(&summary[key], value, "{} summary/{key}", case["id"]);
            }
        }
    }
}

#[test]
fn all_11_hand_temporal_stage_controls() {
    let data = load("temporal-oracles.json");
    let mut count = 0;
    for case in data["cases"].as_array().unwrap() {
        let array = |name: &str| case[name].as_array().unwrap().clone();
        assert_stage(
            case,
            &data["parameters"],
            stage_input(
                array("times"),
                array("occupied"),
                array("mode"),
                array("temperature"),
            ),
            &case["expected"],
        );
        count += 1;
    }
    assert_eq!(count, 11);
}

fn expand(runs: &Value) -> Vec<Value> {
    runs.as_array()
        .unwrap()
        .iter()
        .flat_map(|run| {
            if run.is_object() {
                std::iter::repeat_n(
                    run["value"].clone(),
                    run["count"].as_u64().unwrap() as usize,
                )
                .collect::<Vec<_>>()
            } else {
                vec![run.clone()]
            }
        })
        .collect()
}

#[test]
fn both_hand_published_timing_controls() {
    let data = load("default-timing-oracles.json");
    let mut count = 0;
    for case in data["cases"].as_array().unwrap() {
        let times = &case["times"];
        let start = times["start"].as_i64().unwrap();
        let step = times["step"].as_i64().unwrap();
        let times = (0..times["count"].as_i64().unwrap())
            .map(|row| json!(start + row * step))
            .collect();
        let mut expected = case["summary"].clone();
        expected["raw"] = json!(expand(&case["expectedRaw"]));
        expected["confirmed"] = json!(expand(&case["expectedConfirmed"]));
        if !case["expectedMean"].is_null() {
            expected["mean"] = json!(expand(&case["expectedMean"]));
        }
        assert_stage(
            case,
            &data["parameters"],
            stage_input(
                times,
                expand(&case["occupied"]),
                expand(&case["mode"]),
                expand(&case["temperature"]),
            ),
            &expected,
        );
        count += 1;
    }
    assert_eq!(count, 2);
}

#[test]
fn all_ten_hand_summary_precedence_controls() {
    let data = load("summary-precedence-oracles.json");
    let mut count = 0;
    for case in data["cases"].as_array().unwrap() {
        let array = |name: &str| case[name].as_array().unwrap().clone();
        let mut expected = case["summary"].clone();
        expected["raw"] = case["raw"].clone();
        expected["confirmed"] = case["confirmed"].clone();
        assert_stage(
            case,
            &data["parameters"],
            stage_input(
                array("times"),
                array("occupied"),
                array("mode"),
                array("temperature"),
            ),
            &expected,
        );
        count += 1;
    }
    assert_eq!(count, 10);
}

#[test]
fn all_three_hand_transition_hours() {
    let data = load("transition-hour-oracles.json");
    let mut count = 0;
    for case in data["cases"].as_array().unwrap() {
        let mut params: BTreeMap<String, Value> =
            serde_json::from_value(data["parameters"].clone()).unwrap();
        params.remove("modeDelaySeconds");
        params.remove("ruleDelaySeconds");
        let mut contract = Contract::resolve("apar.r28", &params, &supplied_binding()).unwrap();
        // Test-only stage fields prove the transition rule ignores these clocks;
        // neither field is an accepted public Rule28 override.
        contract
            .parameters
            .insert("modeDelaySeconds".into(), 3600.0);
        contract
            .parameters
            .insert("ruleDelaySeconds".into(), 3600.0);
        let n = case["times"]["count"].as_u64().unwrap() as usize;
        let times = (0..n).map(|row| json!(row * 60)).collect();
        let input = stage_input(
            times,
            expand(&case["occupied"]),
            expand(&case["mode"]),
            vec![json!(0); n],
        );
        let times = contract.validate_input(&input).unwrap();
        let output = engine::evaluate(&contract, &input, times);
        assert_eq!(
            serde_json::to_value(&output.raw).unwrap(),
            json!(expand(&case["expectedRaw"])),
            "{}",
            case["id"]
        );
        assert_eq!(
            serde_json::to_value(&output.confirmed).unwrap(),
            json!(expand(&case["expectedConfirmed"])),
            "{}",
            case["id"]
        );
        let expected: crate::Summary = serde_json::from_value(case["summary"].clone()).unwrap();
        assert_eq!(output.summary, expected, "{}", case["id"]);
        if !case["expectedCount"].is_null() {
            // The hand trace records internal counts before the known-hour gate;
            // the agreed public diagnostic remains null until that gate opens.
            let expected = expand(&case["expectedCount"]);
            for (row, value) in output.diagnostics["transitionCount"].iter().enumerate() {
                if row < 60 {
                    assert_eq!(*value, None);
                } else {
                    assert_eq!(*value, expected[row].as_f64());
                }
            }
        }
        count += 1;
    }
    assert_eq!(count, 3);
}
