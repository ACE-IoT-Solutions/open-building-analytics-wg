//! Mixed/outdoor-air disagreement in supplied mechanical/full-outdoor-air cooling state3.
/// Use the literal difference and RSS; unrepresentable residuals are unknown, never infinity faults.
/// Current validity, independent windows and controls belong to the shared fold.
pub fn predicate(
    mixed_mean: f64,
    outdoor_mean: f64,
    mixed_error: f64,
    outdoor_error: f64,
) -> Option<bool> {
    let residual = mixed_mean - outdoor_mean;
    residual.is_finite().then(|| {
        residual.abs() > (mixed_error * mixed_error + outdoor_error * outdoor_error).sqrt()
    })
}
