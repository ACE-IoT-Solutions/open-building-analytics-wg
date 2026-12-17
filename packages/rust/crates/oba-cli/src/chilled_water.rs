//! Exact whole-file aggregate transport; physical availability precedes file access.
use oba_rules::chilled_water::{self, ChilledWaterError};
use std::{fs, process};
fn refusal(error: ChilledWaterError) -> ! {
    println!("{}", error.envelope());
    process::exit(1)
}
pub fn run(id: &str, path: Option<&str>) -> Result<(), Box<dyn std::error::Error>> {
    if let Err(error) = chilled_water::preflight(id) {
        refusal(error);
    }
    let raw = fs::read(path.ok_or("chilled-water requires --request JSON")?)?;
    match chilled_water::evaluate_raw(id, &raw) {
        Ok(envelope) => println!("{}", serde_json::to_string(&envelope)?),
        Err(error) => refusal(error),
    }
    Ok(())
}
