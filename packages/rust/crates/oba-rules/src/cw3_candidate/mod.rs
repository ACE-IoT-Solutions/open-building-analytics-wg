//! Private typed CW3 science, only compiled in unit tests; no shipped API/capability.
mod parameters;
mod summary;
#[cfg(test)]
mod tests;
use crate::openfdd_profile::{clock, error::Error as CodecError};
use num_bigint::BigInt;
use parameters::{Parameters, Rule};
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};
#[derive(Debug)]
struct Error {
    sqlstate: Option<&'static str>,
    message: String,
}
impl Error {
    fn invalid(message: impl Into<String>) -> Self {
        Self {
            sqlstate: None,
            message: message.into(),
        }
    }
}
impl From<CodecError> for Error {
    fn from(error: CodecError) -> Self {
        Self::invalid(error.to_string())
    }
}
type Result<T> = std::result::Result<T, Error>;
#[derive(Clone)]
struct Row {
    source: Option<String>,
    tick: i128,
    cells: [Option<f64>; 8],
}
fn physical(row: &Row) -> Option<bool> {
    for (index, threshold) in [(3, 0.05), (4, 0.05), (5, 0.0630902), (6, 0.5)] {
        if let Some(value) = row.cells[index] {
            return Some(value > threshold);
        }
    }
    None
}
fn raw(row: &Row, proof: Option<bool>, started: bool, p: &Parameters) -> Result<bool> {
    if p.require >= 0.5 && row.cells[7].is_none_or(|status| status <= 0.05) {
        return Ok(false);
    }
    let (Some(water), Some(wet)) = (row.cells[0], row.cells[1]) else {
        return Ok(false);
    };
    if proof == Some(false) {
        return Ok(false);
    }
    if p.rule == Rule::Opt {
        return Ok(started && water < (wet + p.approach) - p.slack);
    }
    if row.cells[2].is_none_or(|fan| fan < 0.5) {
        return Ok(false);
    }
    if p.rule == Rule::Fan {
        return Ok(water > (wet + p.approach) + p.excess);
    }
    let difference = water - wet;
    if !difference.is_finite() {
        return Err(Error {
            sqlstate: Some("22003"),
            message: "Source float8 subtraction overflow".into(),
        });
    }
    Ok(difference > p.approach)
}
fn group(identity: &Option<String>, rows: &[Row], p: &Parameters) -> Result<Value> {
    let ticks = rows.iter().map(|r| r.tick).collect::<Vec<_>>();
    if ticks.windows(2).any(|v| v[1].checked_sub(v[0]).is_none()) {
        return Err(Error::invalid("Clock interval exceeds integer domain"));
    }
    let intervals = clock::intervals(&ticks)?;
    let (mut flags, mut active, mut consecutive) = (Vec::new(), Vec::new(), 0);
    for row in rows {
        let proof = physical(row);
        let on = proof.unwrap_or_else(|| row.cells[7].is_some_and(|s| s > 0.05));
        consecutive = if on { consecutive + 1 } else { 0 };
        flags.push(raw(row, proof, consecutive >= p.startup, p)?);
        active.push(p.require < 0.5 || row.cells[7].is_some_and(|s| s > 0.05));
    }
    let (mut confirmed, mut elapsed) = (Vec::new(), 0_i128);
    for (i, (&flag, &(held, _))) in flags.iter().zip(&intervals).enumerate() {
        if i == 0 || flag != flags[i - 1] || intervals[i - 1].1 {
            elapsed = 0;
        }
        elapsed = elapsed
            .checked_add(held)
            .ok_or_else(|| Error::invalid("Held accumulator exceeds integer domain"))?;
        let reached = BigInt::from(elapsed)
            * BigInt::from(10u8).pow(p.confirmation.display_scale() as u32)
            >= p.confirmation.coefficient() * BigInt::from(1_000_000u32);
        confirmed.push(flag && reached);
    }
    let skipped =
        identity.is_some() && p.require >= 0.5 && !rows.iter().any(|r| r.cells[7].is_some());
    summary::aggregate(identity, &intervals, &active, &confirmed, skipped)
}
fn evaluate(id: &str, rows: &[Row], poll: f64, overrides: &[(String, f64)]) -> Result<Vec<Value>> {
    let p = parameters::prepare(id, poll, overrides)?;
    let mut groups: BTreeMap<Option<String>, Vec<Row>> = BTreeMap::new();
    let mut seen = BTreeSet::new();
    for row in rows {
        if row.source.as_ref().is_some_and(|s| s.contains('\0'))
            || row.cells.iter().flatten().any(|v| !v.is_finite())
        {
            return Err(Error::invalid(
                "Finite source cells and PostgreSQL text required",
            ));
        }
        if !seen.insert((row.source.clone(), row.tick)) {
            return Err(Error::invalid("Source clocks must be unique per equipment"));
        }
        groups
            .entry(row.source.clone())
            .or_default()
            .push(row.clone());
    }
    let mut results = Vec::new();
    for (identity, mut rows) in groups {
        rows.sort_by_key(|r| r.tick);
        results.push(group(&identity, &rows, &p)?);
    }
    Ok(results)
}
