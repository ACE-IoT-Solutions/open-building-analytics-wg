use oba_rules::{
    evaluate,
    rules::g36::mzvav::{fc10, fc11, fc12},
    Inputs, Params,
};
use std::collections::BTreeMap;
fn input(times: &[f64], states: &[f64], values: Vec<(&str, Vec<f64>)>) -> Inputs {
    let mut columns: BTreeMap<String, Vec<Option<f64>>> = values
        .into_iter()
        .map(|(name, v)| (name.into(), v.into_iter().map(Some).collect()))
        .collect();
    columns.insert(
        "operating_state".into(),
        states.iter().copied().map(Some).collect(),
    );
    columns.insert(
        "supply_fan_operating_status".into(),
        vec![Some(1.); times.len()],
    );
    columns.insert(
        "zone_group_mode_last_changed_at".into(),
        vec![Some(0.); times.len()],
    );
    Inputs {
        timestamps: times.iter().map(|t| 1767225600. + t).collect(),
        columns,
    }
}
#[test]
fn outdoor_pair_strict_rss_boundaries_and_unrepresentable_residuals_are_literal() {
    for m in [25., 15.] {
        assert_eq!(fc10::predicate(m, 20., 3., 4.), Some(false));
    }
    for m in [26., 14.] {
        assert_eq!(fc10::predicate(m, 20., 3., 4.), Some(true));
    }
    assert_eq!(fc10::predicate(24.5, 20., 3., 4.), Some(false));
    assert_eq!(fc10::predicate(1e308, -1e308, 3., 4.), None);
    assert_eq!(fc10::predicate(-1e308, 1e308, 3., 4.), None);
}
#[test]
fn separate_finite_sides_keep_known_comparisons_and_cooling_equality_is_inclusive() {
    assert!(!fc11::predicate(17., 20., 1., 1., 1.));
    assert!(fc11::predicate(16., 20., 1., 1., 1.));
    assert!(fc11::predicate(-1e308, 1e308, 1., 1., 1.));
    assert!(!fc11::predicate(1e308, -1e308, 1., 1., 1.));
    assert!(fc12::predicate(25., 20., 1., 3., 1.));
    assert!(!fc12::predicate(24.5, 20., 1., 3., 1.));
    assert!(fc12::predicate(1e308, -1e308, 1., 3., 1.));
    assert!(!fc12::predicate(-1e308, 1e308, 1., 3., 1.));
}
#[test]
fn arithmetic_unknown_keeps_independent_banks_and_exposes_actual_finite_recovery_means() {
    let input = input(
        &[0., 60., 90., 120., 180.],
        &[3.; 5],
        vec![
            ("mixed_air_temperature", vec![1e308, 27., 27., 27., 27.]),
            (
                "outdoor_air_temperature_reference",
                vec![-1e308, 20., 20., 20., 20.],
            ),
        ],
    );
    let params = Params::from([
        ("mixedAirSmoothingSeconds".into(), 60.),
        ("outdoorAirSmoothingSeconds".into(), 60.),
        ("mixedAirError".into(), 3.),
        ("outdoorAirError".into(), 4.),
        ("confirmationSeconds".into(), 0.),
    ]);
    let out = evaluate("g36.mzvav.fc10", &input, &params).unwrap();
    assert_eq!(
        out.raw,
        vec![None, None, Some(true), Some(true), Some(true)]
    );
    assert_eq!(out.diagnostics.len(), 4);
    assert_eq!(
        out.diagnostics["averagedMixedAirTemperature"][2],
        Some(5e307)
    );
    assert_eq!(
        out.diagnostics["averagedOutdoorAirTemperature"][2],
        Some(-5e307)
    );
    assert_eq!(out.summary.covered_seconds, 90.);
    assert_eq!(out.summary.fault_seconds, 90.);
    assert!(evaluate(
        "g36.mzvav.fc10",
        &input,
        &Params::from([("supplyFanTemperatureRise".into(), 1.)])
    )
    .is_err());
}
#[test]
fn compiled_profiles_bind_current_setpoint_and_preserve_supported_cooling_states() {
    let data = input(
        &[0., 300., 360.],
        &[3.; 3],
        vec![
            ("outdoor_air_temperature_reference", vec![10.; 3]),
            ("discharge_air_temperature_setpoint", vec![20., 5., 5.]),
        ],
    );
    let params = Params::from([
        ("outdoorAirSmoothingSeconds".into(), 300.),
        ("confirmationSeconds".into(), 0.),
    ]);
    let out = evaluate("g36.mzvav.fc11", &data, &params).unwrap();
    assert_eq!(out.raw, vec![None, Some(false), Some(false)]);
    assert_eq!(out.diagnostics.len(), 3);
    assert_eq!(
        out.diagnostics["averagedOutdoorAirTemperature"],
        vec![None, Some(10.), Some(10.)]
    );
    let data = input(
        &[0., 60., 120., 180.],
        &[2., 3., 4., 2.],
        vec![
            ("discharge_air_temperature", vec![25.; 4]),
            ("mixed_air_temperature", vec![20.; 4]),
        ],
    );
    let params = Params::from([
        ("supplyAirSmoothingSeconds".into(), 0.),
        ("mixedAirSmoothingSeconds".into(), 0.),
        ("confirmationSeconds".into(), 120.),
    ]);
    let out = evaluate("g36.mzvav.fc12", &data, &params).unwrap();
    assert_eq!(out.raw, vec![Some(true); 4]);
    assert_eq!(
        out.confirmed,
        vec![Some(false), Some(false), Some(true), Some(true)]
    );
    assert_eq!(out.summary.fault_seconds, 60.);
    assert_eq!(out.diagnostics.len(), 4);
}
