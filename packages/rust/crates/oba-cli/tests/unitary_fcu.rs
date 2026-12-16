//! Actual catalog admission precedes opening caller input files.
#[test]
fn unavailable_or_unknown_precedes_missing_path() {
    for id in [
        "g36.fcu.fc01",
        "g36.fcu.fc02",
        "g36.fcu.fc03",
        "g36.fcu.fc04",
        "g36.fcu.fc05",
        "missing.fcu",
    ] {
        let output = std::process::Command::new(env!("CARGO_BIN_EXE_oba-cli"))
            .args([
                "unitary-fcu",
                "--rule",
                id,
                "--request",
                "/definitely/missing/fcu.jsonl",
            ])
            .output()
            .unwrap();
        assert!(!output.status.success());
        assert!(output.stdout.is_empty());
        let error: serde_json::Value = serde_json::from_slice(&output.stderr).unwrap();
        assert_eq!(
            error["error"]["code"],
            if id == "missing.fcu" {
                "unknown_rule"
            } else {
                "not_implemented"
            }
        );
    }
}
