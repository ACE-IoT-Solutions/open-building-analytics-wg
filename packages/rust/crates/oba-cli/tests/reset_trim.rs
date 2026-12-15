//! Admitted requests reach owned admission; foreign IDs refuse before request paths.
#[test]
fn admitted_family_owns_request_shape_errors() {
    let nonce = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap()
        .as_nanos();
    let path = std::env::temp_dir().join(format!(
        "oba-reset-trim-cli-{}-{nonce}.json",
        std::process::id()
    ));
    std::fs::write(&path, "{}").unwrap();
    for id in ["openfdd.reset-1", "openfdd.trim-1"] {
        let output = std::process::Command::new(env!("CARGO_BIN_EXE_oba-cli"))
            .args([
                "reset-trim",
                "--rule",
                id,
                "--request",
                path.to_str().unwrap(),
            ])
            .output()
            .unwrap();
        assert!(!output.status.success());
        assert!(output.stdout.is_empty());
        let refusal: serde_json::Value = serde_json::from_slice(&output.stderr).unwrap();
        assert_eq!(
            refusal,
            serde_json::json!({"error":{"code":"shape","path":""}})
        );
    }
    std::fs::remove_file(path).unwrap();
}
#[test]
fn foreign_rule_refuses_before_request_path() {
    let output = std::process::Command::new(env!("CARGO_BIN_EXE_oba-cli"))
        .args([
            "reset-trim",
            "--rule",
            "foreign.reset",
            "--request",
            "/nonexistent/reset-trim-request.json",
        ])
        .output()
        .unwrap();
    assert!(!output.status.success());
    assert!(output.stdout.is_empty());
    let refusal: serde_json::Value = serde_json::from_slice(&output.stderr).unwrap();
    assert_eq!(
        refusal,
        serde_json::json!({"error":{"code":"unknown_rule","path":"/ruleId"}})
    );
}
