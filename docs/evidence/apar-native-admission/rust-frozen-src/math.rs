//! Ordered binary64 operations for the isolated APAR candidate.

#[derive(Clone, Debug, PartialEq)]
pub(super) enum MathError {
    Missing(String),
    Unrepresentable,
    UnknownRule,
}

pub(super) type MathResult<T> = Result<T, MathError>;

pub(super) fn finite(value: f64) -> MathResult<f64> {
    if value.is_finite() {
        Ok(value)
    } else {
        Err(MathError::Unrepresentable)
    }
}

pub(super) fn add(left: f64, right: f64) -> MathResult<f64> {
    finite(left + right)
}

pub(super) fn sub(left: f64, right: f64) -> MathResult<f64> {
    finite(left - right)
}

pub(super) fn divide(left: f64, right: f64) -> MathResult<f64> {
    finite(left / right)
}
