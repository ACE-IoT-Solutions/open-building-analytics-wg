use oba_rules::{core::State, evaluate, Inputs, Params, Sample};
use std::collections::BTreeMap;
fn input(times: Vec<f64>, status: Vec<Option<f64>>) -> Inputs {
    let n = times.len();
    Inputs {
        timestamps: times,
        columns: BTreeMap::from([
            ("supply_fan_operating_status".into(), status),
            ("sensor_value".into(), vec![Some(5.); n]),
        ]),
    }
}
#[test]
fn reject_invalid_times_and_overrides() {
    let bad = input(vec![0., 0.], vec![Some(1.); 2]);
    assert!(evaluate("oba.sensor.flatline", &bad, &Params::new()).is_err());
    let bad = input(vec![0., f64::NAN], vec![Some(1.); 2]);
    assert!(evaluate("oba.sensor.flatline", &bad, &Params::new()).is_err());
    assert!(State::new("oba.sensor.flatline", &Params::from([("bogus".into(), 1.)])).is_err());
    assert!(State::new(
        "oba.sensor.flatline",
        &Params::from([("windowSeconds".into(), 0.)])
    )
    .is_err());
}
#[test]
fn arbitrary_chunk_boundaries_preserve_state() {
    let values = input(
        (0..20).map(|i| f64::from(i * 60)).collect(),
        vec![Some(1.); 20],
    );
    let mut state = State::new("oba.sensor.flatline", &Params::new()).unwrap();
    for chunk in (0..20).collect::<Vec<_>>().chunks(3) {
        for i in chunk {
            state
                .step(Sample {
                    timestamp: values.timestamps[*i],
                    values: values
                        .columns
                        .iter()
                        .map(|(k, c)| (k.clone(), c[*i]))
                        .collect(),
                })
                .unwrap();
        }
    }
    assert_eq!(
        evaluate("oba.sensor.flatline", &values, &Params::new()).unwrap(),
        state.finish()
    );
    assert_eq!(state.finish().summary.fault_seconds, 540.);
}
#[test]
fn unknown_proof_never_becomes_pass() {
    let result = evaluate(
        "oba.sensor.flatline",
        &input(vec![0., 60., 120.], vec![None; 3]),
        &Params::new(),
    )
    .unwrap();
    assert_eq!(result.summary.status, "not_assessed");
    assert_eq!(result.summary.covered_seconds, 0.);
}
#[test]
fn weighted_mean_excludes_current_observation() {
    // At t120, (100*30+300*90)/120=250, above threshold250-25=225.
    // At t180, (300*60+0*60)/120=150, below225; current900 has no duration.
    let times = vec![0., 30., 120., 180.];
    let values = Inputs {
        timestamps: times,
        columns: BTreeMap::from([
            ("supply_fan_operating_status".into(), vec![Some(1.); 4]),
            (
                "zone_group_mode_last_changed_at".into(),
                vec![Some(-10000.); 4],
            ),
            (
                "discharge_air_static_pressure".into(),
                [100., 300., 0., 900.].map(Some).to_vec(),
            ),
            (
                "discharge_air_static_pressure_setpoint".into(),
                vec![Some(250.); 4],
            ),
            ("supply_fan_speed_command".into(), vec![Some(100.); 4]),
        ]),
    };
    let result = evaluate(
        "g36.mzvav.fc01",
        &values,
        &Params::from([
            ("smoothingSeconds".into(), 120.),
            ("confirmationSeconds".into(), 0.),
        ]),
    )
    .unwrap();
    assert_eq!(result.raw, vec![None, None, Some(false), Some(true)]);
    assert_eq!(result.summary.covered_seconds, 60.);
    assert_eq!(result.summary.fault_seconds, 0.);
    assert_eq!(
        result.diagnostics["averagedPressure"],
        vec![None, None, Some(250.), Some(150.)]
    );
    assert_eq!(
        result.diagnostics["rawInstant"],
        vec![Some(1.), Some(0.), Some(1.), Some(0.)]
    );
}
#[test]
fn transition_window_left_edge_is_excluded() {
    // At120, transitions60,120 count2; at180, event60 drops out, leaving only120.
    let values = Inputs {
        timestamps: vec![0., 60., 120., 180.],
        columns: BTreeMap::from([
            ("supply_fan_operating_status".into(), vec![Some(1.); 4]),
            (
                "zone_group_mode_last_changed_at".into(),
                vec![Some(-10000.); 4],
            ),
            (
                "operating_state".into(),
                [1., 2., 3., 3.].map(Some).to_vec(),
            ),
        ]),
    };
    let result = evaluate(
        "g36.mzvav.fc04",
        &values,
        &Params::from([
            ("windowSeconds".into(), 120.),
            ("maxTransitions".into(), 1.),
            ("confirmationSeconds".into(), 0.),
        ]),
    )
    .unwrap();
    assert_eq!(result.raw, vec![None, None, Some(true), Some(false)]);
    assert_eq!(result.summary.fault_seconds, 60.);
    assert_eq!(
        result.diagnostics["transitionCount"],
        vec![None, None, Some(2.), Some(1.)]
    );
}
#[test]
fn gap_at_limit_is_covered_but_larger_gap_resets_history() {
    let values = input(vec![0., 60., 120., 181., 241.], vec![Some(1.); 5]);
    let result = evaluate(
        "oba.sensor.flatline",
        &values,
        &Params::from([
            ("windowSeconds".into(), 60.),
            ("maxGapSeconds".into(), 60.),
            ("confirmationSeconds".into(), 0.),
        ]),
    )
    .unwrap();
    assert_eq!(
        result.raw,
        vec![None, Some(true), Some(true), None, Some(true)]
    );
    assert_eq!(result.summary.active_seconds, 180.);
    assert_eq!(result.summary.covered_seconds, 60.);
    assert_eq!(result.summary.fault_seconds, 60.);
}
fn pressure_input(times: Vec<f64>, changed: f64) -> Inputs {
    let n = times.len();
    Inputs {
        timestamps: times,
        columns: BTreeMap::from([
            ("supply_fan_operating_status".into(), vec![Some(1.); n]),
            (
                "zone_group_mode_last_changed_at".into(),
                vec![Some(changed); n],
            ),
            ("discharge_air_static_pressure".into(), vec![Some(200.); n]),
            (
                "discharge_air_static_pressure_setpoint".into(),
                vec![Some(250.); n],
            ),
            ("supply_fan_speed_command".into(), vec![Some(100.); n]),
        ]),
    }
}
#[test]
fn sparse_test_expiry_splits_time_without_extra_original_outputs() {
    let result = evaluate(
        "g36.mzvav.fc01",
        &pressure_input(vec![0., 240.], 0.),
        &Params::from([
            ("smoothingSeconds".into(), 0.),
            ("modeDelaySeconds".into(), 0.),
            ("confirmationSeconds".into(), 120.),
            ("testModeStartedAt".into(), 0.),
            ("testModeDurationSeconds".into(), 30.),
        ]),
    )
    .unwrap();
    assert_eq!(result.confirmed, vec![Some(true), Some(true)]);
    assert_eq!(result.timeline.timestamps, vec![0., 30., 240.]);
    assert_eq!(
        result.timeline.confirmed,
        vec![Some(true), Some(false), Some(true)]
    );
    assert_eq!(result.summary.fault_seconds, 30.);
    assert_eq!(result.summary.covered_seconds, 240.);
}
#[test]
fn sparse_test_start_does_not_backdate_override() {
    let result = evaluate(
        "g36.mzvav.fc01",
        &pressure_input(vec![0., 120.], 0.),
        &Params::from([
            ("smoothingSeconds".into(), 0.),
            ("modeDelaySeconds".into(), 1000.),
            ("testModeStartedAt".into(), 30.),
            ("testModeDurationSeconds".into(), 30.),
        ]),
    )
    .unwrap();
    assert_eq!(result.raw, vec![None, None]);
    assert_eq!(result.timeline.timestamps, vec![0., 30., 60., 120.]);
    assert_eq!(result.timeline.raw, vec![None, Some(true), None, None]);
    assert_eq!(result.summary.fault_seconds, 30.);
    assert_eq!(result.summary.covered_seconds, 30.);
}
#[test]
fn invalid_future_mode_observation_cannot_rehabilitate_at_virtual_event() {
    let result = evaluate(
        "g36.mzvav.fc01",
        &pressure_input(vec![0., 120.], 100.),
        &Params::from([
            ("smoothingSeconds".into(), 0.),
            ("modeDelaySeconds".into(), 0.),
            ("confirmationSeconds".into(), 0.),
            ("testModeStartedAt".into(), 110.),
            ("testModeDurationSeconds".into(), 5.),
        ]),
    )
    .unwrap();
    assert_eq!(result.raw, vec![None, Some(true)]);
    assert_eq!(result.timeline.raw, vec![None, None, None, Some(true)]);
    assert_eq!(result.summary.fault_seconds, 0.);
    assert_eq!(result.summary.covered_seconds, 0.);
}
#[test]
fn batch_missing_required_column_is_an_error_even_when_equipment_is_off() {
    let mut inputs = input(vec![0., 60.], vec![Some(0.); 2]);
    inputs.columns.remove("sensor_value");
    let error = evaluate("oba.sensor.flatline", &inputs, &Params::new()).unwrap_err();
    assert_eq!(error, "Missing required column: sensor_value");
    // A declared column containing nulls is valid input shape, distinct from absent columns.
    inputs.columns.insert("sensor_value".into(), vec![None; 2]);
    inputs
        .columns
        .insert("supply_fan_operating_status".into(), vec![Some(1.); 2]);
    let output = evaluate("oba.sensor.flatline", &inputs, &Params::new()).unwrap();
    assert_eq!(output.raw, vec![None, None]);
    assert_eq!(output.summary.reason.as_deref(), Some("no_coverage"));
}
#[test]
fn streaming_missing_scalar_remains_unknown_instead_of_a_shape_error() {
    let mut state = State::new("oba.sensor.flatline", &Params::new()).unwrap();
    for timestamp in [0., 60.] {
        let result = state
            .step(Sample {
                timestamp,
                values: BTreeMap::from([("supply_fan_operating_status".into(), Some(1.))]),
            })
            .unwrap();
        assert_eq!(result.raw, None);
    }
    assert_eq!(
        state.finish().summary.reason.as_deref(),
        Some("no_coverage")
    );
}

#[test]
fn snapshots_remain_owned_and_streaming_can_continue_after_finish() {
    let params = Params::from([
        ("windowSeconds".into(), 60.),
        ("confirmationSeconds".into(), 0.),
    ]);
    let inputs = input(vec![0., 60., 120.], vec![Some(1.); 3]);
    let mut state = State::new("oba.sensor.flatline", &params).unwrap();
    for index in 0..2 {
        state
            .step(Sample {
                timestamp: inputs.timestamps[index],
                values: inputs
                    .columns
                    .iter()
                    .map(|(name, values)| (name.clone(), values[index]))
                    .collect(),
            })
            .unwrap();
    }
    let snapshot = state.finish();
    assert_eq!(snapshot.raw, vec![None, Some(true)]);
    state
        .step(Sample {
            timestamp: 120.,
            values: inputs
                .columns
                .iter()
                .map(|(name, values)| (name.clone(), values[2]))
                .collect(),
        })
        .unwrap();
    assert_eq!(snapshot.raw, vec![None, Some(true)]);
    assert_eq!(snapshot.summary.fault_seconds, 0.);
    assert_eq!(
        state.finish(),
        evaluate("oba.sensor.flatline", &inputs, &params).unwrap()
    );
    assert_eq!(state.finish().summary.fault_seconds, 60.);
}
