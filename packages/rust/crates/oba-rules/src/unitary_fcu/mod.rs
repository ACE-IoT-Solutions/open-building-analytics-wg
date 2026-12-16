mod admit;
mod json;
mod kernel;
mod projection;
use serde_json::Value;
fn evaluate_candidate(id: &str, raw: &str) -> Value {
    let k = match id {
        "g36.fcu.fc01" => 1,
        "g36.fcu.fc02" => 2,
        "g36.fcu.fc03" => 3,
        "g36.fcu.fc04" => 4,
        "g36.fcu.fc05" => 5,
        _ => return admit::err(None, "unknown_rule", "/ruleId", "Unknown FCU rule."),
    };
    match admit::admit(id, k, raw) {
        Ok(r) => kernel::run(id, k, r),
        Err(e) => e,
    }
}

#[cfg(test)]
mod tests;
