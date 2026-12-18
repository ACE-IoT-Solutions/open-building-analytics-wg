//! All1005 frozen canonical inputs: agreement/allocation regression.
//! Official conformance separately checks their unchanged independent expected files.
use allocation_counter::measure;
use oba_rules::{evaluate, Inputs, Params, PreparedRuleState, Sample};
use serde_json::Value;
use std::{
    collections::BTreeMap,
    fs,
    path::{Path, PathBuf},
};
fn inputs(path: &Path) -> (Params, Inputs) {
    let case: Value = serde_json::from_slice(&fs::read(path.join("case.json")).unwrap()).unwrap();
    let params = serde_json::from_value(case["params"].clone()).unwrap();
    let csv = fs::read_to_string(path.join("input.csv")).unwrap();
    let mut lines = csv.lines();
    let header: Vec<_> = lines.next().unwrap().split(',').collect();
    let mut input = Inputs {
        timestamps: vec![],
        columns: header[1..]
            .iter()
            .map(|name| (name.to_string(), vec![]))
            .collect(),
    };
    for line in lines {
        let values: Vec<_> = line.split(',').collect();
        let time = chrono::DateTime::parse_from_rfc3339(values[0]).unwrap();
        assert_eq!(time.offset().local_minus_utc(), 0);
        input
            .timestamps
            .push(time.timestamp() as f64 + f64::from(time.timestamp_subsec_nanos()) / 1e9);
        for (name, value) in header[1..].iter().zip(&values[1..]) {
            input
                .columns
                .get_mut(*name)
                .unwrap()
                .push(value.parse::<f64>().ok().filter(|v| v.is_finite()));
        }
    }
    (params, input)
}
#[test]
fn every_original_canonical_vector_and_chunk_matches_without_step_heap_operations() {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../..");
    let rules: Vec<_> = (1..=15)
        .map(|i| (format!("g36.mzvav.fc{i:02}"), format!("g36.mzvav/fc{i:02}")))
        .chain([("oba.sensor.flatline".into(), "oba/sensor-flatline".into())])
        .collect();
    let mut total = 0;
    for (id, folder) in rules {
        let mut cases: Vec<_> = fs::read_dir(root.join("rules").join(folder).join("vectors"))
            .unwrap()
            .map(|e| e.unwrap().path())
            .collect();
        cases.sort();
        assert!(cases.len() >= 7);
        for path in cases {
            let (params, input) = inputs(&path);
            let batch = evaluate(&id, &input, &params).unwrap();
            let n = input.timestamps.len();
            for split in 0..=n {
                let mut state = PreparedRuleState::new(&id, &params, n).unwrap();
                let mut row = Sample {
                    timestamp: 0.,
                    values: input
                        .columns
                        .keys()
                        .map(|name| (name.clone(), None))
                        .collect::<BTreeMap<_, _>>(),
                };
                let mut first = None;
                for range in [0..split, split..n] {
                    for i in range {
                        row.timestamp = input.timestamps[i];
                        for (name, column) in &input.columns {
                            *row.values.get_mut(name).unwrap() = column[i];
                        }
                        let mut result = None;
                        let allocations = measure(|| result = Some(state.try_step_ref(&row)));
                        assert_eq!(allocations.count_total, 0, "{id} {path:?} row{i}");
                        assert_eq!(allocations.count_current, 0, "{id} {path:?} row{i}");
                        assert_eq!(allocations.bytes_total, 0);
                        assert_eq!(allocations.bytes_current, 0);
                        assert!(result.unwrap().is_ok());
                    }
                    if first.is_none() {
                        first = Some(state.finish());
                    }
                }
                assert_eq!(state.finish(), batch, "{id} {path:?} split{split}");
                assert_eq!(first.unwrap().raw, batch.raw[..split]);
                assert_eq!(state.accepted(), n);
            }
            total += 1;
        }
    }
    assert_eq!(total, 1005, "Exact frozen16-rule canonical membership");
}
