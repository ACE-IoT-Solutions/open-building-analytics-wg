//! Private following-clock stages. Input units are explicit, never inferred.
//! This is not a public wire admission policy or a commissioned clock interface.

use super::reduction::{self, Compensated};

pub(crate) enum Index {
    /// Values are the original signed i64 ticks; None is the explicit NaT marker.
    Datetime {
        ticks: Vec<Option<i64>>,
        ticks_per_second: i64,
    },
    #[cfg_attr(
        not(test),
        expect(
            dead_code,
            reason = "Private non-datetime lab carrier only; public ingress always owns exact UTC clocks."
        )
    )]
    Other { len: usize },
}

#[derive(Debug)]
pub(crate) enum TimeError {
    Shape,
    Resolution,
    TimedeltaOverflow,
    RowCountNaN,
    RowCountInfinite,
}

impl Index {
    fn len(&self) -> usize {
        match self {
            Self::Datetime { ticks, .. } => ticks.len(),
            Self::Other { len } => *len,
        }
    }
}

/// None matches the source non-datetime OR empty-datetime row-count fallback.
pub(crate) fn deltas(index: &Index) -> Result<Option<Vec<f64>>, TimeError> {
    let Index::Datetime {
        ticks,
        ticks_per_second,
    } = index
    else {
        return Ok(None);
    };
    if ticks.is_empty() {
        return Ok(None);
    }
    if !matches!(*ticks_per_second, 1 | 1_000 | 1_000_000 | 1_000_000_000) {
        return Err(TimeError::Resolution);
    }
    let mut output = Vec::with_capacity(ticks.len());
    for pair in ticks.windows(2) {
        let delta = match (pair[0], pair[1]) {
            (Some(current), Some(next)) => {
                let difference = next
                    .checked_sub(current)
                    .ok_or(TimeError::TimedeltaOverflow)?;
                difference as f64 / *ticks_per_second as f64
            }
            _ => f64::NAN,
        };
        output.push(delta);
    }
    output.push(f64::NAN);
    Ok(Some(output))
}

pub(crate) fn held_seconds(index: &Index) -> Result<Option<Vec<f64>>, TimeError> {
    Ok(deltas(index)?.map(|values| {
        values
            .into_iter()
            .map(|delta| {
                if delta > 0.0 && delta <= 3600.0 {
                    delta
                } else {
                    0.0
                }
            })
            .collect()
    }))
}

pub(crate) fn confirm(
    index: &Index,
    raw: &[bool],
    poll_seconds: f64,
    confirm_seconds: f64,
) -> Result<Vec<bool>, TimeError> {
    if index.len() != raw.len() {
        return Err(TimeError::Shape);
    }
    if confirm_seconds <= 0.0 {
        return Ok(raw.to_vec());
    }
    if let Some(delta) = deltas(index)? {
        let mut state = Compensated::default();
        let mut previous_flag = None;
        let mut previous_gap = false;
        let mut output = Vec::with_capacity(raw.len());
        for (flag, elapsed) in raw.iter().copied().zip(delta) {
            if previous_flag != Some(flag) || previous_gap {
                state = Compensated::default();
            }
            let held = if elapsed > 0.0 && elapsed <= 3600.0 {
                elapsed
            } else {
                0.0
            };
            let accumulated = state.add(if flag { held } else { 0.0 });
            output.push(flag && accumulated >= confirm_seconds);
            previous_flag = Some(flag);
            previous_gap = elapsed > 3600.0;
        }
        return Ok(output);
    }
    // Python max(poll, 1) keeps a first-argument NaN; f64::max does not.
    let divisor = if poll_seconds < 1.0 {
        1.0
    } else {
        poll_seconds
    };
    let required = (confirm_seconds / divisor).ceil();
    if required.is_nan() {
        return Err(TimeError::RowCountNaN);
    }
    if required.is_infinite() {
        return Err(TimeError::RowCountInfinite);
    }
    // Python int can exceed usize. Every real Vec length is smaller: no row
    // can reach this finite threshold; retain the valid all-false outcome.
    if required >= usize::MAX as f64 {
        return Ok(vec![false; raw.len()]);
    }
    let required = if required < 1.0 { 1 } else { required as usize };
    let mut previous = None;
    let mut count = 0usize;
    Ok(raw
        .iter()
        .copied()
        .map(|flag| {
            count = if previous == Some(flag) { count + 1 } else { 1 };
            previous = Some(flag);
            flag && count >= required
        })
        .collect())
}

pub(crate) fn hours(index: &Index, flags: &[bool], poll_seconds: f64) -> Result<f64, TimeError> {
    if index.len() != flags.len() {
        return Err(TimeError::Shape);
    }
    let Some(held) = held_seconds(index)? else {
        return Ok(flags.iter().filter(|flag| **flag).count() as f64 * poll_seconds / 3600.0);
    };
    let weighted: Vec<f64> = flags
        .iter()
        .zip(held)
        .map(|(flag, held)| f64::from(u8::from(*flag)) * (held / 3600.0))
        .collect();
    Ok(reduction::nan_sum(&weighted))
}
