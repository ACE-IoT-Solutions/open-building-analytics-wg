//! Public CLI priority and exact-JSON transport regression checks.
use serde_json::{json, Value};
use std::{fs, process::Command};
fn run(id: &str, request: &str) -> (bool, Value) {
    let output = Command::new(env!("CARGO_BIN_EXE_oba-cli"))
        .args(["vpacc", "--rule", id, "--request", request])
        .output()
        .unwrap();
    (
        output.status.success(),
        serde_json::from_slice(&output.stdout).unwrap(),
    )
}
#[test]
fn vpacc_cli_availability_before_file_access_and_exact_request_decode() {
    let (ok, error) = run("unknown-vpacc-id", "/nonexistent-vpacc-request.json");
    assert!(!ok);
    assert_eq!(
        error["error"],
        json!({"code":"unknown_rule","path":"/ruleId"})
    );
    let id = "vpacc.airflow";
    let available = oba_rules::require_native(id).is_ok();
    let (ok, error) = run(id, "/nonexistent-vpacc-request.json");
    assert!(!ok);
    assert_eq!(
        error["error"]["code"],
        if available {
            "invalid_configuration"
        } else {
            "not_implemented"
        }
    );
    assert_eq!(
        error["error"]["path"],
        if available { "/request" } else { "/ruleId" }
    );
    let path = std::env::temp_dir().join(format!("oba-vpacc-cli-{}.json", std::process::id()));
    fs::write(&path, "{\"params\":{\"coverageFloor\":1e999}}").unwrap();
    let (_, error) = run(id, path.to_str().unwrap());
    assert_eq!(
        error["error"]["code"],
        if available {
            "invalid_parameter"
        } else {
            "not_implemented"
        }
    );
    if available {
        fs::write(&path,r#"{"frame":1e999,"vpaccBinding":{"policyId":"oba-vpacc-6964-corrected-60s-v1","channel":"vpacc.airflow","hardwareId":"box","structural":{"pressureIndependent":false},"occupancyEncoding":{"kind":"boolean"},"roles":null,"calibration":1e999}}"#).unwrap();
        let (ok, value) = run(id, path.to_str().unwrap());
        assert!(ok);
        assert_eq!(value["summary"]["reason"], "structural_unavailable");
        assert_eq!(value.as_object().unwrap().len(), 5);
        fs::write(&path, r#"{"frame":NaN}"#).unwrap();
        let (_, error) = run(id, path.to_str().unwrap());
        assert_eq!(
            error["error"],
            json!({"code":"invalid_configuration","path":""})
        );
    }
    fs::remove_file(path).unwrap();
}
