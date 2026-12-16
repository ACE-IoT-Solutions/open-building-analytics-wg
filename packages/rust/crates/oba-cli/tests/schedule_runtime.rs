//! Catalog unavailability precedes file and stdin handling.
use std::process::{Command, Stdio};
#[test]
fn schedule_runtime_availability_precedes_missing_path_and_stdin() {
    for id in [
        "openfdd.sched-1",
        "openfdd.sched-247",
        "openfdd.sched-motor-offhrs",
        "openfdd.short-cycle",
        "missing.rule",
    ] {
        if oba_rules::schedule_runtime::ensure_available(id).is_ok() {
            continue;
        }
        let expected = if oba_rules::describe(id).is_ok() {
            "not_implemented"
        } else {
            "unknown_rule"
        };
        for path in [Some("/nonexistent-schedule-request.jsonl"), None] {
            let mut command = Command::new(env!("CARGO_BIN_EXE_oba-cli"));
            command.args(["schedule-runtime", "--rule", id]);
            if let Some(path) = path {
                command.args(["--request", path]);
            }
            let output = command.stdin(Stdio::null()).output().unwrap();
            assert!(!output.status.success());
            assert!(output.stdout.is_empty());
            let error: serde_json::Value = serde_json::from_slice(&output.stderr).unwrap();
            assert_eq!(error["error"]["kind"], expected);
        }
    }
}

#[test]
fn admitted_schedule_runtime_opens_request_path_and_accepts_empty_stdin() {
    for id in [
        "openfdd.sched-1",
        "openfdd.sched-247",
        "openfdd.sched-motor-offhrs",
        "openfdd.short-cycle",
    ] {
        if oba_rules::schedule_runtime::ensure_available(id).is_err() {
            continue;
        }
        let missing = Command::new(env!("CARGO_BIN_EXE_oba-cli"))
            .args([
                "schedule-runtime",
                "--rule",
                id,
                "--request",
                "/nonexistent-schedule-request.jsonl",
            ])
            .stdin(Stdio::null())
            .output()
            .unwrap();
        assert!(!missing.status.success());
        assert!(missing.stdout.is_empty());
        assert!(!missing.stderr.is_empty());
        let empty = Command::new(env!("CARGO_BIN_EXE_oba-cli"))
            .args(["schedule-runtime", "--rule", id])
            .stdin(Stdio::null())
            .output()
            .unwrap();
        assert!(empty.status.success());
        assert!(empty.stdout.is_empty());
        assert!(empty.stderr.is_empty());
    }
}
