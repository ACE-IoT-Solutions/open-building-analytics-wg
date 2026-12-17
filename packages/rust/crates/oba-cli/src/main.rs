//! CSV runner and shared-vector conformance CLI.
#![forbid(unsafe_code)]
mod aircx;
mod aircx_conformance;
mod apar;
mod artifact;
mod chilled_water;
mod condenser_water;
mod economizer;
mod economizer_conformance;
mod mapping_json;
mod minimum_oa;
mod provenance;
mod reset_trim;
mod reset_trim_conformance;
mod run;
mod schedule_runtime;
mod schedule_runtime_conformance;
mod screening;
mod screening_compare;
mod unitary_fcu;
mod unitary_fcu_conformance;
mod unitary_szvav;
mod vpacc;
mod vpacc_conformance;
use oba_rules::{evaluate, Inputs, Params};
use provenance::corpus_digest;
use serde_json::{json, Value};
use std::{collections::BTreeMap, env, fs, path::Path, process};

fn read_inputs(path: &Path) -> Result<Inputs, Box<dyn std::error::Error>> {
    parse_inputs(&fs::read(path)?)
}

fn parse_inputs(bytes: &[u8]) -> Result<Inputs, Box<dyn std::error::Error>> {
    let mut reader = csv::Reader::from_reader(bytes);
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
fn read_source(
    path: &Path,
) -> Result<oba_rules::source_profile::SourceInput, Box<dyn std::error::Error>> {
    parse_source(&fs::read(path)?)
}

fn parse_source(
    bytes: &[u8],
) -> Result<oba_rules::source_profile::SourceInput, Box<dyn std::error::Error>> {
    use oba_rules::source_profile::{SourceInput, SourceTimestamp};
    let mut reader = csv::Reader::from_reader(bytes);
    let headers = reader.headers()?.clone();
    let unique: std::collections::BTreeSet<_> = headers.iter().collect();
    if unique.len() != headers.len() || !unique.contains("timestamp_utc") {
        return Err("invalid_columns: unique headers and timestamp_utc required".into());
    }
    let mut input = SourceInput {
        timestamps: vec![],
        columns: headers
            .iter()
            .filter(|h| *h != "timestamp_utc")
            .map(|h| (h.into(), vec![]))
            .collect(),
    };
    for record in reader.records() {
        let record = record?;
        for (key, token) in headers.iter().zip(record.iter()) {
            if key == "timestamp_utc" {
                input.timestamps.push(SourceTimestamp::Utc(token.into()));
            } else {
                let value = if key == "equipment_id" {
                    Value::String(token.into())
                } else {
                    token
                        .trim()
                        .parse::<f64>()
                        .ok()
                        .filter(|v| v.is_finite())
                        .map_or(Value::Null, |v| json!(v))
                };
                input.columns.get_mut(key).unwrap().push(value);
            }
        }
    }
    Ok(input)
}

fn load(path: &Path) -> Value {
    serde_json::from_str(&fs::read_to_string(path).unwrap()).unwrap()
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<String> = env::args().collect();
    let option = |name: &str| {
        args.iter()
            .position(|a| a == name)
            .and_then(|i| args.get(i + 1))
            .cloned()
    };
    if args.get(1).map(String::as_str) == Some("run") {
        run::run(option)?;
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("aircx") {
        aircx::run(option);
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("condenser-water") {
        let id = option("--rule").ok_or("condenser-water requires --rule")?;
        condenser_water::run(&id, option("--request").as_deref())?;
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("chilled-water") {
        let id = option("--rule").ok_or("chilled-water requires --rule")?;
        chilled_water::run(&id, option("--request").as_deref())?;
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("minimum-oa") {
        let id = option("--rule").ok_or("minimum-oa requires --rule")?;
        minimum_oa::run(&id, option("--request").as_deref())?;
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("unitary-fcu") {
        let id = option("--rule").ok_or("unitary-fcu requires --rule")?;
        unitary_fcu::run(&id, option("--request").as_deref())?;
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("profile-metadata") {
        println!(
            "{}",
            json!({"implementationVersion":env!("CARGO_PKG_VERSION"),
                             "runtimeVersion":env!("OBA_RUST_VERSION")})
        );
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("profile-conformance") {
        let root = artifact::fixture_root(option("--fixture-root"));
        let profile = option("--profile").ok_or("profile-conformance requires --profile")?;
        let out = option("--out").ok_or("profile-conformance requires --out")?;
        let mut command = std::process::Command::new("python3");
        command
            .arg("-m")
            .arg("conformance.profile_runner")
            .arg("--profile")
            .arg(profile)
            .arg("--language")
            .arg("rust")
            .arg("--rust-cli")
            .arg(std::env::current_exe()?)
            .arg("--root")
            .arg(&root)
            .arg("--out")
            .arg(out);
        if let Some(path) = option("--diagnostics-out") {
            command.arg("--diagnostics-out").arg(path);
        }
        let status = command.current_dir(&root).status()?;
        if !status.success() {
            return Err("Profile conformance refused or failed".into());
        }
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("unitary-szvav") {
        let id = option("--rule").ok_or("unitary-szvav requires --rule")?;
        unitary_szvav::run(&id, option("--request").as_deref())?;
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("schedule-runtime") {
        let id = option("--rule").ok_or("schedule-runtime requires --rule")?;
        schedule_runtime::run(&id, option("--request").as_deref())?;
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("reset-trim") {
        let id = option("--rule").ok_or("reset-trim requires --rule")?;
        reset_trim::run(&id, option("--request").as_deref())?;
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("vpacc") {
        vpacc::run(option);
        return Ok(());
    }
    let root = artifact::fixture_root(option("--fixture-root"));
    if args.get(1).map(String::as_str) == Some("economizer") {
        let id = option("--rule").ok_or("economizer requires --rule")?;
        // Native availability is checked before the request path is opened.
        economizer::run(&id, option("--request").as_deref())?;
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("screening") {
        let id = option("--rule").ok_or("screening requires --rule")?;
        oba_rules::require_native(&id)?;
        let params: Value = match option("--params") {
            Some(path) => oba_rules::json_transport::from_slice(&fs::read(path)?)?,
            None => json!({}),
        };
        oba_rules::screening_profile::preflight_parameters(&id, Some(&params))?;
        let binding: Value = oba_rules::json_transport::from_slice(&fs::read(
            option("--binding").ok_or("screening requires --binding JSON")?,
        )?)?;
        oba_rules::screening_profile::preflight_configuration(&id, Some(&params), &binding)?;
        let input = screening::read(Path::new(
            &option("--input").ok_or("screening requires --input CSV")?,
        ))?;
        match oba_rules::screening_profile::evaluate_exact(&id, &input, Some(&params), &binding) {
            Ok(output) => println!("{}", serde_json::to_string(&output)?),
            Err(error) => {
                eprintln!("{}", error.envelope());
                process::exit(1);
            }
        }
        return Ok(());
    }
    if args.get(1).map(String::as_str) == Some("apar") {
        let id = option("--rule").ok_or("apar requires --rule")?;
        oba_rules::require_native(&id)?;
        let input = apar::read(Path::new(
            &option("--input").ok_or("apar requires --input CSV")?,
        ))?;
        let binding = oba_rules::json_transport::from_slice(&fs::read(
            option("--binding").ok_or("apar requires --binding JSON")?,
        )?)?;
        let params = if let Some(path) = option("--params") {
            oba_rules::json_transport::from_slice(&fs::read(path)?)?
        } else {
            json!({})
        };
        let params = match params {
            // The values were already decoded with ordinary JSON kinds. Re-deserializing
            // them as Values would re-enter serde_json's private number-map convention.
            Value::Object(params) => params.into_iter().collect(),
            params => serde_json::from_value(params)?,
        };
        let output = oba_rules::apar::evaluate(&id, &input, &params, &binding)?;
        println!("{}", serde_json::to_string(&output)?);
        return Ok(());
    }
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
            "Usage: oba-cli run --rule ID --input CSV --map JSON | list | describe --rule ID | condenser-water --rule ID --request JSON | chilled-water --rule ID --request JSON | schedule-runtime --rule ID [--request JSONL] | reset-trim --rule ID --request JSON | vpacc --rule ID --request JSON | aircx --rule ID --request JSON | apar --rule ID --input CSV --binding JSON [--params JSON] | screening --rule ID --input CSV --binding JSON [--params JSON] | conformance --rules GLOB --out FILE".into(),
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
        if matches!(
            id,
            "g36.fcu.fc01" | "g36.fcu.fc02" | "g36.fcu.fc03" | "g36.fcu.fc04" | "g36.fcu.fc05"
        ) {
            results.extend(unitary_fcu_conformance::run(
                &root,
                id,
                env!("OBA_RUST_VERSION"),
            )?);
            continue;
        }
        if card["pipeline"].get("scheduleRuntime").is_some() {
            results.extend(schedule_runtime_conformance::run(
                &root,
                id,
                env!("OBA_RUST_VERSION"),
            )?);
            continue;
        }
        if card["pipeline"].get("resetTrim").is_some() {
            results.extend(reset_trim_conformance::run(
                &root,
                id,
                env!("OBA_RUST_VERSION"),
            )?);
            continue;
        }
        if card["pipeline"].get("vpacc").is_some() {
            results.extend(vpacc_conformance::run(&root, id, env!("OBA_RUST_VERSION"))?);
            continue;
        }
        if card["pipeline"].get("aircx").is_some() {
            results.extend(aircx_conformance::run(&root, id, env!("OBA_RUST_VERSION"))?);
            continue;
        }
        if card["pipeline"].get("economizerScreening").is_some() {
            results.extend(economizer_conformance::run(
                &root,
                id,
                env!("OBA_RUST_VERSION"),
            )?);
            continue;
        }
        let source_profile = card["pipeline"].get("profile").is_some();
        let apar_profile = card["pipeline"].get("apar").is_some();
        let screening_profile = card["pipeline"].get("sourceScreening").is_some();
        let folder = if apar_profile {
            format!(
                "apar/{}",
                id.strip_prefix("apar.").ok_or("Unknown APAR binding")?
            )
        } else if source_profile || screening_profile {
            format!(
                "openfdd/{}",
                id.strip_prefix("openfdd.")
                    .ok_or("not_implemented: unknown Source binding")?
            )
        } else {
            match id {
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
            }
            .to_string()
        };
        let path = root.join("rules").join(folder).join("vectors/*/case.json");
        let mut cases = glob::glob(path.to_str().unwrap())?.collect::<Result<Vec<_>, _>>()?;
        cases.sort();
        for path in cases {
            let case = load(&path);
            let parent = path.parent().unwrap();
            let expected = load(&parent.join("expected.json"));
            let mut differences = vec![];
            let actual_json = if screening_profile {
                let mut parameters = case["params"].clone();
                if !case["pollSeconds"].is_null() {
                    parameters["pollSeconds"] = case["pollSeconds"].clone();
                }
                oba_rules::screening_profile::evaluate_exact(
                    id,
                    &screening::read(&parent.join("input.csv"))?,
                    Some(&parameters),
                    &case["screeningBinding"],
                )?
            } else {
                let actual = if apar_profile {
                    let params = serde_json::from_value(case["params"].clone())?;
                    oba_rules::apar::evaluate(
                        id,
                        &apar::read(&parent.join("input.csv"))?,
                        &params,
                        &case["aparBinding"],
                    )?
                } else if source_profile {
                    let mut parameters = case["params"].clone();
                    if !case["pollSeconds"].is_null() {
                        parameters["pollSeconds"] = case["pollSeconds"].clone();
                    }
                    oba_rules::source_profile::evaluate_source_input(
                        id,
                        &read_source(&parent.join("input.csv"))?,
                        Some(&parameters),
                    )?
                } else {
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
                    if actual != state.finish() {
                        differences.push("Batch/streaming mismatch".to_string());
                    }
                    actual
                };
                serde_json::to_value(actual)?
            };
            if screening_profile {
                differences.extend(screening_compare::differences(&expected, &actual_json));
            } else {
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
                        if source_profile || apar_profile || screening_profile {
                            got.as_f64().unwrap().to_bits() == value.as_f64().unwrap().to_bits()
                        } else {
                            (got.as_f64().unwrap() - value.as_f64().unwrap()).abs() <= tolerance
                        }
                    } else {
                        got == value
                    };
                    if !equal {
                        differences.push(format!("summary.{key}: expected {value}, got {got}"));
                    }
                }
                for key in ["profileId", "sourceSummary"] {
                    if expected.get(key).is_some() && actual_json[key] != expected[key] {
                        differences.push(format!(
                            "{key}: expected {}, got {}",
                            expected[key], actual_json[key]
                        ));
                    }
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

#[cfg(test)]
mod source_identity_tests;
