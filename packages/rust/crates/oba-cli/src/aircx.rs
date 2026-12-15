//! Explicit completed-window JSON requests; never reuse the canonical CSV/clock codec.
use oba_rules::aircx::{self, AircxError};
use std::{fs, process};

pub fn run(option: impl Fn(&str) -> Option<String>) {
    let result = (|| {
        let id = option("--rule").unwrap_or_default();
        aircx::preflight(&id)?;
        let filename = option("--request").ok_or_else(|| AircxError {
            code: "invalid_shape".into(),
            path: "/request".into(),
        })?;
        let request = fs::read_to_string(filename).map_err(|_| AircxError {
            code: "invalid_shape".into(),
            path: "/request".into(),
        })?;
        Ok::<_, AircxError>(aircx::evaluate_json(&id, &request))
    })();
    let output = match result {
        Ok(value) => value,
        Err(error) => error.envelope().to_string(),
    };
    println!("{output}");
    if serde_json::from_str::<serde_json::Value>(&output)
        .unwrap()
        .get("error")
        .is_some()
    {
        process::exit(2);
    }
}
