use oba_vpacc_private_candidate::{evaluate_candidate, Refusal, POLICY};
use serde_json::{json, Value};
use std::io::{self, BufRead, Write};
fn envelope(e: Refusal) -> Value {
    json!({"policyId":POLICY,"error":{"code":e.code,"path":e.path}})
}
fn request(v: &Value) -> Value {
    let Some(m) = v.as_object() else {
        return envelope(Refusal {
            code: "invalid_configuration",
            path: String::new(),
        });
    };
    let missing = Value::Null;
    let id = m.get("ruleId").and_then(Value::as_str).unwrap_or("");
    match evaluate_candidate(
        id,
        m.get("frame").unwrap_or(&missing),
        m.get("params"),
        m.get("vpaccBinding").unwrap_or(&missing),
    ) {
        Ok(v) => v,
        Err(e) => envelope(e),
    }
}
fn main() {
    let stdin = io::stdin();
    let mut output = io::BufWriter::new(io::stdout().lock());
    for line in stdin.lock().lines() {
        let response = match line {
            Ok(s) => match serde_json::from_str::<Value>(&s) {
                Ok(v) => request(&v),
                Err(_) => envelope(Refusal {
                    code: "invalid_configuration",
                    path: String::new(),
                }),
            },
            Err(_) => break,
        };
        if serde_json::to_writer(&mut output, &response).is_err() {
            break;
        }
        if output
            .write_all(b"\n")
            .and_then(|_| output.flush())
            .is_err()
        {
            break;
        }
    }
}
