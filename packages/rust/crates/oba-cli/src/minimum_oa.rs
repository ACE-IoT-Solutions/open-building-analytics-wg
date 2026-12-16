//! Exact whole-file aggregate transport; physical availability precedes file access.
use oba_rules::minimum_oa::{self, MinimumOaError};
use std::{fs, process};
fn refusal(error: MinimumOaError) -> ! {
    println!("{}", error.envelope());
    process::exit(1)
}
pub fn run(id: &str, path: Option<&str>) -> Result<(), Box<dyn std::error::Error>> {
    if let Err(error) = minimum_oa::preflight(id) {
        refusal(error);
    }
    let raw = fs::read(path.ok_or("minimum-oa requires --request JSON")?)?;
    match minimum_oa::evaluate_raw(id, &raw) {
        Ok(envelope) => println!("{}", serde_json::to_string(&envelope)?),
        Err(error) => refusal(error),
    }
    Ok(())
}
