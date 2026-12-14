use oba_source_profile_harness::openfdd_profile::{
    evaluate, evaluate_with_diagnostics, Input, Timestamp,
};
use serde_json::{json, Value};
use std::{
    collections::BTreeMap,
    fs,
    path::{Path, PathBuf},
    process::Command,
};
fn read(p: impl AsRef<Path>) -> Value {
    serde_json::from_slice(&fs::read(p).unwrap()).unwrap()
}
fn directories(p: &Path) -> Vec<PathBuf> {
    let mut v: Vec<_> = fs::read_dir(p)
        .unwrap()
        .map(|e| e.unwrap().path())
        .filter(|p| p.is_dir())
        .collect();
    v.sort();
    v
}
fn input(path: &Path) -> Input {
    let mut csv = csv::Reader::from_path(path).unwrap();
    let headers = csv.headers().unwrap().clone();
    let mut columns: BTreeMap<String, Vec<Value>> = headers
        .iter()
        .filter(|v| *v != "timestamp_utc")
        .map(|k| (k.into(), Vec::new()))
        .collect();
    let mut timestamps = Vec::new();
    for result in csv.records() {
        let record = result.unwrap();
        for (key, value) in headers.iter().zip(record.iter()) {
            if key == "timestamp_utc" {
                timestamps.push(Timestamp::Utc(value.into()));
            } else {
                let cell = value
                    .parse::<f64>()
                    .ok()
                    .filter(|v| v.is_finite())
                    .map_or(Value::Null, |v| json!(v));
                columns.get_mut(key).unwrap().push(cell);
            }
        }
    }
    Input {
        timestamps,
        columns,
    }
}
fn same(actual: &Value, expected: &Value, path: &str) {
    match (actual, expected) {
        (Value::Number(a), Value::Number(b)) => assert_eq!(a.as_f64(), b.as_f64(), "{path}"),
        (Value::Array(a), Value::Array(b)) => {
            assert_eq!(a.len(), b.len(), "{path}");
            for (i, (aa, bb)) in a.iter().zip(b).enumerate() {
                same(aa, bb, &format!("{path}/{i}"));
            }
        }
        (Value::Object(a), Value::Object(b)) => {
            assert_eq!(a.len(), b.len(), "{path}");
            for (k, v) in a {
                same(v, &b[k], &format!("{path}/{k}"));
            }
        }
        _ => assert_eq!(actual, expected, "{path}"),
    }
}
#[test]
fn all_413_frozen_cases_library_and_actual_binary() {
    let root = &std::env::var_os("OBA_SOURCE_CORPUS_ROOT")
        .map(PathBuf::from)
        .unwrap_or_else(|| {
            PathBuf::from(env!("CARGO_MANIFEST_DIR"))
                .ancestors()
                .nth(3)
                .unwrap()
                .to_path_buf()
        })
        .join("rules/openfdd");
    let supplement = &std::env::var_os("OBA_SOURCE_SUPPLEMENT_ROOT")
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("/nonexistent-optional-supplement"))
        .join("rules/openfdd");
    let mut requests = Vec::new();
    let mut expecteds = Vec::new();
    let mut ids = Vec::new();
    let mut identities = std::collections::BTreeSet::new();
    for dir in directories(root)
        .into_iter()
        .filter(|p| p.join("card.yaml").exists())
    {
        let card = read(dir.join("card.yaml"));
        let mut cases = directories(&dir.join("vectors"));
        let extra = supplement.join(dir.file_name().unwrap()).join("vectors");
        if extra.exists() {
            cases.extend(directories(&extra));
        }
        for case in cases {
            let cfg = read(case.join("case.json"));
            assert!(
                identities.insert((
                    card["id"].as_str().unwrap().to_owned(),
                    cfg["id"].as_str().unwrap().to_owned()
                )),
                "duplicate frozen case identity"
            );
            let mut params = cfg["params"].clone();
            if !cfg["pollSeconds"].is_null() {
                params["pollSeconds"] = cfg["pollSeconds"].clone();
            }
            let data = input(&case.join("input.csv"));
            let expected = read(case.join("expected.json"));
            let actual = evaluate(&card, &data, Some(&params))
                .unwrap_or_else(|e| panic!("{}: {e}", case.display()));
            same(&actual, &expected, &case.display().to_string());
            let captured = evaluate_with_diagnostics(&card, &data, Some(&params)).unwrap();
            for key in expected.as_object().unwrap().keys() {
                same(&captured[key], &expected[key], key);
            }
            requests.push(json!({"card":card,"input":data,"params":params}));
            expecteds.push(expected);
            ids.push(case.display().to_string());
        }
    }
    assert_eq!(requests.len(), 413);
    let payload = requests
        .iter()
        .map(|v| format!("{v}\n"))
        .collect::<String>();
    let receipt_dir = std::env::var_os("OBA_SOURCE_RECEIPT_DIR")
        .map(PathBuf::from)
        .unwrap_or_else(|| std::env::temp_dir().join("oba-openfdd-rust-results"));
    fs::create_dir_all(&receipt_dir).unwrap();
    let datafile = receipt_dir.join("frozen-requests.jsonl");
    fs::write(&datafile, payload).unwrap();
    let output = Command::new(env!("CARGO_BIN_EXE_oba-source-profile-harness"))
        .stdin(fs::File::open(&datafile).unwrap())
        .output()
        .unwrap();
    assert!(output.status.success());
    let stdout = String::from_utf8(output.stdout).unwrap();
    fs::write(receipt_dir.join("frozen-actual.jsonl"), &stdout).unwrap();
    let actuals: Vec<_> = stdout
        .lines()
        .map(|s| serde_json::from_str::<Value>(s).unwrap())
        .collect();
    assert_eq!(actuals.len(), 413);
    for ((actual, expected), id) in actuals.iter().zip(&expecteds).zip(&ids) {
        same(actual, expected, id);
    }
    let overlay_payload = requests
        .iter()
        .map(|v| {
            let mut v = v.clone();
            v["captureDiagnostics"] = json!(true);
            format!("{v}\n")
        })
        .collect::<String>();
    let overlay_file = receipt_dir.join("overlay-requests.jsonl");
    fs::write(&overlay_file, overlay_payload).unwrap();
    let output = Command::new(env!("CARGO_BIN_EXE_oba-source-profile-harness"))
        .stdin(fs::File::open(&overlay_file).unwrap())
        .output()
        .unwrap();
    assert!(output.status.success());
    let output = String::from_utf8(output.stdout).unwrap();
    fs::write(receipt_dir.join("overlay-actual.jsonl"), &output).unwrap();
    let captured: Vec<Value> = output
        .lines()
        .map(|line| serde_json::from_str(line).unwrap())
        .collect();
    assert_eq!(captured.len(), 413);
    for (actual, expected) in captured.iter().zip(&expecteds) {
        for key in expected.as_object().unwrap().keys() {
            same(&actual[key], &expected[key], key);
        }
        assert_eq!(
            actual["sourceExecution"]["version"],
            "oba-source-execution-v1"
        );
    }
    fs::write(receipt_dir.join("frozen-result.json"),json!({"cases":413,"exactLibrary":413,"exactBinary":413,"fields":["profileId","raw","confirmed","summary","sourceSummary"]}).to_string()).unwrap();
}
