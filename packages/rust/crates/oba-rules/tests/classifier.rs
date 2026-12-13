use oba_rules::{classify_operating_state, Inputs};
use serde_json::{json, Value};
use std::{collections::BTreeMap, fs, path::Path};

fn supplied() -> Value {
    json!({"contractVersion":"g36-mzvav-state-1","mode":"supplied","fanProof":{"source":"status","column":"fan","threshold":0.05},"stateColumn":"state"})
}
fn frame() -> Inputs {
    Inputs {
        timestamps: vec![0., 1.],
        columns: BTreeMap::from([
            ("fan".into(), vec![Some(1.); 2]),
            ("state".into(), vec![Some(2.); 2]),
        ]),
    }
}
fn envelope(binding: &Value, inputs: &Inputs) -> Value {
    match classify_operating_state(binding, inputs) {
        Ok(rows) => json!({"rows":rows}),
        Err(error) => json!({"error":error}),
    }
}
// Test-only CSV adapter: the native utility accepts seconds and never performs file IO.
fn csv(path: &Path) -> Inputs {
    let text = fs::read_to_string(path).unwrap();
    let mut lines = text.lines();
    let header: Vec<_> = lines.next().unwrap().split(',').collect();
    let mut inputs = Inputs {
        timestamps: vec![],
        columns: header[1..]
            .iter()
            .map(|name| (name.to_string(), vec![]))
            .collect(),
    };
    for line in lines {
        let cells: Vec<_> = line.split(',').collect();
        let timestamp = chrono::DateTime::parse_from_rfc3339(cells[0])
            .ok()
            .filter(|t| t.offset().local_minus_utc() == 0)
            .map_or(f64::NAN, |t| {
                t.timestamp() as f64 + f64::from(t.timestamp_subsec_nanos()) / 1e9
            });
        inputs.timestamps.push(timestamp);
        for (name, cell) in header[1..].iter().zip(&cells[1..]) {
            inputs
                .columns
                .get_mut(*name)
                .unwrap()
                .push(cell.parse::<f64>().ok().filter(|v| v.is_finite()));
        }
    }
    inputs
}
#[test]
fn all_hand_authored_classifier_fixtures() {
    let root =
        Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../../classifiers/g36-mzvav/vectors");
    let mut paths: Vec<_> = fs::read_dir(root)
        .unwrap()
        .map(|p| p.unwrap().path())
        .filter(|p| p.join("case.json").exists())
        .collect();
    paths.sort();
    assert!(paths.len() >= 39, "Classifier corpus unexpectedly shrank");
    for path in paths {
        let case: Value =
            serde_json::from_str(&fs::read_to_string(path.join("case.json")).unwrap()).unwrap();
        let expected: Value =
            serde_json::from_str(&fs::read_to_string(path.join("expected.json")).unwrap()).unwrap();
        assert_eq!(
            envelope(&case["binding"], &csv(&path.join("input.csv"))),
            expected,
            "{}",
            path.display()
        );
    }
}
#[test]
fn configuration_precedes_presence_shape_and_timestamp() {
    let mut binding = supplied();
    binding["fanProof"]["threshold"] = json!(null);
    let inputs = Inputs {
        timestamps: vec![f64::NAN],
        columns: BTreeMap::from([("extra".into(), vec![])]),
    };
    assert_eq!(
        envelope(&binding, &inputs),
        json!({"error":{"code":"invalid_configuration","path":"/fanProof/threshold"}})
    );
    assert_eq!(
        envelope(&supplied(), &inputs),
        json!({"error":{"code":"missing_column","path":"/columns/fan"}})
    );
}

#[test]
fn invalid_mode_suppresses_dependent_fields_but_keeps_common_lexical_errors() {
    let mut binding = supplied();
    binding["mode"] = json!("unsupported");
    binding["heatingCoil"] = json!({"installed":null,"commandColumn":123});
    binding["fanProof"]["threshold"] = json!(null);
    assert_eq!(
        envelope(&binding, &frame()),
        json!({"error":{"code":"invalid_configuration","path":"/fanProof/threshold"}})
    );
    binding["fanProof"]["threshold"] = json!(0.05);
    assert_eq!(
        envelope(&binding, &frame()),
        json!({"error":{"code":"invalid_configuration","path":"/mode"}})
    );
}
#[test]
fn every_column_shape_is_checked_including_unbound_extras_before_timestamps() {
    let mut inputs = frame();
    inputs.timestamps[0] = f64::NAN;
    inputs.columns.insert("z_extra".into(), vec![]);
    inputs.columns.insert("a_extra".into(), vec![]);
    assert_eq!(
        envelope(&supplied(), &inputs),
        json!({"error":{"code":"invalid_input_shape","path":"/columns/a_extra"}})
    );
}
#[test]
fn pointer_paths_are_escaped_and_sorted_as_paths() {
    let mut inputs = frame();
    inputs.columns.insert("~".into(), vec![]);
    inputs.columns.insert("/".into(), vec![]);
    assert_eq!(
        envelope(&supplied(), &inputs),
        json!({"error":{"code":"invalid_input_shape","path":"/columns/~0"}})
    );
    let mut binding = supplied();
    binding["/"] = json!(1);
    binding["~"] = json!(1);
    assert_eq!(
        envelope(&binding, &frame()),
        json!({"error":{"code":"invalid_configuration","path":"/~0"}})
    );
}
#[test]
fn timestamp_errors_use_earliest_numeric_index_not_lexicographic_path() {
    let mut inputs = Inputs {
        timestamps: (0..15).map(f64::from).collect(),
        columns: BTreeMap::from([
            ("fan".into(), vec![Some(0.); 15]),
            ("state".into(), vec![None; 15]),
        ]),
    };
    inputs.timestamps[2] = 1.;
    inputs.timestamps[10] = 9.;
    assert_eq!(
        envelope(&supplied(), &inputs),
        json!({"error":{"code":"invalid_timestamp","path":"/rows/2"}})
    );
}
#[test]
fn native_nonfinite_proof_has_no_fallback_and_nonfinite_timestamps_error() {
    for invalid in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
        let mut inputs = frame();
        inputs.columns.get_mut("fan").unwrap()[0] = Some(invalid);
        inputs.columns.insert("command".into(), vec![Some(100.); 2]);
        let rows = classify_operating_state(&supplied(), &inputs).unwrap();
        assert_eq!(rows[0].reason.as_deref(), Some("run_proof_unknown"));
        inputs.timestamps[1] = invalid;
        assert_eq!(
            envelope(&supplied(), &inputs),
            json!({"error":{"code":"invalid_timestamp","path":"/rows/1"}})
        );
    }
}
