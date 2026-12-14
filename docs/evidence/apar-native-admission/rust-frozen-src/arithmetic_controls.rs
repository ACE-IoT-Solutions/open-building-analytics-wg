//! Independent frozen arithmetic/eligibility traces; no expected generation.
use super::{predicates, AparInput};
use serde_json::{json, Value};
use std::{collections::BTreeMap, fs, path::PathBuf};

fn load(name: &str) -> Value {
    let path = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../../../../docs/evidence/apar-intake")
        .join(name);
    serde_json::from_slice(&fs::read(path).unwrap()).unwrap()
}

fn binding() -> Value {
    json!({"classifierId":"oba-apar-context-v1","equipmentId":"AHU-A","topology":"single-duct-hydronic-ahu","occupancyColumn":"occupied","tolerances":{"heating":0.02,"cooling":0.02,"mixing":0.02},"commands":{},"mode":{"kind":"supplied","column":"mode","provenance":{"classifierId":"oba-apar-context-v1","policyId":"oba-apar-table-v1","tolerances":{"heating":0.02,"cooling":0.02,"mixing":0.02}}}})
}

fn run(case: &Value) {
    let number = case["rule"].as_u64().unwrap();
    let expected = if case["expected"].is_object() {
        &case["expected"]
    } else {
        case
    };
    let mut columns = BTreeMap::new();
    for (source, role) in [
        ("occupied", "occupied"),
        ("mode", "mode"),
        ("supply", "discharge_air_temperature"),
        ("mixed", "mixed_air_temperature"),
        ("return", "return_air_temperature"),
        ("outdoor", "outdoor_air_intake_temperature"),
        ("heatingCommandPercent", "heating_valve_position_command"),
        ("coolingCommandPercent", "cooling_valve_position_command"),
        (
            "mixingCommandPercent",
            "outdoor_air_intake_damper_position_command",
        ),
        (
            "minimumMixingCommandPercent",
            "effective_minimum_mixing_command_position",
        ),
    ] {
        if let Some(values) = case[source].as_array() {
            columns.insert(role.into(), values.clone());
        }
    }
    let input = AparInput {
        timestamps: case["times"].as_array().unwrap().clone(),
        columns,
    };
    let mut binding = binding();
    if number == 24 {
        binding["commands"] = json!({"heatingColumn":"heating_valve_position_command","coolingColumn":"cooling_valve_position_command","mixingColumn":"outdoor_air_intake_damper_position_command","minimumMixingCommand":{"column":"effective_minimum_mixing_command_position"}});
    }
    let mut params: BTreeMap<String, Value> =
        serde_json::from_value(case["parameters"].clone()).unwrap();
    for (old, new) in [
        ("damperAllowance", "damperTolerance"),
        ("coolingAllowance", "coolingTolerance"),
    ] {
        if let Some(value) = params.remove(old) {
            params.insert(new.into(), value);
        }
    }
    for (name, key) in [
        ("heatingTolerance", "heating"),
        ("coolingTolerance", "cooling"),
        ("damperTolerance", "mixing"),
    ] {
        if let Some(value) = params.get(name) {
            binding["tolerances"][key] = value.clone();
            binding["mode"]["provenance"]["tolerances"][key] = value.clone();
        }
    }
    let output = super::evaluate(&format!("apar.r{number:02}"), &input, &params, &binding).unwrap();
    let raw: Vec<Option<bool>> = serde_json::from_value(expected["raw"].clone()).unwrap();
    let confirmed: Vec<Option<bool>> =
        serde_json::from_value(expected["confirmed"].clone()).unwrap();
    let summary: crate::Summary = serde_json::from_value(expected["summary"].clone()).unwrap();
    assert_eq!(output.raw, raw, "{} raw", case["id"]);
    assert_eq!(output.confirmed, confirmed, "{} confirmed", case["id"]);
    assert_eq!(output.summary, summary, "{} summary", case["id"]);
    for (key, diagnostic) in [
        ("expectedSupplyMean", "averagedSupplyAirTemperature"),
        ("supplyMean", "averagedSupplyAirTemperature"),
        ("expectedMixedMean", "averagedMixedAirTemperature"),
        ("mixedMean", "averagedMixedAirTemperature"),
        ("normalizedHeating", "normalizedHeatingCommand"),
        ("normalizedCooling", "normalizedCoolingCommand"),
        ("normalizedMixing", "normalizedMixingCommand"),
        ("mixingMean", "averagedMixingCommand"),
        ("coolingMean", "averagedCoolingCommand"),
    ] {
        if !expected[key].is_null() {
            let values: Vec<Option<f64>> = serde_json::from_value(expected[key].clone()).unwrap();
            let observed = &output.diagnostics[diagnostic];
            assert_eq!(observed.len(), values.len());
            for (actual, expected) in observed.iter().zip(values) {
                assert_eq!(
                    actual.map(f64::to_bits),
                    expected.map(f64::to_bits),
                    "{} {diagnostic}",
                    case["id"]
                );
            }
        }
    }
    for (key, diagnostic) in [
        ("inputEligibility", "inputEligibility"),
        ("arithmeticDiagnostic", "unrepresentableArithmetic"),
    ] {
        if let Some(values) = expected[key].as_array() {
            let values: Vec<Option<f64>> = values
                .iter()
                .map(|v| {
                    Some(if key == "inputEligibility" {
                        if v.as_bool().unwrap() {
                            1.0
                        } else {
                            0.0
                        }
                    } else if v.is_null() {
                        0.0
                    } else {
                        1.0
                    })
                })
                .collect();
            assert_eq!(
                output.diagnostics[diagnostic], values,
                "{} {diagnostic}",
                case["id"]
            );
        }
    }
}

#[test]
fn five_frozen_arithmetic_eligibility_controls() {
    let data = load("arithmetic-eligibility-oracles.json");
    let mut count = 0;
    for case in data["cases"].as_array().unwrap() {
        if case["processedOperands"].is_object() {
            let mut operands: BTreeMap<String, f64> =
                serde_json::from_value(case["processedOperands"].clone()).unwrap();
            for (name, symbol) in [
                ("minimumTemperatureDifference", "deltaMin"),
                ("minimumOutdoorFraction", "fmin"),
                ("fractionAllowance", "ef"),
            ] {
                operands.insert(symbol.into(), case["parameters"][name].as_f64().unwrap());
            }
            let operands = predicates::Operands(operands);
            let number = case["rule"].as_u64().unwrap() as u8;
            assert_eq!(
                predicates::eligible(number, &operands).unwrap(),
                case["inputEligibility"].as_bool().unwrap()
            );
            assert_eq!(
                predicates::evaluate(number, &operands).unwrap(),
                case["expectedComparison"].as_bool().unwrap()
            );
        } else {
            run(case);
        }
        count += 1;
    }
    assert_eq!(count, 5);
}

#[test]
fn both_supplementary_temporal_controls() {
    let data = load("review-supplement/temporal-oracles.json");
    for case in data["cases"].as_array().unwrap() {
        run(case);
    }
    assert_eq!(data["cases"].as_array().unwrap().len(), 2);
}
