//! Handwritten physical-proof priority, startup, lazy float8 subtraction and streak fold.
use super::{input::Row, parameters::Parameters, summary, Error, Result};
use crate::openfdd_profile::{clock, error::Error as CodecError};
use num_bigint::BigInt;
use serde_json::Value;
fn physical(row: &Row) -> Option<bool> {
    for (index, bound) in [
        (3, 0.05),
        (4, 0.05),
        (5, 0.5),
        (6, 0.5),
        (7, 0.0630902),
        (2, 0.5),
        (8, 0.05),
    ] {
        if let Some(value) = row.cells[index] {
            return Some(value > bound);
        }
    }
    None
}
fn raw(row: &Row, proof: Option<bool>, started: bool, p: &Parameters) -> Result<bool> {
    if p.require >= 0.5 && row.cells[8].is_none_or(|v| v <= 0.05) {
        return Ok(false);
    }
    let (Some(supply), Some(returned)) = (row.cells[0], row.cells[1]) else {
        return Ok(false);
    };
    if proof != Some(true) || !started {
        return Ok(false);
    }
    let difference = returned - supply;
    if !difference.is_finite() {
        return Err(Error::source(CodecError::new(
            "float_overflow",
            "Source float8 subtraction overflow",
        )));
    }
    Ok(difference < p.minimum)
}
pub(super) fn evaluate(identity: &Option<String>, rows: &[Row], p: &Parameters) -> Result<Value> {
    let ticks = rows.iter().map(|row| row.tick).collect::<Vec<_>>();
    let intervals = clock::intervals(&ticks).map_err(Error::invariant)?;
    let (mut flags, mut active) = (
        Vec::with_capacity(rows.len()),
        Vec::with_capacity(rows.len()),
    );
    let mut on_rows = 0;
    for row in rows {
        let proof = physical(row);
        on_rows = if proof == Some(true) { on_rows + 1 } else { 0 };
        flags.push(raw(row, proof, on_rows >= p.startup, p)?);
        active.push(p.require < 0.5 || row.cells[8].is_some_and(|v| v > 0.05));
    }
    let (mut confirmed, mut elapsed) = (Vec::with_capacity(rows.len()), 0_i128);
    for (i, (&flag, &(held, _))) in flags.iter().zip(&intervals).enumerate() {
        if i == 0 || flag != flags[i - 1] || intervals[i - 1].1 {
            elapsed = 0;
        }
        elapsed = elapsed.checked_add(held).ok_or_else(|| {
            Error::new("internal_invariant", "", "Exact held accumulator exceeded")
        })?;
        let reached = BigInt::from(elapsed)
            * BigInt::from(10u8).pow(p.confirmation.display_scale() as u32)
            >= p.confirmation.coefficient() * BigInt::from(1_000_000u32);
        confirmed.push(flag && reached);
    }
    // SQL NULL=NULL is UNKNOWN, so only text groups can receive the rp override.
    let skipped =
        identity.is_some() && p.require >= 0.5 && !rows.iter().any(|r| r.cells[8].is_some());
    summary::aggregate(identity, &intervals, &active, &confirmed, skipped)
}
