//! Original normalized-signal educational screening predicate.
/// A trailing range at or below tolerance is flat.
pub fn predicate(minimum: f64, maximum: f64, tolerance: f64) -> bool {
    maximum - minimum <= tolerance
}
