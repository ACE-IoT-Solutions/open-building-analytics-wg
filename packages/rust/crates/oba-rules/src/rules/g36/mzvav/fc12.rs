//! Supply too warm relative to mixed air in supplied cooling states2/3/4.
/// Literal separately corrected means use INCLUSIVE equality; never rewrite as a SAT−MAT residual.
/// All source error/fan parameters are validated bounded nonnegative allowances before this call.
pub fn predicate(
    supply_mean: f64,
    mixed_mean: f64,
    supply_error: f64,
    mixed_error: f64,
    fan_rise: f64,
) -> bool {
    supply_mean - supply_error - fan_rise >= mixed_mean + mixed_error
}
