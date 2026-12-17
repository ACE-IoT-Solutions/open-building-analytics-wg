//! Source/unit-development only. Private physical reader is not an installed SDK proof.
use super::*;
use serde_json::{json, Value};
use std::{
    fs,
    path::{Path, PathBuf},
};
fn root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../..")
}
fn packet() -> PathBuf {
    root().join("docs/evidence/chw1-public-contract-proposal-20261216/_generated")
}
fn fixture_python() -> std::ffi::OsString {
    std::env::var_os("OBA_CHW_FIXTURE_PYTHON").unwrap_or_else(|| {
        let installed = root().join(".venv/bin/python");
        if installed.is_file() {
            installed.into_os_string()
        } else {
            "python3".into()
        }
    })
}
fn metadata() -> PathBuf {
    static ROOT: std::sync::OnceLock<PathBuf> = std::sync::OnceLock::new();
    ROOT.get_or_init(|| {
        let nonce = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let base = std::env::temp_dir().join(format!(
            "oba-chw1-rust-development-{}-{nonce}",
            std::process::id()
        ));
        fs::create_dir_all(&base).unwrap();
        let destination = base.join("positive");
        let python = fixture_python();
        let output = std::process::Command::new(python)
            .arg(root().join("scripts/chilled_water/prepare_resources.py"))
            .arg("--fixture-root")
            .arg(&destination)
            .output()
            .unwrap();
        fs::write(base.join("preparation.stdout"), &output.stdout).unwrap();
        fs::write(base.join("preparation.stderr"), &output.stderr).unwrap();
        assert!(
            output.status.success(),
            "Fixture preparation failed: {}",
            base.display()
        );
        destination
    })
    .clone()
}
fn prototype_metadata() -> PathBuf {
    let destination = metadata().parent().unwrap().join("prototype-v3");
    if !destination.exists() {
        let python = fixture_python();
        let output = std::process::Command::new(python)
            .arg(root().join("scripts/chilled_water/prepare_resources.py"))
            .arg("--prototype-root")
            .arg(&destination)
            .output()
            .unwrap();
        assert!(
            output.status.success(),
            "Historical prototype preparation failed"
        );
    }
    destination
}
fn legacy_metadata() -> PathBuf {
    use sha2::{Digest, Sha256};
    let positive = prototype_metadata();
    let destination = positive.parent().unwrap().join("prior-v2-closure");
    let index=read(root().join("docs/evidence/chw1-public-facade-development-20261216/_generated/history-v2/authority-index.json"));
    for item in index["files"].as_array().unwrap() {
        let name = item["path"].as_str().unwrap();
        let body = fs::read(positive.join(name)).unwrap();
        assert_eq!(
            format!("{:x}", Sha256::digest(&body)),
            item["sha256"].as_str().unwrap()
        );
        let path = destination.join(name);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, body).unwrap();
    }
    let ledger = read(
        root().join("docs/evidence/chw1-public-facade-development-20261216/fixture-ledger-v2.json"),
    );
    for (name, digest) in ledger["threePostimages"].as_object().unwrap() {
        let body = fs::read(positive.join(name)).unwrap();
        assert_eq!(
            format!("{:x}", Sha256::digest(&body)),
            digest.as_str().unwrap()
        );
        let path = destination.join(name);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, body).unwrap();
    }
    destination
}
fn read(path: impl AsRef<Path>) -> Value {
    serde_json::from_slice(&fs::read(path).unwrap()).unwrap()
}
fn keep(scope: &str, name: &str, value: &Value) {
    if let Some(destination) = std::env::var_os("OBA_CHW_PUBLIC_ACTUAL") {
        let folder = PathBuf::from(destination).join(scope);
        fs::create_dir_all(&folder).unwrap();
        fs::write(
            folder.join(format!("{name}.json")),
            serde_json::to_vec_pretty(value).unwrap(),
        )
        .unwrap();
    }
}
fn actual(raw: &[u8]) -> Value {
    match evaluate_from_root(RULE, raw, &metadata()) {
        Ok(out) => out,
        Err(error) => error.envelope(),
    }
}
fn preaccess() {
    let card: Value =
        serde_json::from_str(include_str!("../../bundle/rules/openfdd/chw-1/card.yaml")).unwrap();
    let declared = match card["implementations"]["rust"]["profiles"][PROFILE]["status"].as_str() {
        Some("implemented") => true,
        Some("not_implemented") => false,
        _ => panic!("Expected an exact reviewed CHW profile state"),
    };
    for selector in [RULE, "wrong"] {
        let error = evaluate_raw(selector, b"\xff{poison").unwrap_err();
        let expected = if !declared {
            "profile_unavailable"
        } else if selector == RULE {
            "strict_json"
        } else {
            "rule_identity"
        };
        assert_eq!(error.code, expected);
    }
    keep(
        "preaccess",
        "default-state",
        &json!({"physicallyDeclared":declared,"scope":"Actual current compiled metadata before payload; exact selector and UTF8 gates after admission"}),
    );
    let error = evaluate_from_root("wrong", b"\xff{poison", &metadata()).unwrap_err();
    assert_eq!(error.code, "rule_identity");
    keep(
        "preaccess",
        "qualified-selector",
        &json!({"code":"rule_identity","scope":"Private actual metadata reader, not SDK"}),
    );
    let error =
        evaluate_from_root("wrong", b"\xff{poison", &metadata().join("nonexistent")).unwrap_err();
    assert_eq!(error.code, "profile_unavailable");
    keep(
        "preaccess",
        "missing-closure",
        &json!({"code":"profile_unavailable","scope":"Rust missing physical fixture closure; Python nested-installed-layout control is not applicable to compile-time resource ownership"}),
    );
}
fn source66() {
    let index = read(packet().join("projected-source-index.json"));
    let cases = index["records"].as_array().unwrap();
    assert_eq!(cases.len(), 66);
    for case in cases {
        let id = case["caseId"].as_str().unwrap();
        let folder = packet().join("projected-source-corpus").join(id);
        let out = actual(&fs::read(folder.join("request.json")).unwrap());
        keep("source66", id, &out);
        assert_eq!(out, read(folder.join("expected.json")), "{id}");
    }
}
fn transport29() {
    let index = read(packet().join("public-controls-index.json"));
    let cases = index["records"].as_array().unwrap();
    assert_eq!(cases.len(), 29);
    for case in cases {
        let id = case["id"].as_str().unwrap();
        let folder = packet().join("public-controls").join(id);
        let wanted = read(folder.join("expected.json"));
        let out = actual(&fs::read(folder.join("request.bin")).unwrap());
        keep("transport29", id, &out);
        if wanted["error"].is_object() {
            assert_eq!(
                json!({"code":out["error"]["code"],"path":out["error"]["path"]}),
                wanted["error"],
                "{id}"
            );
        } else {
            assert!(out.get("error").is_none(), "{id}: {out}");
            if let Some(original) = wanted["sourceOracleProjection"]["originalCaseId"].as_str() {
                let source=read(root().join("docs/evidence/chw1-private-native-20261216/_generated/source-observations").join(original).join("actual-original-source.json"));
                assert_eq!(source["rows"].as_array().unwrap().len(), 1);
                assert_eq!(out["aggregate"], source["rows"][0], "{id}");
            }
        }
    }
}
fn batch5() {
    let index = read(packet().join("batch-controls-index.json"));
    let cases = index["records"].as_array().unwrap();
    assert_eq!(cases.len(), 5);
    for case in cases {
        let id = case["id"].as_str().unwrap();
        let folder = packet().join("batch-controls").join(id);
        let wanted = read(folder.join("expected.json"));
        let out = actual(&fs::read(folder.join("request.json")).unwrap());
        keep("batch5", id, &out);
        if wanted["error"].is_object() {
            assert_eq!(
                json!({"code":out["error"]["code"],"path":out["error"]["path"]}),
                wanted["error"],
                "{id}"
            );
        } else {
            assert_eq!(out, wanted["fullExpected"], "{id}");
        }
    }
}
fn conversion12() {
    let hand = read(packet().join("conversion-hand.json"));
    let cases = hand["records"].as_array().unwrap();
    assert_eq!(cases.len(), 12);
    for case in cases {
        let id = case["id"].as_str().unwrap();
        let bits = u64::from_str_radix(case["inputBinary64Hex"].as_str().unwrap(), 16).unwrap();
        let value = f64::from_bits(bits);
        let index = match case["operation"].as_str().unwrap() {
            "temperature" => Some(0),
            "flow" => Some(7),
            "power" => Some(6),
            _ => None,
        };
        let result = index.map_or(Ok(value), |i| convert(value, i, "/original-cell"));
        if let Some(code) = case["expectedError"].as_str() {
            let error = result.unwrap_err();
            assert_eq!(error.code, code, "{id}");
            keep("conversion12", id, &error.envelope());
        } else {
            let source = format!("{:016x}", result.unwrap().to_bits());
            keep("conversion12", id, &json!({"sourceBinary64Hex":source}));
            assert_eq!(
                source,
                case["expectedSourceBinary64Hex"].as_str().unwrap(),
                "{id}"
            );
        }
    }
}
#[test]
fn development_checkpoint() {
    // Sequential assertions stop at first semantic discrepancy; never repair expected data.
    preaccess();
    source66();
    transport29();
    batch5();
    conversion12();
}

#[test]
fn private_physical_metadata_negative_checkpoint() {
    fn copy(source: &Path, target: &Path) {
        fs::create_dir_all(target).unwrap();
        for entry in fs::read_dir(source).unwrap() {
            let entry = entry.unwrap();
            let path = entry.path();
            let to = target.join(entry.file_name());
            if path.is_dir() {
                copy(&path, &to);
            } else {
                fs::copy(path, to).unwrap();
            }
        }
    }
    let nonce = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .unwrap()
        .as_nanos();
    let target = metadata().parent().unwrap().join(format!(
        "rust-negative-metadata-{}-{nonce}",
        std::process::id()
    ));
    assert!(!target.exists());
    copy(&metadata(), &target);
    let controls = [
        ("card-status-nim", "rules/openfdd/chw-1/card.yaml", "nim"),
        (
            "manifest-whitespace-stale",
            "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json",
            "whitespace",
        ),
        (
            "registry-missing-profile",
            "spec/evaluation-profiles/registry.json",
            "registry",
        ),
        (
            "registry-extra-root-field",
            "spec/evaluation-profiles/registry.json",
            "extra",
        ),
        (
            "missing-original-notes",
            "rules/openfdd/chw-1/notes.md",
            "missing",
        ),
        (
            "missing-original-figure",
            "rules/openfdd/chw-1/figures/source-flow.json",
            "missing",
        ),
        (
            "card-whitespace-stale",
            "rules/openfdd/chw-1/card.yaml",
            "whitespace",
        ),
        (
            "missing-science-helper-resource",
            "packages/python/src/open_building_analytics/_chw1_candidate/engine.py",
            "missing",
        ),
    ];
    for (name, relative, change) in controls {
        let path = target.join(relative);
        let before = fs::read(&path).unwrap();
        match change {
            "missing" => fs::remove_file(&path).unwrap(),
            "whitespace" => {
                let mut after = vec![b' '];
                after.extend(&before);
                fs::write(&path, &after).unwrap();
                assert_eq!(
                    serde_json::from_slice::<Value>(&before).unwrap(),
                    serde_json::from_slice::<Value>(&after).unwrap()
                );
            }
            _ => {
                let mut value: Value = serde_json::from_slice(&before).unwrap();
                if change == "nim" {
                    value["implementations"]["rust"]["profiles"][PROFILE]["status"] =
                        json!("not_implemented");
                } else if change == "extra" {
                    value["unexpected"] = json!(true);
                } else {
                    value["profiles"].as_object_mut().unwrap().remove(PROFILE);
                }
                fs::write(&path, serde_json::to_vec(&value).unwrap()).unwrap();
            }
        }
        let result = evaluate_from_root("wrong", b"\xff{poison", &target);
        fs::write(&path, before).unwrap();
        let error = result.unwrap_err();
        keep("metadata7", name, &error.envelope());
        assert_eq!(error.code, "profile_unavailable", "{name}");
    }
}

#[test]
fn amended_role_closure_gate_only() {
    gate::from_root(&metadata()).unwrap();
    let old = legacy_metadata();
    let error = evaluate_from_root("wrong", b"\xff{poison", &old).unwrap_err();
    assert_eq!(error.code, "profile_unavailable");
    keep(
        "role-v3-gate",
        "current-positive-old-unavailable",
        &json!({"currentRole":"chilled_water_screening_pump_command","currentAuthorityFiles":779,"priorClosureCode":error.code,"scientificEvaluations":0,"scope":"Gate-only amendment proof; historical66science results remainv2"}),
    );
}
