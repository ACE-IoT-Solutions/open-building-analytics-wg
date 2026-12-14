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
    for (id, folder) in [
        ("g36.mzvav.fc02", "fc02"),
        ("g36.mzvav.fc03", "fc03"),
        ("g36.mzvav.fc05", "fc05"),
        ("g36.mzvav.fc06", "fc06"),
        ("g36.mzvav.fc07", "fc07"),
        ("g36.mzvav.fc08", "fc08"),
        ("g36.mzvav.fc09", "fc09"),
        ("g36.mzvav.fc10", "fc10"),
        ("g36.mzvav.fc11", "fc11"),
        ("g36.mzvav.fc12", "fc12"),
        ("g36.mzvav.fc13", "fc13"),
        ("g36.mzvav.fc14", "fc14"),
        ("g36.mzvav.fc15", "fc15"),
    ] {
        let mut cases: Vec<_> = fs::read_dir(root().join(folder).join("vectors"))
            .unwrap()
            .map(|p| p.unwrap().path())
            .collect();
        cases.sort();
        assert!(
            cases.len()
                >= match id {
                    "g36.mzvav.fc06" => 87,
                    "g36.mzvav.fc07" => 76,
                    "g36.mzvav.fc08" => 78,
                    "g36.mzvav.fc09" => 75,
                    "g36.mzvav.fc10" => 72,
                    "g36.mzvav.fc11" => 71,
                    "g36.mzvav.fc12" => 70,
                    "g36.mzvav.fc13" => 82,
                    "g36.mzvav.fc14" => 78,
                    "g36.mzvav.fc15" => 76,
                    "g36.mzvav.fc05" => 65,
                    _ => 52,
                }
        );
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
    for (id, folder) in [
        ("g36.mzvav.fc02", "fc02"),
        ("g36.mzvav.fc03", "fc03"),
        ("g36.mzvav.fc05", "fc05"),
    ] {
        let (params, input) = fixture(&root().join(folder).join(if id == "g36.mzvav.fc05" {
            "vectors/future-mode-not-rehabilitated"
        } else {
            "vectors/future-mode-not-rehabilitated-by-test"
        }));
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

#[test]
fn heating_mean_diagnostics_are_actual_operands_and_state_exclusions_keep_history() {
    let id = "g36.mzvav.fc05";
    let (params, input) = fixture(&root().join("fc05/vectors/independent-window-durations"));
    let out = evaluate(id, &input, &params).unwrap();
    assert_eq!(
        out.diagnostics["averagedSupplyAirTemperature"],
        vec![None, None, Some(12.), Some(16.)]
    );
    assert_eq!(
        out.diagnostics["averagedMixedAirTemperature"],
        vec![None, Some(20.), Some(20.), Some(20.)]
    );
    let (params, input) = fixture(&root().join("fc05/vectors/mixed-mean-vs-current"));
    let out = evaluate(id, &input, &params).unwrap();
    assert_eq!(
        out.diagnostics["averagedSupplyAirTemperature"],
        vec![Some(17.); 4]
    );
    assert_eq!(
        out.diagnostics["averagedMixedAirTemperature"],
        vec![None, None, Some(18.), Some(18.)]
    );
    for (case, active) in [
        ("unsupported-retains-means", 120.),
        ("unknown-state-retains-means", 180.),
    ] {
        let (params, input) = fixture(&root().join("fc05/vectors").join(case));
        let out = evaluate(id, &input, &params).unwrap();
        assert_eq!(
            out.diagnostics["averagedSupplyAirTemperature"],
            vec![None, None, Some(10.), Some(10.)]
        );
        assert_eq!(out.summary.active_seconds, active);
        assert_eq!(out.summary.covered_seconds, 60.);
        assert_eq!(out.summary.fault_seconds, 60.);
    }
}

#[test]
fn heating_requires_state_column_even_off_but_missing_stream_scalar_is_unknown() {
    let (params, mut input) = fixture(&root().join("fc05/vectors/comparison-equality-is-fault"));
    input.columns.remove("operating_state");
    input
        .columns
        .get_mut("supply_fan_operating_status")
        .unwrap()
        .fill(Some(0.));
    assert!(evaluate("g36.mzvav.fc05", &input, &params).is_err());
    input
        .columns
        .get_mut("supply_fan_operating_status")
        .unwrap()
        .fill(Some(1.));
    let mut state = oba_rules::IndependentState::new("g36.mzvav.fc05", &params).unwrap();
    assert_eq!(state.step(sample(&input, 0)).unwrap().raw, None);
    assert!(RuleState::new(
        "g36.mzvav.fc05",
        &Params::from([("supplyFanTemperatureRise".into(), 10.001)])
    )
    .is_err());
    // Preserve the historical public constructor path for the original independent rules.
    assert!(oba_rules::MixedAirState::new("g36.mzvav.fc02", &Params::new()).is_ok());
}

#[test]
fn fraction_diagnostics_distinguish_blocked_rows_false_quality_and_current_operands() {
    let id = "g36.mzvav.fc06";
    let extras = [
        "temperatureSeparation",
        "estimatedOutdoorAirFraction",
        "minimumOutdoorAirFraction",
        "inputEligibility",
    ];
    for case in [
        "gate-off",
        "unsupported-state-2",
        "all-missing-mixed_air_temperature",
        "default-windows",
    ] {
        let (params, input) = fixture(&root().join("fc06/vectors").join(case));
        let out = evaluate(id, &input, &params).unwrap();
        assert_eq!(out.diagnostics.len(), 8);
        for name in extras {
            if case == "default-windows" {
                assert_eq!(out.diagnostics[name][0], None);
            } else {
                assert!(
                    out.diagnostics[name].iter().all(Option::is_none),
                    "{case} {name}"
                );
            }
        }
    }
    let (params, input) = fixture(&root().join("fc06/vectors/missing-mixed_air_temperature"));
    let out = evaluate(id, &input, &params).unwrap();
    for name in extras {
        assert!(out.diagnostics[name][0].is_some());
        assert_eq!(
            out.diagnostics[name][1], None,
            "blocked row must clear {name}"
        );
        assert!(out.diagnostics[name][2].is_some());
    }
    for (case, actual, target) in [
        (
            "separation-below",
            Some(100. * ((14. - 20.) / (14.001 - 20.))),
            Some(20.),
        ),
        ("zero-current-denominator", None, Some(20.)),
        ("zero-total-flow", Some(60.), None),
        ("negative-active-minimum", Some(60.), None),
    ] {
        let (params, input) = fixture(&root().join("fc06/vectors").join(case));
        let out = evaluate(id, &input, &params).unwrap();
        assert_eq!(out.diagnostics["inputEligibility"], vec![Some(0.); 4]);
        assert_eq!(
            out.diagnostics["estimatedOutdoorAirFraction"],
            vec![actual; 4]
        );
        assert_eq!(
            out.diagnostics["minimumOutdoorAirFraction"],
            vec![target; 4]
        );
        assert_eq!(out.raw, vec![None; 4]);
    }
    for (case, estimates, targets) in [
        (
            "negative-estimate-unclamped",
            vec![Some(-20.); 4],
            vec![Some(20.); 4],
        ),
        (
            "min-above-total-unclamped",
            vec![Some(110.00000000000001); 4],
            vec![Some(150.); 4],
        ),
        (
            "tiny-nonzero-denominator",
            vec![None, Some(-629145600.), Some(-629145600.)],
            vec![None, Some(20.), Some(20.)],
        ),
        (
            "current-return-not-mean",
            vec![None, Some(75.), Some(75.)],
            vec![None, Some(20.), Some(20.)],
        ),
    ] {
        let (params, input) = fixture(&root().join("fc06/vectors").join(case));
        let out = evaluate(id, &input, &params).unwrap();
        assert_eq!(out.diagnostics["estimatedOutdoorAirFraction"], estimates);
        assert_eq!(out.diagnostics["minimumOutdoorAirFraction"], targets);
    }
}

#[test]
fn fraction_unrepresentable_arithmetic_is_unknown_and_never_an_infinite_fault() {
    let (params, mut input) = fixture(&root().join("fc06/vectors/upper-above"));
    for (role, values) in [
        ("mixed_air_temperature", [1e308, 14., 14., 14.]),
        ("return_air_temperature", [-1e308, 20., 20., 20.]),
        (
            "outdoor_air_temperature_reference",
            [-1e308 + 1e292, 10., 10., 10.],
        ),
    ] {
        input
            .columns
            .insert(role.into(), values.into_iter().map(Some).collect());
    }
    let out = evaluate("g36.mzvav.fc06", &input, &params).unwrap();
    assert_eq!(out.raw[0], None);
    assert_eq!(out.diagnostics["estimatedOutdoorAirFraction"][0], None);
    assert_eq!(out.diagnostics["inputEligibility"][0], Some(1.));
    assert!(out
        .diagnostics
        .values()
        .flatten()
        .flatten()
        .all(|v| v.is_finite()));
}

#[test]
fn full_heating_uses_one_mean_and_current_controller_signals_without_extra_diagnostics() {
    let id = "g36.mzvav.fc07";
    for (case, means) in [
        ("sat-mean-not-current", vec![None, Some(10.), Some(12.)]),
        (
            "current-setpoint-not-mean",
            vec![None, Some(10.), Some(10.)],
        ),
        ("current-command-not-mean", vec![None, Some(10.), Some(10.)]),
        (
            "command-eligibility-retains-mean",
            vec![None, Some(10.), Some(10.), Some(10.)],
        ),
    ] {
        let (params, input) = fixture(&root().join("fc07/vectors").join(case));
        let out = evaluate(id, &input, &params).unwrap();
        assert_eq!(out.diagnostics.len(), 3);
        assert_eq!(out.diagnostics["averagedSupplyAirTemperature"], means);
        assert!(out.diagnostics.contains_key("modeSuppressed"));
        assert!(out.diagnostics.contains_key("testModeActive"));
    }
    let (params, mut input) = fixture(&root().join("fc07/vectors/command-equality"));
    input
        .columns
        .get_mut("supply_fan_operating_status")
        .unwrap()
        .fill(Some(0.));
    for role in [
        "discharge_air_temperature_setpoint",
        "heating_valve_position_command",
    ] {
        let mut incomplete = input.clone();
        incomplete.columns.remove(role);
        assert!(evaluate(id, &incomplete, &params).is_err());
    }
}

#[test]
fn full_heating_predicate_has_strict_temperature_inclusive_command_and_no_inferred_fraction() {
    use oba_rules::rules::g36::mzvav::fc07::predicate;
    assert_eq!(predicate(19., 20., 99., 1., 99.), Some(false));
    assert_eq!(predicate(18., 20., 99., 1., 99.), Some(true));
    assert_eq!(predicate(18., 20., 98., 1., 99.), Some(false));
    assert_eq!(predicate(18., 20., 0.99, 1., 99.), Some(false));
    for command in [-1., 101., f64::NAN, f64::INFINITY] {
        assert_eq!(predicate(18., 20., command, 1., 99.), None);
    }
}

#[test]
fn free_cooling_rss_has_exact_two_sided_boundaries_and_positive_fan_correction() {
    use oba_rules::rules::g36::mzvav::fc08::predicate;
    for supply in [26., 16.] {
        assert_eq!(predicate(supply, 20., 3., 4., 1.), Some(false));
    }
    for supply in [27., 15.] {
        assert_eq!(predicate(supply, 20., 3., 4., 1.), Some(true));
    }
    assert_eq!(predicate(25.5, 20., 3., 4., 1.), Some(false)); // Max(error)=4 would incorrectly fault4.5.
    assert_eq!(predicate(27., 20., 3., 4., 1.), Some(true)); // Sum(error)=7 would incorrectly miss6.
    assert_eq!(predicate(26., 20., 3., 4., 0.), Some(true)); // Explicit outside-path zero correction.
}

#[test]
fn free_cooling_diagnostics_are_independent_actual_means_and_current_validity_is_separate() {
    let id = "g36.mzvav.fc08";
    let (params, input) = fixture(&root().join("fc08/vectors/independent-changing-means"));
    let out = evaluate(id, &input, &params).unwrap();
    assert_eq!(out.diagnostics.len(), 4);
    assert_eq!(
        out.diagnostics["averagedSupplyAirTemperature"],
        vec![None, Some(20.), Some(40.), Some(40.)]
    );
    assert_eq!(
        out.diagnostics["averagedMixedAirTemperature"],
        vec![None, None, Some(22.), Some(24.)]
    );
    let (params, input) = fixture(&root().join("fc08/vectors/missing-current-sat-known-past-mean"));
    let out = evaluate(id, &input, &params).unwrap();
    assert_eq!(
        out.diagnostics["averagedSupplyAirTemperature"][1],
        Some(28.)
    );
    assert_eq!(out.diagnostics["averagedMixedAirTemperature"][1], Some(20.));
    assert_eq!(out.raw[1], None);
}

#[test]
fn free_cooling_nonfinite_literal_residual_is_unknown_in_both_directions() {
    use oba_rules::rules::g36::mzvav::fc08::predicate;
    assert_eq!(predicate(1e308, -1e308, 1., 3., 1.), None);
    assert_eq!(predicate(-1e308, 1e308, 1., 3., 1.), None);
}

#[test]
fn outdoor_free_cooling_requires_only_outdoor_mean_and_current_setpoint_with_three_diagnostics() {
    let id = "g36.mzvav.fc09";
    for (case, means, raw) in [
        (
            "outdoor-mean-not-current",
            vec![None, Some(24.), Some(22.4)],
            vec![None, Some(true), Some(true)],
        ),
        (
            "current-setpoint-not-mean",
            vec![None, Some(24.), Some(24.)],
            vec![None, Some(false), Some(false)],
        ),
    ] {
        let (params, input) = fixture(&root().join("fc09/vectors").join(case));
        assert!(!input.columns.contains_key("discharge_air_temperature"));
        assert!(!input.columns.contains_key("mixed_air_temperature"));
        let out = evaluate(id, &input, &params).unwrap();
        assert_eq!(out.raw, raw);
        assert_eq!(out.diagnostics.len(), 3);
        assert_eq!(out.diagnostics["averagedOutdoorAirTemperature"], means);
        assert!(out.diagnostics.contains_key("modeSuppressed"));
        assert!(out.diagnostics.contains_key("testModeActive"));
    }
}
