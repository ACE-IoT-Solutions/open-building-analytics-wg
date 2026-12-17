//! Predeclared boundary-only checks; no detector values or expected science are computed.
use serde_json::{json, Value};
use std::{
    fs,
    process::Command,
    time::{SystemTime, UNIX_EPOCH},
};
const PROFILE: &str = "openfdd-chw-low-dt-postgres-16b34032-v1";
const RULE: &str = "openfdd.chw-1";
fn physically_declared() -> bool {
    let card: Value = serde_json::from_str(include_str!(
        "../../oba-rules/bundle/rules/openfdd/chw-1/card.yaml"
    ))
    .unwrap();
    match card["implementations"]["rust"]["profiles"][PROFILE]["status"].as_str() {
        Some("not_implemented") => false,
        Some("implemented") => true,
        _ => panic!("Normal source must have a reviewed exact profile state"),
    }
}
fn assert_refusal(actual: Value, code: &str) {
    // The diagnostic schema fixes identity, code and shape; native prose is free text.
    let message = actual["error"]["message"].as_str().unwrap();
    assert!(!message.is_empty());
    assert_eq!(
        actual,
        json!({"profileId":PROFILE,"ruleId":RULE,
            "error":{"code":code,"path":"","message":message}})
    );
}
#[test]
fn unknown_selector_never_opens_a_missing_raw_file() {
    let output = Command::new(env!("CARGO_BIN_EXE_oba-cli"))
        .args([
            "chilled-water",
            "--rule",
            "unknown-rule",
            "--request",
            "/nonexistent-oba-chilled-water-input/no-request.json",
        ])
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(1));
    let actual: Value = serde_json::from_slice(&output.stdout).unwrap();
    let code = if physically_declared() {
        "rule_identity"
    } else {
        "profile_unavailable"
    };
    assert_refusal(actual, code);
    assert!(output.stderr.is_empty());
}
#[test]
fn physical_availability_precedes_exact_utf8_refusal() {
    let suffix = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap()
        .as_nanos();
    let path = std::env::temp_dir().join(format!(
        "oba-chilled-water-poison-{}-{suffix}.json",
        std::process::id()
    ));
    let mut options = fs::OpenOptions::new();
    let mut file = options.write(true).create_new(true).open(&path).unwrap();
    std::io::Write::write_all(&mut file, b"\xff{not-json").unwrap();
    drop(file);
    let output = Command::new(env!("CARGO_BIN_EXE_oba-cli"))
        .args(["chilled-water", "--rule", RULE, "--request"])
        .arg(&path)
        .output()
        .unwrap();
    fs::remove_file(path).unwrap();
    assert_eq!(output.status.code(), Some(1));
    let actual: Value = serde_json::from_slice(&output.stdout).unwrap();
    let code = if physically_declared() {
        "strict_json"
    } else {
        "profile_unavailable"
    };
    assert_refusal(actual, code);
    assert!(output.stderr.is_empty());
}
