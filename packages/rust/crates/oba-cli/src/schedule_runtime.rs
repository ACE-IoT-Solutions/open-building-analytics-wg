//! Availability-first JSONL transport for the exact schedule/runtime request ABI.
use oba_rules::schedule_runtime;
use std::io::{self, BufRead, BufReader};
use std::{fs::File, process};
pub fn run(id: &str, path: Option<&str>) -> Result<(), Box<dyn std::error::Error>> {
    // Check before opening a supplied path or reading even one stdin byte.
    if let Err(error) = schedule_runtime::ensure_available(id) {
        eprintln!("{}", error.envelope(None));
        process::exit(1);
    }
    let reader: Box<dyn BufRead> = match path {
        Some(path) => Box::new(BufReader::new(File::open(path)?)),
        None => Box::new(io::stdin().lock()),
    };
    let mut failed = false;
    for line in reader.lines() {
        let line = line?;
        match schedule_runtime::evaluate_request(id, &line) {
            Ok(output) => println!("{output}"),
            Err(error) => {
                let echo = oba_rules::json_transport::from_str(&line).ok();
                let source = echo
                    .as_ref()
                    .and_then(|value| value.get("ruleId"))
                    .and_then(serde_json::Value::as_str);
                println!("{}", error.envelope(source));
                failed = true;
            }
        }
    }
    if failed {
        process::exit(1);
    }
    Ok(())
}
