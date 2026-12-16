//! Independent forward-held bank with pinned bounded-integral/max-scale arithmetic.
use super::arithmetic::{Cause, Number};
#[derive(Default)]
pub struct Bank {
    intervals: Vec<(f64, f64, f64)>,
}
impl Bank {
    pub fn reset(&mut self) {
        self.intervals.clear();
    }
    pub fn hold(&mut self, start: f64, end: f64, value: Option<f64>) {
        if let Some(value) = value {
            if end > start {
                self.intervals.push((start, end, value));
            }
        } else {
            self.reset();
        }
    }
    pub fn mean(&self, now: f64, window: f64, current: Option<f64>) -> Number {
        let Some(current) = current else {
            return Number::Unknown(Cause::Missing);
        };
        if window == 0. {
            return Number::Known(current);
        }
        let left = now - window;
        if !left.is_finite() {
            return Number::Unknown(Cause::Warmup);
        }
        let mut cursor = left;
        let mut overlaps = Vec::new();
        let mut scale = 0.0f64;
        for &(start, end, value) in &self.intervals {
            let a = start.max(left);
            let b = end.min(now);
            if b <= a {
                continue;
            }
            if a > cursor {
                return Number::Unknown(Cause::Warmup);
            }
            let overlap = b - a;
            cursor = b;
            scale = scale.max(value.abs());
            overlaps.push((value, overlap));
        }
        if cursor < now {
            return Number::Unknown(Cause::Warmup);
        }
        if scale == 0. {
            return Number::Known(0.);
        }
        if scale <= (f64::MAX / 2.) / window {
            let mut sum = 0.;
            for (value, overlap) in overlaps {
                sum += value * overlap;
                if !sum.is_finite() {
                    return Number::Unknown(Cause::Arithmetic);
                }
            }
            Number::finite(sum / window)
        } else {
            let mut sum = 0.;
            for (value, overlap) in overlaps {
                sum += (value / scale) * (overlap / window);
                if !sum.is_finite() {
                    return Number::Unknown(Cause::Arithmetic);
                }
            }
            Number::finite(sum.clamp(-1., 1.) * scale)
        }
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn missing_current_does_not_reuse_history() {
        let mut bank = Bank::default();
        bank.hold(0., 60., Some(2.));
        bank.hold(60., 120., Some(4.));
        assert_eq!(bank.mean(120., 120., Some(100.)), Number::Known(3.));
        assert_eq!(bank.mean(120., 120., None), Number::Unknown(Cause::Missing));
        assert_eq!(bank.mean(120., 0., Some(-0.)), Number::Known(-0.));
    }
}
