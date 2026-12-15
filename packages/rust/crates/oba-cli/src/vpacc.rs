//! Exact JSON request transport for complete explicitly bound VPACC batches.
use oba_rules::vpacc::{self, VpaccError};
use std::{fs, process};

pub fn run(option: impl Fn(&str) -> Option<String>) {
    let result = (|| {
        let id = option("--rule").unwrap_or_default();
        // Availability must precede request-path lookup, file access and JSON decode.
        vpacc::preflight(&id)?;
        let filename = option("--request").ok_or_else(|| VpaccError {
            code: "invalid_configuration",
            path: "/request".into(),
        })?;
        let request = fs::read_to_string(filename).map_err(|_| VpaccError {
            code: "invalid_configuration",
            path: "/request".into(),
        })?;
        vpacc::evaluate_request(&id, &request)
    })();
    let (output, failed) = match result {
        Ok(value) => (value, false),
        Err(error) => (error.envelope(), true),
    };
    println!("{output}");
    if failed {
        process::exit(2);
    }
}
