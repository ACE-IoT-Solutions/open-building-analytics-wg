//! Exact JSON request transport; catalog availability precedes request file I/O.
use oba_rules::economizer_screening::{self, Failure};
use serde_json::Value;
use std::{fs, path::Path, process};
fn fail(error: Failure) -> ! {
    eprintln!("{}", error.envelope());
    process::exit(1)
}
pub fn run(id: &str, path: Option<&str>) -> Result<(), Box<dyn std::error::Error>> {
    if let Err(error) = economizer_screening::ensure_available(id) {
        fail(error);
    }
    let path = path.ok_or("economizer requires --request JSON")?;
    let bytes = fs::read(Path::new(path))?;
    let request: Value = oba_rules::json_transport::from_slice(&bytes).unwrap_or_else(|error| {
        fail(Failure {
            code: "invalid_input".into(),
            path: "/input".into(),
            message: error.to_string(),
            sqlstate: None,
        })
    });
    match economizer_screening::evaluate_request(id, &request) {
        Ok(result) => println!("{}", serde_json::to_string(&result)?),
        Err(error) => fail(error),
    }
    Ok(())
}
