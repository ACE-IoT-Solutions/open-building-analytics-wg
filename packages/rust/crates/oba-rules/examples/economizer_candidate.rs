use serde_json::{json, Value};
use std::io::{self, BufRead};
fn main() {
    for line in io::stdin().lock().lines() {
        let response = match line {
            Ok(line) => match serde_json::from_str::<Value>(&line) {
                Ok(v) => match oba_rules::economizer_screening::evaluate_candidate(
                    v["ruleId"].as_str().unwrap_or(""),
                    &v["frame"],
                    v.get("params"),
                    &v["economizerBinding"],
                    v.get("weather"),
                ) {
                    Ok(result) => json!({"ok":true,"result":result}),
                    Err(error) => json!({"ok":false,"error":error}),
                },
                Err(e) => {
                    json!({"ok":false,"error":{"code":"invalid_input","path":"/input","message":e.to_string()}})
                }
            },
            Err(_) => break,
        };
        println!("{response}");
    }
}
