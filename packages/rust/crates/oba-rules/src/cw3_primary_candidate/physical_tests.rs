//! Typed science, not dataframe emulation or public wire qualification.
use super::{
    float_repr,
    physical::{self, Evidence, Gate, Parameters},
    scalar::{Cell, Kind},
};
use num_traits::ToPrimitive;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};

fn number(input: &Value) -> f64 {
    match Cell::from_capture(input).unwrap().kind {
        Kind::Float(value) => value,
        Kind::Integer(value) => value.to_f64().unwrap(),
        _ => panic!("Frozen numeric-only configuration"),
    }
}
fn capture(gate: Gate, index: &Value) -> Value {
    let mut metadata = vec![
        json!(["gate_kind", "hydronic_flow"]),
        json!(["gate_applied", gate.applied]),
        json!(["gate_source", gate.source]),
        json!(["active_sample_count", gate.count]),
        json!(["active_coverage_pct", float_repr::captured(gate.coverage)]),
    ];
    if gate.missing {
        metadata.push(json!(["missing_proof", true]));
    }
    if let Some(delay) = gate.delay {
        metadata.push(json!([
            "startup_delay_seconds",
            float_repr::captured(delay)
        ]));
    }
    let name = gate
        .name
        .map_or(json!({"type":"NoneType","value":null}), Value::String);
    json!({"kind":"return","value":{"type":"tuple","values":[{"type":"Series","dtype":"bool","name":name,"index":index,"values":gate.active},{"type":"dict","entries":metadata}]}})
}

#[test]
fn first_typed_physical_73_complete_results_and_one_declared_boundary() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let folder = root.join("docs/evidence/cw3-primary-native-private-20261217/_generated");
    let raw = std::fs::read(folder.join("rust-physical74-stage-freeze.json")).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&raw)),
        "add31669c709d1b227613691b90881b27145e9d872049c2b01e05266a12cf267"
    );
    let packet: Value = serde_json::from_slice(&raw).unwrap();
    let membership = std::fs::read(folder.join("typed-physical-membership.json")).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&membership)),
        "408d045a4fff70fa173c13b2d264cb1b3075183bfa1ded1c0bc8cc52938b3b35"
    );
    let membership: Value = serde_json::from_slice(&membership).unwrap();
    let output = std::env::var("OBA_CW3_PHYSICAL_OUTPUT").unwrap_or_else(|_| {
        format!(
            "/tmp/oba-cw3-physical-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        )
    });
    let output = std::path::Path::new(&output);
    assert!(!output.exists());
    std::fs::create_dir_all(output).unwrap();
    let (mut scientific, mut boundary) = (0, 0);
    for case in packet["cases"].as_array().unwrap() {
        let id = case["caseId"].as_str().unwrap();
        if !membership["sourceComparisonCaseIds"]
            .as_array()
            .unwrap()
            .contains(&case["caseId"])
        {
            assert_eq!(id, "bad-old-valid-new--cw-apr-1");
            let original = case["effectiveStageInputParameters"]["entries"]
                .as_array()
                .unwrap()
                .iter()
                .find(|pair| pair[0] == "require_operational_gate")
                .unwrap();
            assert_eq!(original[1], "bad");
            std::fs::write(output.join(format!("{id}.json")),serde_json::to_vec_pretty(&json!({"caseId":id,"classification":"declared typed configuration boundary; no component call","original":case["expectedOriginalPhysical"],"scienceCredit":false})).unwrap()).unwrap();
            boundary += 1;
            continue;
        }
        let parameters = case["effectiveStageInputParameters"]["entries"]
            .as_array()
            .unwrap();
        let get = |name| number(&parameters.iter().find(|pair| pair[0] == name).unwrap()[1]);
        let parameters = Parameters {
            require_operational_gate: get("require_operational_gate"),
            startup_delay_min: get("startup_delay_min"),
            minimum_active_coverage_pct: get("minimum_active_coverage_pct"),
        };
        let mut columns = Vec::new();
        for column in case["frame"]["columns"].as_array().unwrap() {
            if !membership["sourceProofRoleNames"]
                .as_array()
                .unwrap()
                .contains(&column["label"])
            {
                continue;
            }
            assert_eq!(column["series"]["dtype"], "float64");
            assert_eq!(column["series"]["name"], column["label"]);
            let values = column["series"]["values"]
                .as_array()
                .unwrap()
                .iter()
                .map(|value| {
                    let number = number(value);
                    assert!(!number.is_infinite());
                    (!number.is_nan()).then_some(number)
                })
                .collect();
            columns.push((column["label"].as_str().unwrap().to_owned(), values));
        }
        let input = Evidence {
            rows: case["frame"]["index"]["values"].as_array().unwrap().len(),
            columns,
        };
        let actual =
            match physical::gate(&input, case["pollSeconds"].as_f64().unwrap(), &parameters) {
                Ok(gate) => capture(gate, &case["frame"]["index"]),
                Err(error) => match error {
                    physical::Error::Numeric(error) => {
                        json!({"developmentFailure":format!("{error:?}")})
                    }
                    other => json!({"developmentFailure":format!("{other:?}")}),
                },
            };
        let mut target = case["expectedOriginalPhysical"].clone();
        let warnings = target.as_object_mut().unwrap().remove("warnings");
        assert!(warnings.is_none_or(|value| value.as_array().unwrap().is_empty()));
        let passed = actual == target;
        std::fs::write(
            output.join(format!("{id}.json")),
            serde_json::to_vec_pretty(
                &json!({"caseId":id,"actual":actual,"expected":target,"pass":passed}),
            )
            .unwrap(),
        )
        .unwrap();
        assert!(
            passed,
            "{id}: complete first body saved in {}",
            output.display()
        );
        scientific += 1;
    }
    assert_eq!((scientific, boundary), (73, 1));
    std::fs::write(output.join("receipt.json"),serde_json::to_vec_pretty(&json!({"completeScientificComparisons":scientific,"declaredTypedBoundaryCases":boundary,"sourceCalls":0,"scope":"isolated physical gate, not full evaluator or public/SDK qualification"})).unwrap()).unwrap();
}

#[test]
fn independent_finite_huge_startup_and_rounded_coverage_controls() {
    let input = Evidence {
        rows: 6,
        columns: vec![("pump_operating_status".into(), vec![Some(1.0); 6])],
    };
    let mut params = Parameters {
        require_operational_gate: 1.0,
        startup_delay_min: 10.0,
        minimum_active_coverage_pct: 84.0,
    };
    let gate = physical::gate(&input, 300.0, &params).unwrap();
    assert_eq!(gate.active, vec![false, true, true, true, true, true]);
    assert_eq!(gate.coverage, 83.3);
    assert!(physical::equipment_off(&gate, &params));
    params.minimum_active_coverage_pct = 83.3;
    assert!(!physical::equipment_off(&gate, &params));
    params.startup_delay_min = 1e300;
    let gate = physical::gate(&input, 300.0, &params).unwrap();
    assert_eq!(gate.active, vec![false; 6]);
    assert!(physical::equipment_off(&gate, &params));
    params.require_operational_gate = 0.9;
    let gate = physical::gate(&input, 300.0, &params).unwrap();
    assert_eq!(gate.active, vec![true; 6]);
    assert!(!physical::equipment_off(&gate, &params));
}
