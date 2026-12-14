//! Standalone admission probe; no repository CLI/capability registration.
use oba_source_profile_harness::openfdd_profile::{
    evaluate, evaluate_with_diagnostics, Error, Input,
};
use serde_json::{json, Value};
use std::io::{self, BufRead, Write};
fn run(value: Value) -> Result<Value, Error> {
    let input: Input = serde_json::from_value(value["input"].clone()).map_err(|e| Error {
        code: "invalid_input".into(),
        path: "/input".into(),
        message: e.to_string(),
    })?;
    if value["captureDiagnostics"].as_bool() == Some(true) {
        evaluate_with_diagnostics(&value["card"], &input, value.get("params"))
    } else {
        evaluate(&value["card"], &input, value.get("params"))
    }
}
fn main() {
    let stdin = io::stdin();
    let mut out = io::BufWriter::new(io::stdout().lock());
    let mut failed = false;
    for line in stdin.lock().lines() {
        let result = line
            .map_err(|e| e.to_string())
            .and_then(|s| serde_json::from_str::<Value>(&s).map_err(|e| e.to_string()));
        let result = match result {
            Ok(v) => run(v),
            Err(message) => Err(Error {
                code: "invalid_json".into(),
                path: String::new(),
                message,
            }),
        };
        let value = match result {
            Ok(v) => v,
            Err(e) => {
                failed = true;
                json!({"error":e})
            }
        };
        writeln!(out, "{value}").expect("stdout");
    }
    out.flush().expect("stdout flush");
    if failed {
        std::process::exit(2);
    }
}
