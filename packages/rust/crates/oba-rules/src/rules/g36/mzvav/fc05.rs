//! Supply air too cold in the supplied diagnostic heating state.
/// Apply the inclusive sensor-error/fan-rise comparison to independently processed means.
/// State applicability, measurement coverage and timers belong to the shared stage fold.
pub fn predicate(
    supply: f64,
    mixed: f64,
    supply_error: f64,
    mixed_error: f64,
    fan_rise: f64,
) -> bool {
    supply + supply_error <= mixed - mixed_error + fan_rise
}
