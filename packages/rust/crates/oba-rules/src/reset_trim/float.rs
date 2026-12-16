//! Independently handwritten checked binary64 operations from pinned PG semantics.
use super::Error;
fn refusal() -> Error {
    Error {
        code: "source_execution_error",
        path: "/history".to_owned(),
        sqlstate: Some("22003"),
    }
}
fn finite_result(result: f64, left: f64, right: f64) -> Result<f64, Error> {
    if result.is_infinite() && left.is_finite() && right.is_finite() {
        Err(refusal())
    } else {
        Ok(result)
    }
}
pub fn add(left: f64, right: f64) -> Result<f64, Error> {
    finite_result(left + right, left, right)
}
pub fn subtract(left: f64, right: f64) -> Result<f64, Error> {
    finite_result(left - right, left, right)
}
pub fn multiply(left: f64, right: f64) -> Result<f64, Error> {
    let result = finite_result(left * right, left, right)?;
    if result == 0.0 && left != 0.0 && right != 0.0 {
        Err(refusal())
    } else {
        Ok(result)
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn checked_source_primitive() {
        assert!(add(f64::MAX, f64::MAX).is_err());
        assert!(subtract(f64::MAX, -f64::MAX).is_err());
        assert!(multiply(f64::MIN_POSITIVE, f64::MIN_POSITIVE).is_err());
        assert_eq!(multiply(f64::from_bits(1), 1.0).unwrap().to_bits(), 1);
        assert_eq!(multiply(0.0, 1.0).unwrap(), 0.0);
    }
}
