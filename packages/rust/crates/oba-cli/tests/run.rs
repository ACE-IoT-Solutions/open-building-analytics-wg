//! Exercise the public command using existing independently derived vector evidence.
use serde_json::{json, Value};
use std::{
    fs,
    path::PathBuf,
    process::Command,
    sync::atomic::{AtomicUsize, Ordering},
};
static NEXT: AtomicUsize = AtomicUsize::new(0);
struct Fixture(PathBuf);
impl Fixture {
    fn new() -> Self {
        let path = std::env::temp_dir().join(format!(
            "oba-run-{}-{}",
            std::process::id(),
            NEXT.fetch_add(1, Ordering::Relaxed)
        ));
        fs::create_dir_all(&path).unwrap();
        Self(path)
    }
    fn execute(&self, id: &str) -> std::process::Output {
        Command::new(env!("CARGO_BIN_EXE_oba-cli"))
            .args(["run", "--rule", id, "--input"])
            .arg(self.0.join("input.csv"))
            .arg("--map")
            .arg(self.0.join("mapping.json"))
            .output()
            .unwrap()
    }
}
impl Drop for Fixture {
    fn drop(&mut self) {
        fs::remove_dir_all(&self.0).unwrap();
    }
}

#[test]
fn mapped_si_history_matches_pinned_hand_derived_fc01_case() {
    let dir = Fixture::new();
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../..");
    let case = root.join("rules/g36.mzvav/fc01/vectors/boundary-fan");
    let mut reader = csv::Reader::from_path(case.join("input.csv")).unwrap();
    let columns = reader
        .headers()
        .unwrap()
        .iter()
        .enumerate()
        .map(|(i, name)| (name.to_owned(), json!(format!("source_{i}"))))
        .collect::<serde_json::Map<_, _>>();
    let mut writer = csv::Writer::from_path(dir.0.join("input.csv")).unwrap();
    writer
        .write_record((0..columns.len()).map(|i| format!("source_{i}")))
        .unwrap();
    for row in reader.records() {
        writer.write_record(row.unwrap().iter()).unwrap();
    }
    writer.flush().unwrap();
    let config: Value = serde_json::from_slice(&fs::read(case.join("case.json")).unwrap()).unwrap();
    fs::write(
        dir.0.join("mapping.json"),
        json!({"unitSystem":"SI", "columns": columns, "params":config["params"]}).to_string(),
    )
    .unwrap();
    let output = dir.execute("g36.mzvav.fc01");
    assert!(
        output.status.success(),
        "{}",
        String::from_utf8_lossy(&output.stderr)
    );
    let actual: Value = serde_json::from_slice(&output.stdout).unwrap();
    let expected: Value =
        serde_json::from_slice(&fs::read(case.join("expected.json")).unwrap()).unwrap();
    for key in ["raw", "confirmed"] {
        assert_eq!(actual[key], expected[key], "{key}");
    }
    for (key, value) in expected["summary"].as_object().unwrap() {
        let got = &actual["summary"][key];
        if value.is_number() {
            assert_eq!(got.as_f64(), value.as_f64());
        } else {
            assert_eq!(got, value);
        }
    }
}

#[test]
fn unavailable_rule_is_refused_before_missing_files() {
    let dir = Fixture::new();
    let output = dir.execute("g36.szvav.fc02");
    assert!(!output.status.success());
    assert!(String::from_utf8_lossy(&output.stderr).contains("not_implemented"));
}

#[test]
fn rejects_non_si_and_malformed_input() {
    let dir = Fixture::new();
    for (unit, csv) in [
        ("IP", "timestamp_utc,x\na,1\n"),
        ("SI", "timestamp_utc,x\na\n"),
        ("SI", "timestamp_utc,x\nnot-a-clock,1\n"),
    ] {
        fs::write(
            dir.0.join("mapping.json"),
            json!({"unitSystem":unit,"columns":{"timestamp_utc":"timestamp_utc","x":"x"}})
                .to_string(),
        )
        .unwrap();
        fs::write(dir.0.join("input.csv"), csv).unwrap();
        assert!(!dir.execute("g36.mzvav.fc01").status.success());
    }
}

#[test]
fn native_profile_dispatch_preserves_pinned_fault_series_and_binding_requirements() {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../..");
    for (id, folder, binding_key) in [
        ("openfdd.fc1", "openfdd/fc1", None),
        ("apar.r01", "apar/r01", Some("aparBinding")),
        ("openfdd.cmd-1", "openfdd/cmd-1", Some("screeningBinding")),
    ] {
        let dir = Fixture::new();
        let case = root.join("rules").join(folder).join("vectors/fault");
        let config: Value =
            serde_json::from_slice(&fs::read(case.join("case.json")).unwrap()).unwrap();
        let mut reader = csv::Reader::from_path(case.join("input.csv")).unwrap();
        let columns = reader
            .headers()
            .unwrap()
            .iter()
            .map(|h| (h.to_string(), json!(h)))
            .collect::<serde_json::Map<_, _>>();
        let mut params = config["params"].clone();
        if binding_key != Some("aparBinding") && !config["pollSeconds"].is_null() {
            params["pollSeconds"] = config["pollSeconds"].clone();
        }
        let mut mapping = json!({"unitSystem":"SI", "columns":columns, "params":params});
        if let Some(key) = binding_key {
            mapping["binding"] = config[key].clone();
        }
        fs::write(dir.0.join("mapping.json"), mapping.to_string()).unwrap();
        fs::copy(case.join("input.csv"), dir.0.join("input.csv")).unwrap();
        let output = dir.execute(id);
        assert!(
            output.status.success(),
            "{id}: {}",
            String::from_utf8_lossy(&output.stderr)
        );
        let actual: Value = serde_json::from_slice(&output.stdout).unwrap();
        let expected: Value =
            serde_json::from_slice(&fs::read(case.join("expected.json")).unwrap()).unwrap();
        for key in ["raw", "confirmed"] {
            assert_eq!(actual[key], expected[key], "{id}/{key}");
        }
        if binding_key.is_some() {
            mapping.as_object_mut().unwrap().remove("binding");
            fs::write(dir.0.join("mapping.json"), mapping.to_string()).unwrap();
            assert!(!dir.execute(id).status.success(), "{id} requires binding");
        }
    }
}

#[test]
fn structured_profile_refuses_before_either_file_is_read() {
    let dir = Fixture::new();
    let output = dir.execute("openfdd.reset-1");
    assert!(!output.status.success());
    assert!(String::from_utf8_lossy(&output.stderr).contains("structured_input_required"));
}

#[test]
fn duplicate_mapping_keys_refuse_before_csv_access() {
    let dir = Fixture::new();
    for mapping in [
        r#"{"unitSystem":"IP","unitSystem":"SI","columns":{"timestamp_utc":"t"}}"#,
        r#"{"unitSystem":"SI","unit\u0053ystem":"SI","columns":{"timestamp_utc":"t"}}"#,
        r#"{"unitSystem":"SI","columns":{"timestamp_utc":"t","timestamp_utc":"other"}}"#,
        r#"{"unitSystem":"SI","columns":{"timestamp_utc":"t"},"params":{"x":1e-400,"x":0}}"#,
        r#"{"unitSystem":"SI","columns":{"timestamp_utc":"t"},"binding":{"nested":[{"x":1,"x":2}]}}"#,
    ] {
        fs::write(dir.0.join("mapping.json"), mapping).unwrap();
        let output = dir.execute("g36.mzvav.fc01");
        assert!(!output.status.success());
        assert!(String::from_utf8_lossy(&output.stderr).contains("duplicate mapping key"));
    }
}

#[test]
fn admitted_schedule_profiles_refuse_generic_csv_before_file_access() {
    let dir = Fixture::new();
    for id in [
        "openfdd.sched-1",
        "openfdd.sched-247",
        "openfdd.sched-motor-offhrs",
        "openfdd.short-cycle",
    ] {
        let output = dir.execute(id);
        assert!(!output.status.success());
        let error = String::from_utf8_lossy(&output.stderr);
        assert!(error.contains("structured_input_required"), "{id}: {error}");
        assert!(error.contains("schedule-runtime"), "{id}: {error}");
    }
}
