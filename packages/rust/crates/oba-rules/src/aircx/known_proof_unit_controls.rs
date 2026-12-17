//! Later independent static selector/unit controls. No observation arithmetic.
use serde_json::Value;
fn check(name: &str) {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("_generated/test-fixtures/docs/evidence/aircx-known-proof-units-20261217");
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
    if let Ok(directory) = std::env::var("OBA_AIRCX_KNOWN_UNIT_PROOF") {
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
#[test]
fn mean_speed_unit_one() {
    check("mean-speed-unit-one");
}
#[test]
fn status_any_unit_percent() {
    check("status-any-unit-percent");
}
