//! Two-sided supply/mixed-air disagreement in supplied free-cooling state2.
/// Compare independently processed means using the published positive fan-rise correction.
/// The combined threshold is literally sqrt(errorSAT² + errorMAT²), with errors validated0–20K.
/// Nonfinite literal residuals are unknown; no reassociation or clipping is performed.
/// Equality is healthy on both sides; state/proof/current validity/timers belong to the shared fold.
pub fn predicate(
    supply_mean: f64,
    mixed_mean: f64,
    supply_error: f64,
    mixed_error: f64,
    fan_rise: f64,
) -> Option<bool> {
    let residual = supply_mean - fan_rise - mixed_mean;
    residual
        .is_finite()
        .then(|| residual.abs() > (supply_error * supply_error + mixed_error * mixed_error).sqrt())
}
