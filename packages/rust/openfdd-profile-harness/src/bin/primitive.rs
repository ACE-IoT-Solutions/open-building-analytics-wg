use oba_source_profile_harness::openfdd_profile::{clock, literals, numeric::Numeric};
use serde_json::{json, Value};
use std::io::{self, BufRead};
fn run(v: &Value) -> Result<Value, Box<dyn std::error::Error>> {
    let op = v["op"].as_str().ok_or("op")?;
    let a = || -> Result<Numeric, Box<dyn std::error::Error>> {
        Ok(Numeric::parse(v["a"].as_str().ok_or("a")?)?)
    };
    let b = || -> Result<Numeric, Box<dyn std::error::Error>> {
        Ok(Numeric::parse(v["b"].as_str().ok_or("b")?)?)
    };
    match op {
        "parse" => Ok(json!(a()?.text())),
        "add" => Ok(json!(a()?.add(&b()?)?.text())),
        "sub" => Ok(json!(a()?.sub(&b()?)?.text())),
        "mul" => Ok(json!(a()?.mul(&b()?)?.text())),
        "div" => Ok(json!(a()?.div(&b()?)?.text())),
        "sqrt" => Ok(json!(a()?.sqrt()?.text())),
        "rss" => {
            let result = literals::rss(
                v["a"].as_f64().ok_or("a")?,
                v["b"].as_f64().ok_or("b")?,
                v.get("fan").and_then(Value::as_f64),
            )?;
            Ok(json!(format!("{:016x}", result.to_bits())))
        }
        "ratio" => Ok(json!(format!(
            "{:016x}",
            clock::exact_ratio(
                v["a"].as_str().ok_or("a")?.parse()?,
                v["b"].as_str().ok_or("b")?.parse()?
            )?
            .to_bits()
        ))),
        _ => Err("unknown operation".into()),
    }
}
fn main() {
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let v: Value = serde_json::from_str(&line).unwrap();
        println!(
            "{}",
            match run(&v) {
                Ok(v) => json!({"ok":v}),
                Err(e) => json!({"error":e.to_string()}),
            }
        );
    }
}
