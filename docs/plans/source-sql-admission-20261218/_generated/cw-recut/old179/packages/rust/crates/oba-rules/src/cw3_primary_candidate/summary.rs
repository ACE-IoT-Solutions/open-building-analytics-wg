//! PRIVATE typed finalization science with exact clock owner and separate tuple.
//! Stage booleans are computed internal intermediates, never public input fields.
use super::{
    decimal,
    time::{self, Index, TimeError},
};

pub(crate) struct Input<'a> {
    pub index: &'a Index,
    pub raw: &'a [bool],
    pub active: Option<&'a [bool]>,
    pub assessed: Option<&'a [bool]>,
    pub poll_seconds: f64,
    pub confirm_seconds: f64,
}

pub(crate) struct Summary {
    pub raw: Vec<bool>,
    pub confirmed: Vec<bool>,
    pub status: &'static str,
    pub tuple_fault_hours: f64,
    pub fault_hours: f64,
    pub fault_pct: f64,
    pub sample_count: usize,
    pub fault_sample_count: usize,
    pub active_sample_count: usize,
    pub total_sample_count: usize,
    pub active_hours_metric: Option<f64>,
    pub notes: String,
}

#[derive(Debug)]
pub(crate) enum Error {
    Shape,
    Clock(TimeError),
    Numeric(crate::openfdd_profile::error::Error),
}

impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::Clock(error) => write!(f, "summary clock: {error:?}"),
            Self::Numeric(error) => write!(f, "summary numeric: {error}"),
            Self::Shape => f.write_str("summary mask shape mismatch"),
        }
    }
}

pub(crate) fn finalize(input: Input<'_>) -> Result<Summary, Error> {
    let rows = input.raw.len();
    if input.active.is_some_and(|mask| mask.len() != rows)
        || input.assessed.is_some_and(|mask| mask.len() != rows)
    {
        return Err(Error::Shape);
    }
    let all = vec![true; rows];
    let active = input.active.unwrap_or(&all);
    let raw: Vec<bool> = input
        .raw
        .iter()
        .zip(active)
        .map(|(raw, active)| *raw && *active)
        .collect();
    let confirmed = time::confirm(input.index, &raw, input.poll_seconds, input.confirm_seconds)
        .map_err(Error::Clock)?;
    let active_count = active.iter().filter(|on| **on).count();
    let fault_count = confirmed.iter().filter(|on| **on).count();
    let active_hours =
        time::hours(input.index, active, input.poll_seconds).map_err(Error::Clock)?;
    let fault_hours =
        time::hours(input.index, &confirmed, input.poll_seconds).map_err(Error::Clock)?;
    let denominator = match input.assessed {
        Some(mask) => time::hours(input.index, mask, input.poll_seconds).map_err(Error::Clock)?,
        None => active_hours,
    };
    let percentage = if denominator != 0.0 {
        100.0 * fault_hours / denominator
    } else {
        0.0
    };
    let active_hours_metric = if input.assessed.is_some() {
        Some(decimal::round(denominator, 6).map_err(Error::Numeric)?)
    } else {
        None
    };
    let notes = if fault_count > 0 {
        format!(
            "{}h fault ({}% of active)",
            decimal::one_decimal(fault_hours),
            decimal::one_decimal(percentage)
        )
    } else {
        "No confirmed faults".into()
    };
    Ok(Summary {
        raw,
        confirmed,
        status: if fault_count > 0 { "FAULT" } else { "PASS" },
        tuple_fault_hours: if fault_count > 0 { fault_hours } else { 0.0 },
        fault_hours: decimal::round(fault_hours, 2).map_err(Error::Numeric)?,
        fault_pct: decimal::round(percentage, 2).map_err(Error::Numeric)?,
        sample_count: if input.active.is_some() {
            active_count
        } else {
            rows
        },
        fault_sample_count: fault_count,
        active_sample_count: active_count,
        total_sample_count: rows,
        active_hours_metric,
        notes,
    })
}
