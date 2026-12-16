//! Availability-first SZVAV raw JSONL transport.
use oba_rules::unitary_szvav;
use std::io::{self, BufRead, BufReader};
use std::{fs::File, process};
pub fn run(id: &str, path: Option<&str>) -> Result<(), Box<dyn std::error::Error>> {
    if let Err(e) = unitary_szvav::ensure_available(id) {
        eprintln!("{e}");
        process::exit(1)
    }
    let reader: Box<dyn BufRead> = match path {
        Some(p) => Box::new(BufReader::new(File::open(p)?)),
        None => Box::new(io::stdin().lock()),
    };
    let mut failed = false;
    for line in reader.lines() {
        let out = unitary_szvav::evaluate_request(id, &line?);
        failed |= out.get("error").is_some();
        println!("{out}");
    }
    if failed {
        process::exit(1)
    }
    Ok(())
}
