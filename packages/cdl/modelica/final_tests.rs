//! Metadata-only final qualifier controls. No fault execution.
use super::final_qualifier;
use cdl_model::Annotation;

#[test]
fn editable_and_locked_defaults_remain_distinct() {
    assert!(!final_qualifier(None, false).unwrap());
    assert!(final_qualifier(None, true).unwrap());
    assert!(!final_qualifier(Some(&Annotation::Boolean(false)), false).unwrap());
}
#[test]
fn imported_final_annotation_is_preserved() {
    assert!(final_qualifier(Some(&Annotation::Boolean(true)), false).unwrap());
    assert!(final_qualifier(Some(&Annotation::Boolean(true)), true).unwrap());
}
#[test]
fn contradictory_metadata_is_rejected() {
    assert!(final_qualifier(Some(&Annotation::Boolean(false)), true).is_err());
}
#[test]
fn final_annotation_is_strictly_boolean() {
    for value in [
        Annotation::Integer(1),
        Annotation::String("true".into()),
        Annotation::Null,
        Annotation::Array(vec![]),
    ] {
        assert!(final_qualifier(Some(&value), false).is_err());
    }
}
