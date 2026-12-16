//! Independent forward-held bank with pinned bounded-integral/max-scale arithmetic.
use super::arithmetic::{Cause, Number};
use std::collections::VecDeque;
#[derive(Default)]
pub struct Bank {
    intervals: VecDeque<(f64, f64, f64)>,
}
impl Bank {
    pub fn reset(&mut self) {
        self.intervals.clear();
    }
    /// Retire only intervals with no overlap at this row or any later control cut.
    pub fn expire(&mut self, now: f64, window: f64) {
        let left = now - window;
        if left.is_finite() {
            while self
                .intervals
                .front()
                .is_some_and(|(_, end, _)| *end <= left)
            {
                self.intervals.pop_front();
            }
        }
    }
    pub fn hold(&mut self, start: f64, end: f64, value: Option<f64>) {
        if let Some(value) = value {
            if end > start {
                self.intervals.push_back((start, end, value));
            }
        } else {
            self.reset();
        }
    }
    #[cfg(test)]
    pub fn mean(&self, now: f64, window: f64, current: Option<f64>) -> Number {
        self.mean_with_scratch(now, window, current, &mut Vec::new())
    }
    pub fn mean_with_scratch(
        &self,
        now: f64,
        window: f64,
        current: Option<f64>,
        overlaps: &mut Vec<(f64, f64)>,
    ) -> Number {
        overlaps.clear();
        let result = self.mean_inner(now, window, current, overlaps);
        overlaps.clear();
        result
    }
    fn mean_inner(
        &self,
        now: f64,
        window: f64,
        current: Option<f64>,
        overlaps: &mut Vec<(f64, f64)>,
    ) -> Number {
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
            for &(value, overlap) in overlaps.iter() {
                sum += value * overlap;
                if !sum.is_finite() {
                    return Number::Unknown(Cause::Arithmetic);
                }
            }
            Number::finite(sum / window)
        } else {
            let mut sum = 0.;
            for &(value, overlap) in overlaps.iter() {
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
    fn expiry_keeps_crossing_tuple_and_preserves_nonfinite_cutoffs() {
        let mut bank = Bank::default();
        bank.hold(0., 60., Some(-0.));
        bank.hold(60., 120., Some(2.));
        bank.hold(120., 180., Some(4.));
        bank.expire(180., 90.);
        assert_eq!(bank.intervals.len(), 2);
        assert_eq!(bank.intervals.front(), Some(&(60., 120., 2.)));
        bank.expire(f64::INFINITY, 90.);
        bank.expire(180., f64::NEG_INFINITY);
        bank.expire(180., f64::NAN);
        assert_eq!(bank.intervals.len(), 2);
        bank.expire(180., 60.);
        assert_eq!(bank.intervals.front(), Some(&(120., 180., 4.)));
        assert_eq!(bank.mean(180., 60., Some(4.)), Number::Known(4.));
    }
    #[test]
    fn one_scratch_reuses_capacity_across_banks_without_retaining_values() {
        let mut first = Bank::default();
        first.hold(0., 60., Some(2.));
        first.hold(60., 120., Some(4.));
        let mut second = Bank::default();
        second.hold(0., 120., Some(10.));
        let mut scratch = vec![(f64::MAX, f64::MAX)];
        assert_eq!(
            first.mean_with_scratch(120., 120., Some(4.), &mut scratch),
            Number::Known(3.)
        );
        let capacity = scratch.capacity();
        assert!(capacity >= 2 && scratch.is_empty());
        assert_eq!(
            second.mean_with_scratch(120., 120., Some(10.), &mut scratch),
            Number::Known(10.)
        );
        assert_eq!(scratch.capacity(), capacity);
        assert!(scratch.is_empty());
        assert_eq!(
            first.mean_with_scratch(180., 120., Some(4.), &mut scratch),
            Number::Unknown(Cause::Warmup)
        );
        assert!(scratch.is_empty());
        assert_eq!(
            first.mean_with_scratch(120., 120., None, &mut scratch),
            Number::Unknown(Cause::Missing)
        );
        assert!(scratch.is_empty());
        let Number::Known(zero) = first.mean_with_scratch(120., 0., Some(-0.), &mut scratch) else {
            panic!("zero-window current remains available");
        };
        assert_eq!(zero.to_bits(), (-0.0f64).to_bits());
        assert!(scratch.is_empty());
        first.reset();
        assert_eq!(scratch.capacity(), capacity);
        assert!(scratch.is_empty());
    }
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
