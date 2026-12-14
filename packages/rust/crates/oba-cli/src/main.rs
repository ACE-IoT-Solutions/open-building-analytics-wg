//! CSV runner and shared-vector conformance CLI.
#![forbid(unsafe_code)]
use oba_rules::{evaluate, Inputs, Params};
use serde_json::{json, Value};
use std::{
    collections::BTreeMap,
    env, fs,
    path::{Path, PathBuf},
    process,
};

fn read_inputs(path: &Path) -> Result<Inputs, Box<dyn std::error::Error>> {
    let mut reader = csv::Reader::from_path(path)?;
    let headers = reader.headers()?.clone();
    if headers.get(0) != Some("timestamp_utc") {
        return Err("First column must be timestamp_utc".into());
    }
    let mut inputs = Inputs {
        timestamps: vec![],
        columns: headers
            .iter()
            .skip(1)
            .map(|h| (h.to_string(), vec![]))
            .collect::<BTreeMap<_, _>>(),
    };
    for row in reader.records() {
        let row = row?;
        let timestamp = chrono::DateTime::parse_from_rfc3339(&row[0])?;
        if timestamp.offset().local_minus_utc() != 0 {
            return Err("Timestamps must be UTC".into());
        }
        inputs.timestamps.push(
            timestamp.timestamp() as f64
                + f64::from(timestamp.timestamp_subsec_nanos()) / 1_000_000_000.,
        );
        for (i, header) in headers.iter().enumerate().skip(1) {
            let value = if row[i].is_empty() {
                None
            } else {
                Some(row[i].parse()?)
            };
            inputs.columns.get_mut(header).unwrap().push(value);
        }
    }
    Ok(inputs)
}
fn load(path: &Path) -> Value {
    serde_json::from_str(&fs::read_to_string(path).unwrap()).unwrap()
}
fn corpus_digest(root: &Path) -> Result<String, Box<dyn std::error::Error>> {
    use sha2::{Digest, Sha256};
    let mut paths: Vec<PathBuf> = walkdir::WalkDir::new(root.join("spec"))
        .into_iter()
        .filter_map(Result::ok)
        .filter(|e| e.file_type().is_file())
        .map(|e| e.path().to_path_buf())
        .collect();
    for entry in walkdir::WalkDir::new(root.join("rules"))
        .into_iter()
        .filter_map(Result::ok)
    {
        if entry.file_name() == "card.yaml" {
            paths.push(entry.path().to_path_buf());
            paths.extend(
                walkdir::WalkDir::new(entry.path().parent().unwrap().join("vectors"))
                    .into_iter()
                    .filter_map(Result::ok)
                    .filter(|e| e.file_type().is_file())
                    .map(|e| e.path().to_path_buf()),
            );
        }
    }
    let suffixes = [
        "py", "sql", "rs", "R", "r", "axon", "fan", "xeto", "mo", "cxf", "toml",
    ];
    let excluded = [
        "target",
        "node_modules",
        "__pycache__",
        ".venv",
        "build",
        "dist",
        ".Rcheck",
        "pkg",
        "data",
    ];
    paths.extend(
        walkdir::WalkDir::new(root.join("packages/rust"))
            .into_iter()
            .filter_map(Result::ok)
            .filter(|e| {
                e.file_type().is_file()
                    && e.path()
                        .extension()
                        .and_then(|x| x.to_str())
                        .is_some_and(|x| suffixes.contains(&x))
                    && !e
                        .path()
                        .components()
                        .any(|c| excluded.iter().any(|x| c.as_os_str() == *x))
            })
            .map(|e| e.path().to_path_buf()),
    );
    for name in [
        "Cargo.toml",
        "Cargo.lock",
        "conformance/provenance.py",
        "conformance/results.schema.json",
    ] {
        if root.join(name).is_file() {
            paths.push(root.join(name));
        }
    }
    paths.sort();
    paths.dedup();
    let mut digest = Sha256::new();
    for path in paths {
        if path.components().any(|c| c.as_os_str() == "__pycache__") {
            continue;
        }
        digest.update(
            path.strip_prefix(root)?
                .to_string_lossy()
                .replace('\\', "/")
                .as_bytes(),
        );
        digest.update([0]);
        digest.update(fs::read(&path)?);
        digest.update([0]);
    }
    Ok(format!("{:x}", digest.finalize()))
}
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<String> = env::args().collect();
    let option = |name: &str| {
        args.iter()
            .position(|a| a == name)
            .and_then(|i| args.get(i + 1))
            .cloned()
    };
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../..");
    if args.get(1).map(String::as_str) == Some("list") {
        println!("{}", serde_json::to_string(&oba_rules::metadata())?);
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("describe") {
        let id = option("--rule").ok_or("describe requires --rule")?;
        println!("{}", serde_json::to_string(&oba_rules::describe(&id)?)?);
        return Ok(());
    }
    if args.get(1).map(String::as_str) != Some("conformance") {
        return Err(
            "Usage: oba-cli list | describe --rule ID | conformance --rules GLOB --out FILE".into(),
        );
    }
    let pattern = glob::Pattern::new(&option("--rules").unwrap_or("*".into()))?;
    let out = option("--out").ok_or("--out required")?;
    let mut results = vec![];
    for card in oba_rules::metadata() {
        let id = card["id"].as_str().unwrap();
        if !pattern.matches(id) || card["implementations"]["rust"]["status"] == "not_implemented" {
            continue;
        }
        let folder = match id {
            "g36.mzvav.fc01" => "g36.mzvav/fc01",
            "g36.mzvav.fc02" => "g36.mzvav/fc02",
            "g36.mzvav.fc03" => "g36.mzvav/fc03",
            "g36.mzvav.fc04" => "g36.mzvav/fc04",
            "g36.mzvav.fc05" => "g36.mzvav/fc05",
            "g36.mzvav.fc06" => "g36.mzvav/fc06",
            "g36.mzvav.fc07" => "g36.mzvav/fc07",
            "g36.mzvav.fc08" => "g36.mzvav/fc08",
            "g36.mzvav.fc09" => "g36.mzvav/fc09",
            "g36.mzvav.fc10" => "g36.mzvav/fc10",
            "g36.mzvav.fc11" => "g36.mzvav/fc11",
            "g36.mzvav.fc12" => "g36.mzvav/fc12",
            "g36.mzvav.fc13" => "g36.mzvav/fc13",
            "g36.mzvav.fc14" => "g36.mzvav/fc14",
            "g36.mzvav.fc15" => "g36.mzvav/fc15",
            "oba.sensor.flatline" => "oba/sensor-flatline",
            _ => {
                return Err(format!(
                    "not_implemented: claimed Rust capability lacks a kernel: {id}"
                )
                .into())
            }
        };
        let path = root.join("rules").join(folder).join("vectors/*/case.json");
        let mut cases = glob::glob(path.to_str().unwrap())?.collect::<Result<Vec<_>, _>>()?;
        cases.sort();
        for path in cases {
            let case = load(&path);
            let parent = path.parent().unwrap();
            let expected = load(&parent.join("expected.json"));
            let params: Params = serde_json::from_value(case["params"].clone())?;
            let input = read_inputs(&parent.join("input.csv"))?;
            let actual = evaluate(id, &input, &params)?;
            let mut state = oba_rules::RuleState::new(id, &params)?;
            for (i, timestamp) in input.timestamps.iter().enumerate() {
                state.step(oba_rules::Sample {
                    timestamp: *timestamp,
                    values: input
                        .columns
                        .iter()
                        .map(|(k, c)| (k.clone(), c[i]))
                        .collect(),
                })?;
            }
            let mut differences = vec![];
            if actual != state.finish() {
                differences.push("Batch/streaming mismatch".to_string());
            }
            let actual_json = serde_json::to_value(actual)?;
            let tolerance = case["tolerance"]["absoluteSeconds"].as_f64().unwrap_or(0.);
            for key in ["raw", "confirmed"] {
                if actual_json[key] != expected[key] {
                    differences.push(format!(
                        "{key}: expected {}, got {}",
                        expected[key], actual_json[key]
                    ));
                }
            }
            for (key, value) in expected["summary"].as_object().unwrap() {
                let got = &actual_json["summary"][key];
                let equal = if key.ends_with("Seconds") {
                    (got.as_f64().unwrap() - value.as_f64().unwrap()).abs() <= tolerance
                } else {
                    got == value
                };
                if !equal {
                    differences.push(format!("summary.{key}: expected {value}, got {got}"));
                }
            }
            if !differences.is_empty() {
                eprintln!("{id}/{}: {differences:?}", case["id"]);
            }
            results.push(json!({"ruleId":id,"caseId":case["id"],"level":2,"pass":differences.is_empty(),
                "differences":differences,"implementationVersion":env!("CARGO_PKG_VERSION"),"runtimeVersion":env!("OBA_RUST_VERSION")}));
        }
    }
    if let Some(parent) = Path::new(&out).parent() {
        fs::create_dir_all(parent)?;
    }
    fs::write(
        out,
        serde_json::to_string_pretty(
            &json!({"language":"rust","corpusDigest":corpus_digest(&root)?,"results":results}),
        )? + "\n",
    )?;
    let failures = results.iter().filter(|r| r["pass"] != true).count();
    println!(
        "Rust conformance: {}/{} passed",
        results.len() - failures,
        results.len()
    );
    if results.is_empty() {
        eprintln!("not_implemented: selector has no native Rust capability");
    }
    if failures > 0 || results.is_empty() {
        process::exit(1);
    }
    Ok(())
}
