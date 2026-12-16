//! External consumer linked exclusively to the extracted packaged core.
use serde_json::{json, Value};
use std::io::{self, BufRead};
fn main() {
    for line in io::stdin().lock().lines() {
        let input: Value = serde_json::from_str(&line.unwrap()).unwrap();
        if input.get("metadata").is_some() {
            println!("{}", serde_json::to_string(&oba_rules::metadata()).unwrap());
        } else {
            let id = input["ruleId"].as_str().unwrap();
            let raw = input["request"].as_str().unwrap();
            println!(
                "{}",
                json!({"id":input["id"],"output":oba_rules::unitary_fcu::evaluate_request(id,raw)})
            );
        }
    }
}
