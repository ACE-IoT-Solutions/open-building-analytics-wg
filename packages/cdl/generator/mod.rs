//! CDL2 compiler boundary. Hand-built CDL1 remains in src/pipeline.rs.
mod arithmetic;
pub mod diagnostics;
mod expression;
mod layout;
mod legacy;
pub mod measurement;
mod pipeline;
mod summary;
mod typing;
pub fn build(case: &serde_json::Value, period: f64) -> Result<cdl_model::Document, String> {
    let id = case["card"]["id"].as_str().ok_or("missing_card_id")?;
    let ahu = id
        .strip_prefix("g36.mzvav.fc")
        .and_then(|s| s.parse::<u8>().ok())
        .is_some_and(|n| (1..=15).contains(&n) && id == format!("g36.mzvav.fc{n:02}"));
    if !ahu && id != "oba.sensor.flatline" {
        return Err(format!("unsupported_rule_profile:{id}"));
    }
    typing::card(&case["card"])?;
    let document = if case["card"]["pipeline"]["smoothing"]["windows"].is_null() {
        legacy::build(case, period)?
    } else {
        pipeline::build(case, period)?
    };
    Ok(layout::decorate(document))
}

#[cfg(test)]
mod tests;
