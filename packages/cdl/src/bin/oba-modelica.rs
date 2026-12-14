//! Declarative Modelica export using published CDL document and CXF tools.
#[path = "../parameters.rs"]
pub mod parameters;
#[path = "../../modelica/lib.rs"]
mod writer;
use std::{env, fs, process};
fn main() {
    if let Err(error) = run() {
        eprintln!("{error}");
        process::exit(2);
    }
}
fn run() -> Result<(), String> {
    let args: Vec<_> = env::args().collect();
    if args.len() == 4 && args[1] == "--snapshot" {
        let text = fs::read_to_string(&args[2]).map_err(|e| e.to_string())?;
        let document = cxf::from_json(&text, &cxf::core_library()).map_err(|e| format!("{e:?}"))?;
        let root = &document.library.classes[&document.root.class];
        let snapshot = serde_json::json!({"class": root, "assignments": document.root.assignments, "rootName": document.root.name});
        return fs::write(&args[3], serde_json::to_string_pretty(&snapshot).unwrap())
            .map_err(|e| e.to_string());
    }
    // Imported CXF has no canonical override API. Validate and emit declarations
    // directly; the bounded writer rejects root assignments and unsupported input.
    if args.len() == 4 && args[1] == "--reexport" {
        let text = fs::read_to_string(&args[2]).map_err(|e| e.to_string())?;
        let output = writer::reexport_cxf(&text).map_err(|e| e.0)?;
        return fs::write(&args[3], output).map_err(|e| e.to_string());
    }
    if args.len() != 3 {
        return Err("usage: oba-modelica graph.jsonld output.mo".into());
    }
    let text = fs::read_to_string(&args[1]).map_err(|e| e.to_string())?;
    let mut document = cxf::from_json(&text, &cxf::core_library()).map_err(|e| format!("{e:?}"))?;
    // Reuse the frozen compiler binding guard, but retain semantic references for Modelica.
    parameters::elaborate(&document)?;
    let assignments = std::mem::take(&mut document.root.assignments);
    let class = document
        .library
        .classes
        .get_mut(&document.root.class)
        .ok_or("missing root")?;
    for assignment in assignments {
        let parameter = class
            .parameters
            .iter_mut()
            .find(|p| p.name == assignment.name)
            .ok_or_else(|| format!("unknown root parameter {}", assignment.name))?;
        parameter.default = Some(assignment.value);
    }
    let prefix = format!("{}.", document.root.name);
    for child in &mut class.body.as_mut().ok_or("missing root body")?.instances {
        for assignment in &mut child.assignments {
            if let cdl_model::Value::Expr(reference) = &mut assignment.value {
                let parameter = reference
                    .strip_prefix(&prefix)
                    .ok_or("unsupported root reference")?;
                if !class.parameters.iter().any(|p| p.name == parameter) {
                    return Err(format!("unknown root parameter {parameter}"));
                }
                *reference = parameter.to_owned();
            }
        }
    }
    let output = writer::to_modelica(&document).map_err(|e| e.0)?;
    fs::write(&args[2], output).map_err(|e| e.to_string())
}
