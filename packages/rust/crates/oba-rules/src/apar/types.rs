//! Explicit candidate input and typed failure boundaries.

use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::{collections::BTreeMap, fmt};

/// Raw typed observations; numeric strings and booleans remain distinct cells.
#[derive(Clone, Debug, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct AparInput {
    /// UTC Unix seconds; admission checks the original row order.
    pub timestamps: Vec<Value>,
    /// Equal-length columns in canonical units, with explicit missing cells.
    pub columns: BTreeMap<String, Vec<Value>>,
}

/// A stable code and JSON pointer for configuration, shape or clock refusal.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct AparError {
    /// Machine-readable refusal code.
    pub code: String,
    /// JSON pointer, using numeric original-row order for timestamp errors.
    pub path: String,
    /// Short explanation of the failed boundary.
    pub message: String,
}

impl AparError {
    pub(super) fn new(code: &str, path: &str, message: &str) -> Self {
        Self {
            code: code.into(),
            path: path.into(),
            message: message.into(),
        }
    }

    pub(super) fn config(path: &str, message: &str) -> Self {
        Self::new("invalid_configuration", path, message)
    }
}

impl fmt::Display for AparError {
    fn fmt(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(out, "{} at {}: {}", self.code, self.path, self.message)
    }
}

impl std::error::Error for AparError {}

pub(super) fn pointer(parent: &str, key: &str) -> String {
    format!("{parent}/{}", key.replace('~', "~0").replace('/', "~1"))
}

pub(super) fn numeric(value: &Value) -> Option<f64> {
    if !value.is_number() {
        return None;
    }
    value.as_f64().filter(|number| number.is_finite())
}

impl AparInput {
    /// Admit exact UTC nanosecond coordinates without manufacturing a cadence link.
    ///
    /// The numerical API remains binary64 seconds. Refuse the earliest original
    /// or projected ordering error or a changed exact-60-second classification.
    pub fn from_utc_nanoseconds(
        ticks: &[Option<i128>],
        columns: BTreeMap<String, Vec<Value>>,
    ) -> Result<Self, AparError> {
        let mut timestamps = Vec::with_capacity(ticks.len());
        let mut previous_tick: Option<i128> = None;
        let mut previous_seconds: Option<f64> = None;
        for (row, tick) in ticks.iter().enumerate() {
            let fail = || {
                AparError::new(
                    "invalid_timestamp",
                    &format!("/rows/{row}/timestamp"),
                    "Datetime projection must preserve clock order and cadence classification",
                )
            };
            let tick = tick.ok_or_else(fail)?;
            let whole = tick / 1_000_000_000;
            let remainder = tick % 1_000_000_000;
            let seconds = whole as f64 + remainder as f64 / 1e9;
            if !seconds.is_finite() {
                return Err(fail());
            }
            if let (Some(before), Some(projected)) = (previous_tick, previous_seconds) {
                let difference = tick
                    .checked_sub(before)
                    .filter(|delta| *delta > 0)
                    .ok_or_else(fail)?;
                if seconds <= projected
                    || (difference == 60_000_000_000) != (seconds - projected == 60.0)
                {
                    return Err(fail());
                }
            }
            previous_tick = Some(tick);
            previous_seconds = Some(seconds);
            timestamps.push(Value::from(seconds));
        }
        Ok(Self {
            timestamps,
            columns,
        })
    }

    /// Convert the existing numeric interface without coercing any typed cell.
    pub fn from_numeric(input: &crate::Inputs) -> Self {
        Self {
            timestamps: input.timestamps.iter().map(|v| Value::from(*v)).collect(),
            columns: input
                .columns
                .iter()
                .map(|(key, values)| {
                    (
                        key.clone(),
                        values
                            .iter()
                            .map(|value| value.map(Value::from).unwrap_or(Value::Null))
                            .collect(),
                    )
                })
                .collect(),
        }
    }

    pub(super) fn value(&self, column: &str, row: usize) -> Option<f64> {
        self.columns
            .get(column)
            .and_then(|values| values.get(row))
            .and_then(numeric)
    }
}

/// Internal numerical reads shared by raw and immutable prepared batches.
pub(super) trait Observation {
    fn value(&self, column: &str, row: usize) -> Option<f64>;
}
impl Observation for AparInput {
    fn value(&self, column: &str, row: usize) -> Option<f64> {
        AparInput::value(self, column, row)
    }
}
