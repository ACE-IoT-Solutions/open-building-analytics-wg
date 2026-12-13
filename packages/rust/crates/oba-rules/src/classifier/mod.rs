//! Independent G36 diagnostic-state binding utility; no rule or timer evaluation.
mod config;
use crate::Inputs;
use config::{pointer, Binding, Mode, Operand};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::BTreeMap;

/// One structural input error; serialization fits the contract's `error` envelope.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct ClassifierError {
    /// Stable contract error code.
    pub code: String,
    /// JSON Pointer naming the affected configuration, column or original row.
    pub path: String,
}
impl ClassifierError {
    fn new(code: &str, path: impl Into<String>) -> Self {
        Self {
            code: code.into(),
            path: path.into(),
        }
    }
}
impl std::fmt::Display for ClassifierError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{}: {}", self.code, self.path)
    }
}
impl std::error::Error for ClassifierError {}
/// One original observation's state and evidence assessment.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct StateRow {
    /// Diagnostic AHU state 1–5, absent when off or unknown.
    pub state: Option<u8>,
    /// `classified`, `equipment_off` or `unknown`.
    pub assessment: String,
    /// Stable assessment reason, absent for classified rows.
    pub reason: Option<String>,
    /// Affected column name, absent for classified/off/ambiguous rows.
    pub input: Option<String>,
}
impl StateRow {
    fn outcome(
        state: Option<u8>,
        assessment: &str,
        reason: Option<&str>,
        input: Option<&str>,
    ) -> Self {
        Self {
            state,
            assessment: assessment.into(),
            reason: reason.map(String::from),
            input: input.map(String::from),
        }
    }
    fn unknown(reason: &str, input: Option<&str>) -> Self {
        Self::outcome(None, "unknown", Some(reason), input)
    }
}
struct Bound<'a> {
    columns: BTreeMap<&'a str, &'a [Option<f64>]>,
}
impl Bound<'_> {
    fn value(&self, name: &str, index: usize) -> Option<f64> {
        self.columns[name][index].filter(|v| v.is_finite())
    }
    fn operand(
        &self,
        operand: &Operand,
        index: usize,
        errors: &mut BTreeMap<String, &'static str>,
    ) -> f64 {
        match operand {
            Operand::Constant(v) => *v,
            Operand::Column(name) => match self.value(name, index) {
                None => {
                    errors.insert(name.clone(), "missing_input");
                    0.
                }
                Some(v) if !(0. ..=100.).contains(&v) => {
                    errors.insert(name.clone(), "invalid_input");
                    v
                }
                Some(v) => v,
            },
        }
    }
    fn row(&self, binding: &Binding, index: usize) -> StateRow {
        let Some(proof) = self.value(&binding.proof, index) else {
            return StateRow::unknown("run_proof_unknown", Some(&binding.proof));
        };
        if binding.command_proof && !(0. ..=100.).contains(&proof) {
            return StateRow::unknown("invalid_input", Some(&binding.proof));
        }
        if proof <= binding.threshold {
            return StateRow::outcome(None, "equipment_off", Some("run_proof_false"), None);
        }
        let state = match &binding.mode {
            Mode::Supplied(name) => match self.value(name, index) {
                None => return StateRow::unknown("missing_input", Some(name)),
                Some(v) if !(1. ..=5.).contains(&v) || v.fract() != 0. => {
                    return StateRow::unknown("invalid_state", Some(name))
                }
                Some(v) => v as u8,
            },
            Mode::Derived {
                heat,
                cool,
                damper,
                low,
                high,
            } => {
                let mut errors = BTreeMap::new();
                let h = self.operand(heat, index, &mut errors);
                let c = self.operand(cool, index, &mut errors);
                let d = self.operand(damper, index, &mut errors);
                let l = self.operand(low, index, &mut errors);
                if let Some((name, reason)) = errors.first_key_value() {
                    return StateRow::unknown(reason, Some(name));
                }
                let matches = [
                    h > 0. && c == 0. && d == l,
                    h == 0. && c == 0. && l.min(*high) < d && d < l.max(*high),
                    h == 0. && c > 0. && d == *high,
                    h == 0. && c > 0. && d == l,
                ];
                if matches.iter().filter(|v| **v).count() > 1 {
                    return StateRow::unknown("ambiguous_state", None);
                }
                matches.iter().position(|v| *v).map_or(5, |i| i as u8 + 1)
            }
        };
        StateRow::outcome(Some(state), "classified", None, None)
    }
}
/// Classify aligned native inputs under `g36-mzvav-state-1`.
/// Validation precedence is configuration, bound-column presence, all lengths, then timestamps.
/// Missing/nonfinite cells are unknown evidence; no automatic proof fallback or unit inference occurs.
pub fn classify_operating_state(
    binding: &Value,
    inputs: &Inputs,
) -> Result<Vec<StateRow>, ClassifierError> {
    let binding = Binding::parse(binding)?;
    let mut missing: Vec<_> = binding
        .columns
        .iter()
        .filter(|name| !inputs.columns.contains_key(*name))
        .map(|name| pointer("/columns", name))
        .collect();
    missing.sort();
    if let Some(path) = missing.into_iter().next() {
        return Err(ClassifierError::new("missing_column", path));
    }
    let mut shape: Vec<_> = inputs
        .columns
        .iter()
        .filter(|(_, values)| values.len() != inputs.timestamps.len())
        .map(|(name, _)| pointer("/columns", name))
        .collect();
    shape.sort();
    if let Some(path) = shape.into_iter().next() {
        return Err(ClassifierError::new("invalid_input_shape", path));
    }
    for (index, timestamp) in inputs.timestamps.iter().enumerate() {
        if !timestamp.is_finite() || (index > 0 && *timestamp <= inputs.timestamps[index - 1]) {
            return Err(ClassifierError::new(
                "invalid_timestamp",
                format!("/rows/{index}"),
            ));
        }
    }
    let bound = Bound {
        columns: binding
            .columns
            .iter()
            .map(|name| (name.as_str(), inputs.columns[name].as_slice()))
            .collect(),
    };
    Ok((0..inputs.timestamps.len())
        .map(|index| bound.row(&binding, index))
        .collect())
}
