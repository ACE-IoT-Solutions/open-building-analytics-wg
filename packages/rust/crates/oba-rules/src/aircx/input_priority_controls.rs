//! Hand-derived administrative controls, independent of either native evaluator.
use serde_json::Value;
fn check(name: &str) {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("_generated/test-fixtures/docs/evidence/aircx-input-priority-20261216");
    let case: Value =
        serde_json::from_slice(&std::fs::read(root.join(format!("{name}.json"))).unwrap()).unwrap();
    let request = &case["request"];
    let actual = super::native::evaluate_condition(
        request["conditionId"].as_str().unwrap(),
        &request["frame"],
        &request["aircx_binding"],
        request.get("parameters"),
    );
    assert_eq!(actual, case["expected"], "{name}");
}
#[test]
fn escaped_missing_order() {
    check("escaped-missing-order");
}
#[test]
fn missing_before_malformed_rows() {
    check("missing-before-malformed-rows");
}
#[test]
fn missing_root_rows() {
    check("missing-root-rows");
}
#[test]
fn missing_root_columns() {
    check("missing-root-columns");
}
#[test]
fn malformed_rows_only() {
    check("malformed-rows-only");
}
