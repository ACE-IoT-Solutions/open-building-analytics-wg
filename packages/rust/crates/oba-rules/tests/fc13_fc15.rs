use oba_rules::{
    evaluate,
    rules::g36::mzvav::{fc13, fc14, fc15},
    Inputs, Params,
};
use std::collections::BTreeMap;
#[test]
fn current_cooling_percent_domain_and_strict_temperature_are_literal() {
    assert_eq!(fc13::predicate(22., 20., 99., 1., 99.), Some(true));
    assert_eq!(fc13::predicate(21., 20., 100., 1., 99.), Some(false));
    assert_eq!(fc13::predicate(22., 20., 98., 1., 99.), Some(false));
    for command in [-1., 101., f64::NAN] {
        assert_eq!(fc13::predicate(22., 20., command, 1., 99.), None);
    }
}
#[test]
fn coil_differences_are_signed_inclusive_and_use_distinct_fan_signs() {
    assert_eq!(fc14::predicate(24., 20., 3., 4., 1.), Some(true));
    assert_eq!(fc14::predicate(23.5, 20., 3., 4., 1.), Some(false));
    assert_eq!(fc14::predicate(19., 20., 0., 0., 1.), Some(true));
    assert_eq!(fc14::predicate(18.5, 20., 0., 0., 1.), Some(false));
    assert_eq!(fc15::predicate(20., 26., 3., 4., 1.), Some(true));
    assert_eq!(fc15::predicate(20., 25., 3., 4., 1.), Some(false));
    assert_eq!(fc15::predicate(26., 20., 3., 4., 1.), Some(false));
    for (a, b) in [(1e308, -1e308), (-1e308, 1e308)] {
        assert_eq!(fc14::predicate(a, b, 3., 4., 1.), None);
        assert_eq!(fc15::predicate(a, b, 3., 4., 1.), None);
    }
}
#[test]
fn actual_port_and_mixed_supply_columns_do_not_supply_reference_bindings() {
    let columns = BTreeMap::from([
        ("cooling_coil_inlet_air_temperature".into(), vec![Some(24.)]),
        (
            "cooling_coil_outlet_air_temperature".into(),
            vec![Some(20.)],
        ),
        ("mixed_air_temperature".into(), vec![Some(24.)]),
        ("discharge_air_temperature".into(), vec![Some(20.)]),
        ("operating_state".into(), vec![Some(1.)]),
        ("supply_fan_operating_status".into(), vec![Some(1.)]),
        ("zone_group_mode_last_changed_at".into(), vec![Some(0.)]),
    ]);
    let error = evaluate(
        "g36.mzvav.fc14",
        &Inputs {
            timestamps: vec![1767225600.],
            columns,
        },
        &Params::new(),
    )
    .unwrap_err();
    assert!(error.contains("cooling_coil_entering_air_temperature_reference"));
}
