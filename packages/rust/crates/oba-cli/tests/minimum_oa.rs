//! Predeclared boundary-only checks; no detector values or expected science are computed.
use serde_json::{json, Value};
use std::{
    fs,
    process::Command,
    time::{SystemTime, UNIX_EPOCH},
};
const PROFILE: &str = "openfdd-minimum-oa-postgres-16b34032-v1";
const RULE: &str = "openfdd.oa-1";
fn physically_declared() -> bool {
    let card: Value = serde_json::from_str(include_str!(
        "../../oba-rules/bundle/rules/openfdd/oa-1/card.yaml"
    ))
    .unwrap();
    match card["implementations"]["rust"]["profiles"][PROFILE]["status"].as_str() {
        Some("not_implemented") => false,
        Some("implemented") => true,
        _ => panic!("Normal source must have a reviewed exact profile state"),
    }
}
fn expected(code: &str, message: &str) -> Value {
    json!({"profileId":PROFILE,"ruleId":RULE,
        "error":{"code":code,"path":"","message":message,"sourceSqlState":null}})
}
#[test]
fn unknown_selector_never_opens_a_missing_raw_file() {
    let output = Command::new(env!("CARGO_BIN_EXE_oba-cli"))
        .args([
            "minimum-oa",
            "--rule",
            "unknown-rule",
            "--request",
            "/nonexistent-oba-minimum-oa-input/no-request.json",
        ])
        .output()
        .unwrap();
    assert_eq!(output.status.code(), Some(1));
    let actual: Value = serde_json::from_slice(&output.stdout).unwrap();
    let wanted = if physically_declared() {
        expected("rule_identity", "Expected exact OA-1 rule selector.")
    } else {
        expected("profile_unavailable", "OA-1 profile is unavailable.")
    };
    assert_eq!(actual, wanted);
    assert!(output.stderr.is_empty());
}
#[test]
fn physical_availability_precedes_exact_utf8_refusal() {
    let suffix = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap()
        .as_nanos();
    let path = std::env::temp_dir().join(format!(
        "oba-minimum-oa-poison-{}-{suffix}.json",
        std::process::id()
    ));
    let mut options = fs::OpenOptions::new();
    let mut file = options.write(true).create_new(true).open(&path).unwrap();
    std::io::Write::write_all(&mut file, b"\xff{not-json").unwrap();
    drop(file);
    let output = Command::new(env!("CARGO_BIN_EXE_oba-cli"))
        .args(["minimum-oa", "--rule", RULE, "--request"])
        .arg(&path)
        .output()
        .unwrap();
    fs::remove_file(path).unwrap();
    assert_eq!(output.status.code(), Some(1));
    let actual: Value = serde_json::from_slice(&output.stdout).unwrap();
    let wanted = if physically_declared() {
        expected("strict_json", "Request must be strict UTF-8 JSON.")
    } else {
        expected("profile_unavailable", "OA-1 profile is unavailable.")
    };
    assert_eq!(actual, wanted);
    assert!(output.stderr.is_empty());
}
