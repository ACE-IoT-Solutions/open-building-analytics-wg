//! Frozen static admission controls. No detector rows or generated science expected.
use serde_json::Value;
fn check(name: &str) {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("_generated/test-fixtures/docs/evidence/aircx-static-priority-20261217");
    let case: Value =
        serde_json::from_slice(&std::fs::read(root.join(format!("{name}.json"))).unwrap()).unwrap();
    let request = &case["request"];
    let actual = match super::evaluate_condition(
        request["conditionId"].as_str().unwrap(),
        &request["frame"],
        request.get("parameters"),
        &request["aircx_binding"],
    ) {
        Ok(output) => serde_json::to_value(output).unwrap(),
        Err(error) => error.envelope(),
    };
    if let Ok(directory) = std::env::var("OBA_AIRCX_STATIC_PROOF") {
        let output = std::path::Path::new(&directory).join("rust");
        std::fs::create_dir_all(&output).unwrap();
        std::fs::write(
            output.join(format!("{name}.json")),
            serde_json::to_vec_pretty(&actual).unwrap(),
        )
        .unwrap();
    }
    assert_eq!(actual, case["expected"], "{name}");
}
macro_rules! controls {
    ($($test:ident => $name:literal),* $(,)?) => { $(#[test] fn $test() { check($name); })* };
}
controls! {
    profile_unknown => "profile-before-unknown-key",
    condition_unknown => "condition-before-unknown-key",
    group_unknown => "group-before-unknown-key",
    identities => "all-three-identities",
    equipment_profile => "profile-with-empty-equipment",
    zone_unknown => "unknown-timezone",
    zone_empty => "empty-timezone",
    zone_nontext => "nontext-timezone",
    proof_one => "unknown-proof-unit-one",
    proof_percent => "unknown-proof-unit-percent",
    proof_invalid_unit => "unknown-proof-invalid-unit",
    proof_nontext => "nontext-proof-unit-one",
    proof_nontext_invalid_unit => "nontext-proof-invalid-unit",
    proof_empty_id => "unknown-proof-empty-cohort-id",
}
