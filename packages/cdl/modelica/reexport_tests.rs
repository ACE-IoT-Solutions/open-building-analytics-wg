//! Predefined imported-default controls, not rule numerical tests.
use super::*;

fn original() -> Document {
    cxf::from_json(
        include_str!("../rules/g36.mzvav.fc01.jsonld"),
        &cxf::core_library(),
    )
    .unwrap()
}
fn set_binding(document: &mut Document, value: Value) {
    document
        .root
        .assignments
        .iter_mut()
        .find(|a| a.name == "pressureError")
        .unwrap()
        .value = value;
}
#[test]
fn exact_defaults_and_absent_bindings_project_without_overrides() {
    let document = original();
    let normalized = redundant_defaults(&document).unwrap();
    assert!(normalized.root.assignments.is_empty());
    assert!(!document.root.assignments.is_empty());
    let mut absent = document.clone();
    absent.root.assignments.clear();
    assert!(redundant_defaults(&absent).is_ok());
}
#[test]
fn exact_small_integer_real_coordinate_is_allowed() {
    let mut document = original();
    set_binding(&mut document, Value::Integer(25));
    assert!(redundant_defaults(&document).is_ok());
}
#[test]
fn changed_unknown_duplicate_and_partial_bindings_are_rejected() {
    let base = original();
    let mut changed = base.clone();
    set_binding(&mut changed, Value::Real(26.));
    assert!(redundant_defaults(&changed).is_err());
    let mut unknown = base.clone();
    unknown.root.assignments[0].name = "unknown".into();
    assert!(redundant_defaults(&unknown).is_err());
    let mut duplicate = base.clone();
    duplicate.root.assignments[1] = duplicate.root.assignments[0].clone();
    assert!(redundant_defaults(&duplicate).is_err());
    let mut partial = base;
    partial.root.assignments.truncate(1);
    assert!(redundant_defaults(&partial).is_err());
}
#[test]
fn nonfinite_large_integer_and_one_ulp_mismatches_are_rejected() {
    for value in [
        Value::Real(f64::INFINITY),
        Value::Real(f64::NAN),
        Value::Integer((1_i64 << 53) + 1),
        Value::Real(f64::from_bits(25_f64.to_bits() + 1)),
    ] {
        let mut document = original();
        set_binding(&mut document, value);
        assert!(redundant_defaults(&document).is_err());
    }
    let mut document = original();
    let declaration = document
        .library
        .classes
        .get_mut(&document.root.class)
        .unwrap()
        .parameters
        .iter_mut()
        .find(|p| p.name == "pressureError")
        .unwrap();
    declaration.default = Some(Value::Integer((1_i64 << 53) + 1));
    declaration.min = None;
    declaration.max = None;
    set_binding(&mut document, Value::Integer((1_i64 << 53) + 1));
    assert!(redundant_defaults(&document).is_err());
}
#[test]
fn signed_zero_is_not_silently_rewritten() {
    let mut document = original();
    document
        .library
        .classes
        .get_mut(&document.root.class)
        .unwrap()
        .parameters
        .iter_mut()
        .find(|p| p.name == "pressureError")
        .unwrap()
        .default = Some(Value::Real(0.));
    set_binding(&mut document, Value::Real(-0.));
    assert!(redundant_defaults(&document).is_err());
}

#[test]
fn declared_unqualified_references_are_preserved_but_unknown_expressions_refuse() {
    let mut document = original();
    let prefix = format!("{}. pressureError", document.root.name).replace(". ", ".");
    let class = document
        .library
        .classes
        .get_mut(&document.root.class)
        .unwrap();
    let assignment = class
        .body
        .as_mut()
        .unwrap()
        .instances
        .iter_mut()
        .flat_map(|instance| instance.assignments.iter_mut())
        .find(|binding| matches!(&binding.value, Value::Expr(name) if name == &prefix))
        .unwrap();
    assignment.value = Value::Expr("pressureError".into());
    assert!(redundant_defaults(&document).is_ok());
    for expression in ["unknown", "pressureError + 1", "other.pressureError"] {
        let mut bad = document.clone();
        let class = bad.library.classes.get_mut(&bad.root.class).unwrap();
        let assignment = class
            .body
            .as_mut()
            .unwrap()
            .instances
            .iter_mut()
            .flat_map(|instance| instance.assignments.iter_mut())
            .find(|binding| matches!(&binding.value, Value::Expr(name) if name == "pressureError"))
            .unwrap();
        assignment.value = Value::Expr(expression.into());
        assert!(redundant_defaults(&bad).is_err());
    }
}
