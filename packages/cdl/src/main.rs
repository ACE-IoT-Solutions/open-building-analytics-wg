#[path = "../generator/mod.rs"]
mod generator;
mod graph;
#[cfg(test)]
mod parameter_tests;
mod parameters;
mod pipeline;
mod summary;
mod transport;
use serde_json::{json, Value};
use std::{error::Error, fs, path::Path};
fn main() -> Result<(), Box<dyn Error>> {
    let args: Vec<String> = std::env::args().collect();
    if args.len() != 3 {
        return Err("Internal usage: oba-cdl BUNDLE.json ARTIFACT_DIRECTORY".into());
    }
    let directory = Path::new(&args[2]);
    fs::create_dir_all(directory.join("graphs"))?;
    let cases: Value = serde_json::from_str(&fs::read_to_string(&args[1])?)?;
    let mut results = vec![];
    let mut failed = 0;
    let mut unsupported = 0;
    for case in cases.as_array().unwrap() {
        match transport::run(case, &directory.join("graphs")) {
            Ok(actual) => {
                let errors = if case.get("expected").is_some() {
                    transport::compare(
                        &actual,
                        &case["expected"],
                        case["tolerance"].as_f64().unwrap_or(0.),
                    )
                } else {
                    vec![]
                };
                let pass = errors.is_empty();
                if !pass {
                    failed += 1;
                }
                println!(
                    "{}/{} {} {:?}",
                    case["ruleId"], case["caseId"], pass, errors
                );
                results.push(json!({"ruleId":case["ruleId"],"caseId":case["caseId"],"source":case["source"],"pass":pass,"differences":errors,"actual":actual}));
            }
            Err(e) => {
                unsupported += 1;
                println!("UNSUPPORTED {}/{} {e}", case["ruleId"], case["caseId"]);
                results.push(json!({"ruleId":case["ruleId"],"caseId":case["caseId"],"unsupported":e.to_string()}));
            }
        }
    }
    fs::write(
        directory.join("results.json"),
        serde_json::to_string_pretty(
            &json!({"cases":results,"failed":failed,"unsupported":unsupported,"implementationVersion":env!("CARGO_PKG_VERSION"),"runtimeVersion":concat!("cdl-exec 0.2.0; ", env!("OBA_CDL_RUSTC_VERSION"))}),
        )?,
    )?;
    if failed > 0 || unsupported > 0 {
        return Err(format!(
            "{failed} mismatches, {unsupported} unsupported; expectations unchanged"
        )
        .into());
    }
    println!("All admitted cases match; unsupported={unsupported}");
    Ok(())
}
