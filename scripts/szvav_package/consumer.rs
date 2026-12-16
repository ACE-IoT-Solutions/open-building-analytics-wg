//! External raw-profile consumer; dependency is the extracted crate only.
use serde_json::{json, Value};
use std::io::{self, BufRead};
fn main() {
    for line in io::stdin().lock().lines() {
        let input: Value = serde_json::from_str(&line.unwrap()).unwrap();
        let id = input["ruleId"].as_str().unwrap();
        let raw = input["request"].as_str().unwrap();
        println!("{}", json!({"request":raw,
            "nativeJson":oba_rules::unitary_szvav::evaluate_request(id,raw).to_string(),
            "globalUnavailable":oba_rules::RuleState::new(id,&oba_rules::Params::new()).is_err()}));
    }
}
