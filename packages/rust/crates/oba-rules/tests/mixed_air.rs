use oba_rules::{evaluate, Inputs, Params, RuleState, Sample};
use serde_json::Value;
use std::{
    collections::BTreeMap,
    fs,
    path::{Path, PathBuf},
};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../../rules/g36.mzvav")
}
fn load(path: &Path) -> Value {
    serde_json::from_str(&fs::read_to_string(path).unwrap()).unwrap()
}
fn fixture(folder: &Path) -> (Params, Inputs) {
    let params = serde_json::from_value(load(&folder.join("case.json"))["params"].clone()).unwrap();
    let csv = fs::read_to_string(folder.join("input.csv")).unwrap();
    let mut lines = csv.lines();
    let headers: Vec<_> = lines.next().unwrap().split(',').collect();
    let mut input = Inputs {
        timestamps: vec![],
        columns: headers[1..]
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
        for (name, value) in headers[1..].iter().zip(&values[1..]) {
            input
                .columns
                .get_mut(*name)
                .unwrap()
                .push(value.parse::<f64>().ok().filter(|v| v.is_finite()));
        }
    }
    (params, input)
}
fn sample(input: &Inputs, index: usize) -> Sample {
    Sample {
        timestamp: input.timestamps[index],
        values: input
            .columns
            .iter()
            .map(|(name, values)| (name.clone(), values[index]))
            .collect(),
    }
}
#[test]
fn all_mixed_air_vectors_preserve_streaming_across_every_chunk_and_owned_snapshot() {
    for (id, folder) in [("g36.mzvav.fc02", "fc02"), ("g36.mzvav.fc03", "fc03")] {
        let mut cases: Vec<_> = fs::read_dir(root().join(folder).join("vectors"))
            .unwrap()
            .map(|p| p.unwrap().path())
            .collect();
        cases.sort();
        assert!(cases.len() >= 52);
        for path in cases {
            let (params, input) = fixture(&path);
            let batch = evaluate(id, &input, &params).unwrap();
            for split in 0..=input.timestamps.len() {
                let mut state = RuleState::new(id, &params).unwrap();
                for i in 0..split {
                    state.step(sample(&input, i)).unwrap();
                }
                let snapshot = state.finish();
                for i in split..input.timestamps.len() {
                    state.step(sample(&input, i)).unwrap();
                }
                assert_eq!(state.finish(), batch, "{} split{split}", path.display());
                assert_eq!(snapshot.raw, batch.raw[..split]);
                assert_eq!(snapshot.confirmed, batch.confirmed[..split]);
                assert_eq!(snapshot.raw.len(), split);
            }
        }
    }
}
#[test]
fn future_mode_stays_missing_at_control_events_and_diagnostics_remain_original_only() {
    for (id, folder) in [("g36.mzvav.fc02", "fc02"), ("g36.mzvav.fc03", "fc03")] {
        let (params, input) = fixture(
            &root()
                .join(folder)
                .join("vectors/future-mode-not-rehabilitated-by-test"),
        );
        let out = evaluate(id, &input, &params).unwrap();
        let t = input.timestamps[0];
        assert_eq!(
            out.timeline.timestamps,
            vec![t, t + 60., t + 180., t + 300.]
        );
        assert_eq!(out.timeline.raw, vec![None, None, None, Some(true)]);
        assert_eq!(out.diagnostics["modeSuppressed"], vec![None, Some(0.)]);
        assert_eq!(out.diagnostics["testModeActive"], vec![Some(0.), Some(0.)]);
        assert!(out.diagnostics.values().all(|values| values.len() == 2));
        assert_eq!(out.summary.active_seconds, 300.);
        assert_eq!(out.summary.covered_seconds, 0.);
    }
}
#[test]
fn mixed_air_binding_errors_precede_off_rows_and_streaming_missing_cells_are_unknown() {
    for id in ["g36.mzvav.fc02", "g36.mzvav.fc03"] {
        let mut input = Inputs {
            timestamps: vec![0.],
            columns: BTreeMap::from([
                ("mixed_air_temperature".into(), vec![Some(0.)]),
                ("return_air_temperature".into(), vec![Some(20.)]),
                ("outdoor_air_temperature_reference".into(), vec![Some(10.)]),
                ("supply_fan_operating_status".into(), vec![Some(0.)]),
            ]),
        };
        assert!(evaluate(id, &input, &Params::new()).is_err());
        let mut state = RuleState::new(id, &Params::new()).unwrap();
        input
            .columns
            .get_mut("supply_fan_operating_status")
            .unwrap()[0] = Some(1.);
        assert_eq!(state.step(sample(&input, 0)).unwrap().raw, None);
        for params in [
            Params::from([("typo".into(), 0.)]),
            Params::from([("mixedAirError".into(), -1.)]),
            Params::from([("outdoorAirSmoothingSeconds".into(), f64::INFINITY)]),
            Params::from([("testModeDurationSeconds".into(), 7201.)]),
        ] {
            assert!(RuleState::new(id, &params).is_err());
        }
    }
}
