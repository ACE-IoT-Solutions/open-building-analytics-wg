//! Outdoor air too warm for supplied free-cooling state2, without measured SAT/MAT inputs.
/// Compare independently processed OAT with the current own-AHU supply-temperature setpoint.
/// The positive fan rise is subtracted on the setpoint side; SAT allowance remains a parameter.
/// Equality is healthy; normalized current evidence, state and controls belong to the shared fold.
pub fn predicate(
    outdoor_mean: f64,
    current_setpoint: f64,
    outdoor_error: f64,
    fan_rise: f64,
    supply_error: f64,
) -> bool {
    outdoor_mean - outdoor_error > current_setpoint - fan_rise + supply_error
}
