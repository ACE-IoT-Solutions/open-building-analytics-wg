//! Ordered binary64 primitives and strong three-valued dependent evaluation.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Cause {
    Arithmetic,
    Missing,
    Structural,
    Ineligible,
    Warmup,
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Number {
    Known(f64),
    Unknown(Cause),
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Truth {
    Known(bool),
    Unknown(Cause),
}
impl Cause {
    fn rank(self) -> usize {
        match self {
            Self::Arithmetic => 0,
            Self::Missing => 1,
            Self::Structural => 2,
            Self::Ineligible => 3,
            Self::Warmup => 4,
        }
    }
    fn strongest(self, other: Self) -> Self {
        if self.rank() <= other.rank() {
            self
        } else {
            other
        }
    }
}
impl Number {
    pub fn finite(value: f64) -> Self {
        if value.is_finite() {
            Self::Known(value)
        } else {
            Self::Unknown(Cause::Arithmetic)
        }
    }
    fn unary(self, operation: impl FnOnce(f64) -> f64) -> Self {
        match self {
            Self::Known(v) => Self::finite(operation(v)),
            unknown => unknown,
        }
    }
    fn binary(self, other: Self, operation: impl FnOnce(f64, f64) -> f64) -> Self {
        match (self, other) {
            (Self::Known(a), Self::Known(b)) => Self::finite(operation(a, b)),
            (Self::Unknown(a), Self::Unknown(b)) => Self::Unknown(a.strongest(b)),
            (Self::Unknown(c), _) | (_, Self::Unknown(c)) => Self::Unknown(c),
        }
    }
    pub fn add(self, other: Self) -> Self {
        self.binary(other, |a, b| a + b)
    }
    pub fn sub(self, other: Self) -> Self {
        self.binary(other, |a, b| a - b)
    }
    pub fn mul(self, other: Self) -> Self {
        self.binary(other, |a, b| a * b)
    }
    pub fn min(self, other: Self) -> Self {
        self.binary(other, |a, b| if a <= b { a } else { b })
    }
    pub fn max(self, other: Self) -> Self {
        self.binary(other, |a, b| if a >= b { a } else { b })
    }
    pub fn abs(self) -> Self {
        self.unary(f64::abs)
    }
    pub fn sqrt(self) -> Self {
        self.unary(f64::sqrt)
    }
    pub fn div(self, other: Self) -> Self {
        if matches!(self, Self::Known(_)) && other == Self::Known(0.) {
            Self::Unknown(Cause::Ineligible)
        } else {
            self.binary(other, |a, b| a / b)
        }
    }
    pub fn compare(self, other: Self, operation: impl FnOnce(f64, f64) -> bool) -> Truth {
        match (self, other) {
            (Self::Known(a), Self::Known(b)) => Truth::Known(operation(a, b)),
            (Self::Unknown(a), Self::Unknown(b)) => Truth::Unknown(a.strongest(b)),
            (Self::Unknown(c), _) | (_, Self::Unknown(c)) => Truth::Unknown(c),
        }
    }
}
impl Truth {
    pub fn and(self, other: Self) -> Self {
        match (self, other) {
            (Self::Known(false), _) | (_, Self::Known(false)) => Self::Known(false),
            (Self::Known(true), r) | (r, Self::Known(true)) => r,
            (Self::Unknown(a), Self::Unknown(b)) => Self::Unknown(a.strongest(b)),
        }
    }
    pub fn or(self, other: Self) -> Self {
        match (self, other) {
            (Self::Known(true), _) | (_, Self::Known(true)) => Self::Known(true),
            (Self::Known(false), r) | (r, Self::Known(false)) => r,
            (Self::Unknown(a), Self::Unknown(b)) => Self::Unknown(a.strongest(b)),
        }
    }
    pub fn assess_when(self, predicate: impl FnOnce() -> Self) -> Self {
        match self {
            Self::Known(true) => predicate(),
            Self::Known(false) => Self::Unknown(Cause::Ineligible),
            unknown => unknown,
        }
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn overflow_cannot_be_repaired() {
        assert_eq!(
            Number::Known(f64::MAX)
                .mul(Number::Known(2.))
                .div(Number::Known(2.)),
            Number::Unknown(Cause::Arithmetic)
        );
    }
    #[test]
    fn masks_follow_strong_logic() {
        let hole = Truth::Unknown(Cause::Missing);
        assert_eq!(hole.or(Truth::Known(true)), Truth::Known(true));
        assert_eq!(hole.or(Truth::Known(false)), hole);
        assert_eq!(hole.and(Truth::Known(false)), Truth::Known(false));
    }
    #[test]
    fn signed_zero_is_domain_failure() {
        assert_eq!(
            Number::Known(1.).div(Number::Known(-0.)),
            Number::Unknown(Cause::Ineligible)
        );
    }
}
