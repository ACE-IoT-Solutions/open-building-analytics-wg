//! Excessive operating-state changes in a trailing elapsed-time window.
/// Strictly exceed the allowed transition count.
pub fn predicate(count: usize, maximum: f64) -> bool {
    count as f64 > maximum
}
