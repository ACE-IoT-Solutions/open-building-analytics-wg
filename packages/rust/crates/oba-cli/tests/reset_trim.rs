//! The dedicated CLI refuses unadmitted cards before opening any request path.
#[test]
fn capability_precedes_request_path() {
    for id in ["openfdd.reset-1", "openfdd.trim-1"] {
        let output = std::process::Command::new(env!("CARGO_BIN_EXE_oba-cli"))
            .args([
                "reset-trim",
                "--rule",
                id,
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
            serde_json::json!({"error":{"code":"not_implemented","path":"/ruleId"}})
        );
    }
}
