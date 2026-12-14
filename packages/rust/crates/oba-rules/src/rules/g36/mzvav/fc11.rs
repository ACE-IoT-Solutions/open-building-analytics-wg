//! Outdoor air too cold in supplied mechanical/full-outdoor-air cooling state3.
/// Compare literal individually corrected sides: processed OAT and CURRENT own-AHU setpoint.
/// No measured SAT/MAT input or overflowing difference rewrite is introduced.
pub fn predicate(
    outdoor_mean: f64,
    current_setpoint: f64,
    outdoor_error: f64,
    fan_rise: f64,
    supply_error: f64,
) -> bool {
    outdoor_mean + outdoor_error < current_setpoint - fan_rise - supply_error
}
