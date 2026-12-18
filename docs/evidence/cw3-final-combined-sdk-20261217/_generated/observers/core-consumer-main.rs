use std::{env, fs};
use oba_rules::condenser_water::{evaluate_raw, preflight};
fn main() {
    let args: Vec<String> = env::args().collect();
    let selector = &args[1];
    let result = if args[2] == "--preflight" {
        preflight(selector).map(|_| serde_json::json!({"available":true}))
    } else {
        let raw = fs::read(&args[2]).expect("owned literal request");
        evaluate_raw(selector, &raw)
    };
    let value = match result {
        Ok(out) => out,
        Err(error) => error.envelope(selector),
    };
    println!("{}", serde_json::to_string(&value).unwrap());
}
