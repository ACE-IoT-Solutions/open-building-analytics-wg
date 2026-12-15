//! Dedicated raw JSON transport; availability precedes file access.
use oba_rules::reset_trim::{self, Error};
use std::{fs, process};
fn fail(error: Error) -> ! {
    eprintln!("{}", error.envelope());
    process::exit(1)
}
pub fn run(id: &str, path: Option<&str>) -> Result<(), Box<dyn std::error::Error>> {
    if let Err(error) = reset_trim::ensure_available(id) {
        fail(error);
    }
    let text = fs::read_to_string(path.ok_or("reset-trim requires --request JSON")?)?;
    match reset_trim::evaluate_request(id, &text) {
        Ok(output) => println!("{}", serde_json::to_string(&output)?),
        Err(error) => fail(error),
    }
    Ok(())
}
