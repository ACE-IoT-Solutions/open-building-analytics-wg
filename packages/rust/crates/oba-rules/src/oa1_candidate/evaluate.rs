//! SQL-native CASE priority, ROWS startup and current-inclusive interval confirmation.
use super::{
    input::{Input, Row},
    parameters::Parameters,
    summary, Error, Result,
};
use crate::openfdd_profile::{clock, error::Error as PrimitiveError};
use num_bigint::BigInt;
use serde_json::Value;
fn operation(value: f64) -> Result<f64> {
    if !value.is_finite() {
        Err(Error::source(PrimitiveError::new(
            "float_overflow",
            "Source float8 overflow",
        )))
    } else {
        Ok(value)
    }
}
fn sub(a: f64, b: f64) -> Result<f64> {
    operation(a - b)
}
fn mul(a: f64, b: f64) -> Result<f64> {
    let result = operation(a * b)?;
    if result == 0.0 && a != 0.0 && b != 0.0 {
        return Err(Error::source(PrimitiveError::new(
            "float_underflow",
            "Source float8 product underflow",
        )));
    }
    Ok(result)
}
fn div(a: f64, b: f64) -> Result<f64> {
    if b == 0.0 {
        return Err(Error::source(PrimitiveError::new(
            "division_by_zero",
            "Source float8 division by zero",
        )));
    }
    let result = operation(a / b)?;
    if result == 0.0 && a != 0.0 {
        return Err(Error::source(PrimitiveError::new(
            "float_underflow",
            "Source float8 quotient underflow",
        )));
    }
    Ok(result)
}
fn fan(row: &Row) -> Option<bool> {
    row[4].or(row[5]).map(|value| value > 0.05)
}
fn raw(row: &Row, fan: Option<bool>, started: bool, parameters: &Parameters) -> Result<bool> {
    if parameters.require >= 0.5 && row[6].is_none_or(|value| value <= 0.05) {
        return Ok(false);
    }
    if fan != Some(true) || !started {
        return Ok(false);
    }
    let (Some(mixed), Some(returned), Some(outdoor)) = (row[0], row[1], row[2]) else {
        return Ok(false);
    };
    if sub(returned, outdoor)?.abs() <= parameters.guard {
        return Ok(false);
    }
    let threshold = match row[3] {
        None => Some(parameters.minimum),
        Some(value) if !(0.0..=100.0).contains(&value) => Some(parameters.minimum),
        Some(0.0) => None,
        Some(value) => Some(sub(value, parameters.margin)?.max(0.0)),
    };
    // NULL or zero-floor threshold is not an earlier CASE gate: source11 proves this.
    let numerator = mul(100.0, sub(mixed, returned)?)?;
    let denominator = sub(outdoor, returned)?;
    let fraction = div(numerator, denominator)?;
    Ok(threshold.is_some_and(|minimum| fraction < minimum))
}
pub(super) fn run(input: &Input, parameters: &Parameters) -> Result<Value> {
    let intervals = clock::intervals(&input.ticks).map_err(Error::source)?;
    let fans: Vec<_> = input.rows.iter().map(fan).collect();
    let skipped = parameters.require >= 0.5 && !input.rows.iter().any(|row| row[6].is_some())
        || !fans.iter().any(Option::is_some);
    let mut raw_flags = Vec::with_capacity(input.rows.len());
    let mut activity = Vec::with_capacity(input.rows.len());
    let mut consecutive = 0;
    for (row, fan) in input.rows.iter().zip(&fans) {
        consecutive = if *fan == Some(true) {
            consecutive + 1
        } else {
            0
        };
        raw_flags.push(raw(
            row,
            *fan,
            consecutive >= parameters.startup,
            parameters,
        )?);
        activity.push(
            fan.is_some() && (parameters.require < 0.5 || row[6].is_some_and(|value| value > 0.05)),
        );
    }
    let mut confirmed = Vec::with_capacity(input.rows.len());
    let mut elapsed = 0_i128;
    for (index, (raw, &(held, _))) in raw_flags.iter().zip(&intervals).enumerate() {
        if index == 0 || *raw != raw_flags[index - 1] || intervals[index - 1].1 {
            elapsed = 0;
        }
        elapsed = elapsed.checked_add(held).ok_or_else(|| {
            Error::source(PrimitiveError::new(
                "numeric_profile_limit",
                "Exact held accumulator overflow",
            ))
        })?;
        let reached = BigInt::from(elapsed)
            * BigInt::from(10_u8).pow(parameters.confirmation.display_scale() as u32)
            >= parameters.confirmation.coefficient() * BigInt::from(1_000_000_u32);
        confirmed.push(*raw && reached);
    }
    summary::aggregate(&input.equipment, &intervals, &activity, &confirmed, skipped)
}
