//! Mixed-air temperature above the error-adjusted mixing envelope.
/// Compare independently processed means using a strict upper-bound inequality.
pub fn predicate(
    mixed: f64,
    returned: f64,
    outdoor: f64,
    mixed_error: f64,
    return_error: f64,
    outdoor_error: f64,
) -> bool {
    mixed - mixed_error > (returned + return_error).max(outdoor + outdoor_error)
}
