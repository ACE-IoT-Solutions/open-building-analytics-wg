//! Handwritten full-heating supply-temperature test, with command-only input eligibility.
/// Compare an independent SAT mean with current own-AHU setpoint and commanded percent opening.
/// Finite commands outside0–100 are unavailable evidence, never clamped or inferred fractions.
/// No fan-rise or valve-error allowance is subtracted from the source threshold.
pub fn predicate(
    supply_mean: f64,
    current_setpoint: f64,
    current_command: f64,
    supply_error: f64,
    full_command: f64,
) -> Option<bool> {
    if !(0. ..=100.).contains(&current_command) {
        return None;
    }
    Some(supply_mean < current_setpoint - supply_error && current_command >= full_command)
}
