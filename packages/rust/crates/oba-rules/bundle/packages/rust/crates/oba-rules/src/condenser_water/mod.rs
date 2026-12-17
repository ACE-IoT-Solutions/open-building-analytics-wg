//! Dedicated primary source sample API; global/canonical availability stays separate.
mod error;
mod gate;
mod input;
mod json;
mod native;
mod parameters;
mod units;
pub use error::CondenserWaterError;
use CondenserWaterError as Error;
type Result<T> = std::result::Result<T, Error>;
/// Fixed named primary source profile, separate from global canonical state.
pub const PROFILE: &str = "openfdd-condenser-water-pandas-16b34032-v1";
/// Exact three primary selectors admitted by this profile.
pub const RULES: [&str; 3] = ["openfdd.cw-apr-1", "openfdd.cw-fan-1", "openfdd.cw-opt-1"];
/// Validate fixed actual physical scope before any caller payload access.
pub fn preflight(selector: &str) -> Result<()> {
    gate::ensure_available()?;
    if !RULES.contains(&selector) {
        return Err(Error::new(
            "rule_identity",
            "",
            "Expected an exact primary CW3 selector.",
        ));
    }
    Ok(())
}
/// Evaluate one complete owned history, no root/descriptor or precomputed-state override.
pub fn evaluate_raw(selector: &str, raw: &[u8]) -> Result<serde_json::Value> {
    preflight(selector)?;
    evaluate(selector, raw)
}
fn evaluate(selector: &str, raw: &[u8]) -> Result<serde_json::Value> {
    let root = json::parse(raw)?;
    let history = input::prepare(&root, selector)?;
    let params = parameters::prepare(&root["parameterization"])?;
    native::evaluate(selector, history, params)
}

#[cfg(test)]
mod tests;
