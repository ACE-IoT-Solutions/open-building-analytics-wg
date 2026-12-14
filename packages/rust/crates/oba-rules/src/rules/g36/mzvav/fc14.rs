//! FC14: signed qualified AIR-reference station difference; later-public-p basis.
/// A nonfinite literal residual is unavailable arithmetic, not a fault.
pub fn predicate(
    entering: f64,
    leaving: f64,
    entering_error: f64,
    leaving_error: f64,
    included_fan: f64,
) -> Option<bool> {
    let residual = entering - leaving;
    residual.is_finite().then(|| {
        residual
            >= (entering_error * entering_error + leaving_error * leaving_error).sqrt()
                - included_fan
    })
}
