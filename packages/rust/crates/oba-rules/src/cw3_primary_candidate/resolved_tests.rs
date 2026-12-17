//! Independent predeclared source controls over numeric measurements only.
use super::{physical::Evidence, resolved};
fn evidence(columns: Vec<(&str, Vec<Option<f64>>)>) -> Evidence {
    Evidence {
        rows: columns.first().map_or(0, |(_, values)| values.len()),
        columns: columns
            .into_iter()
            .map(|(name, values)| (name.into(), values))
            .collect(),
    }
}
#[test]
fn independent_whole_column_selection_and_binding_context() {
    let input = evidence(vec![
        ("operating_status", vec![Some(0.0), None]),
        ("pump_operating_status", vec![Some(1.0); 2]),
    ]);
    for marker in [false, true] {
        let (values, name) = resolved::derive(&input, marker).unwrap();
        assert_eq!(name, "operating_status");
        assert_eq!(resolved::on(values), vec![false, false]);
    }
    let input = evidence(vec![
        ("operating_status", vec![None; 2]),
        ("pump_operating_status", vec![Some(1.0); 2]),
    ]);
    assert!(resolved::derive(&input, true).is_none());
    let (values, name) = resolved::derive(&input, false).unwrap();
    assert_eq!(name, "pump_operating_status");
    assert_eq!(resolved::on(values), vec![true, true]);
    for (first, last) in [
        ("supply_fan_operating_status", "pump_operating_status"),
        ("supply_fan_command", "chilled_water_pump_command"),
    ] {
        let input = evidence(vec![(last, vec![Some(1.0)]), (first, vec![Some(0.0)])]);
        let (values, name) = resolved::derive(&input, false).unwrap();
        assert_eq!(name, first);
        assert_eq!(resolved::on(values), vec![false]);
    }
    assert!(resolved::derive(&evidence(vec![]), false).is_none());
}
#[test]
fn independent_fractional_flags_and_strict_threshold() {
    assert!(resolved::enabled(None, 0.9));
    assert!(!resolved::enabled(Some(0.0), 1.0));
    assert!(!resolved::enabled(None, -1.1));
    let above = f64::from_bits(0.05f64.to_bits() + 1);
    assert_eq!(
        resolved::on(&[Some(0.05), Some(above), None, Some(-0.0)]),
        vec![false, true, false, false]
    );
}
