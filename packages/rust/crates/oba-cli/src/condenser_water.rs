//! Literal whole-file primary source samples; fixed physical gate precedes all file access.
use oba_rules::condenser_water::{self, CondenserWaterError};
use std::{fs, process};
fn refusal(id: &str, error: CondenserWaterError) -> ! {
    println!("{}", error.envelope(id));
    process::exit(1)
}
pub fn run(id: &str, path: Option<&str>) -> Result<(), Box<dyn std::error::Error>> {
    if let Err(error) = condenser_water::preflight(id) {
        refusal(id, error);
    }
    let raw = fs::read(path.ok_or("condenser-water requires --request JSON")?)?;
    match condenser_water::evaluate_raw(id, &raw) {
        Ok(envelope) => println!("{}", serde_json::to_string(&envelope)?),
        Err(error) => refusal(id, error),
    }
    Ok(())
}
