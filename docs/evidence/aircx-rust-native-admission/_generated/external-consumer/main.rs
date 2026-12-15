use std::io::{self, BufRead};
fn main() {
 for line in io::stdin().lock().lines() {
  let value: serde_json::Value = serde_json::from_str(&line.unwrap()).unwrap();
  let id = value["conditionId"].as_str().unwrap();
  let output = oba_rules::aircx::evaluate_condition(id, &value["frame"], value.get("parameters"), &value["aircx_binding"]);
  let actual = match output { Ok(v) => serde_json::to_value(v).unwrap(), Err(e) => e.envelope() };
  println!("{actual}");
 }
}
