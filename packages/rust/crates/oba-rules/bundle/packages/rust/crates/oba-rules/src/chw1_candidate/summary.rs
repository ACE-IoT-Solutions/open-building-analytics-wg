//! Five source fields with exact selected-CASE NUMERIC display scales.
use super::{Error, Result};
use crate::openfdd_profile::numeric::Numeric;
use num_bigint::BigInt;
use num_traits::Zero;
use serde_json::{json, Value};
fn total(intervals: &[(i128, bool)], mask: Option<&[bool]>) -> Result<Numeric> {
    let mut sum = Numeric::parse("0.0").map_err(Error::invariant)?;
    for (i, &(held, _)) in intervals.iter().enumerate() {
        let value = if held > 0 && mask.is_none_or(|flags| flags[i]) {
            Numeric::new(BigInt::from(held), 6)
        } else {
            Numeric::parse("0.0")
        }
        .map_err(Error::invariant)?;
        sum = sum.add(&value).map_err(Error::invariant)?;
    }
    Ok(sum)
}
pub(super) fn aggregate(
    identity: &Option<String>,
    intervals: &[(i128, bool)],
    active: &[bool],
    confirmed: &[bool],
    skipped: bool,
) -> Result<Value> {
    if skipped {
        return Ok(
            json!({"equipment_id":identity,"fault_hours":null,"covered_hours":"0.0","active_hours":"0.0","fault_pct":null}),
        );
    }
    let fault = total(intervals, Some(confirmed))?;
    let coverage = total(intervals, None)?;
    let activity = total(intervals, Some(active))?;
    let hour = Numeric::parse("3600.0").map_err(Error::invariant)?;
    let percent = if activity.coefficient().is_zero() {
        "0.0".into()
    } else {
        Numeric::parse("100.0")
            .and_then(|n| n.mul(&fault))
            .and_then(|n| n.div(&activity))
            .map_err(Error::invariant)?
            .text()
    };
    Ok(
        json!({"equipment_id":identity,"fault_hours":fault.div(&hour).map_err(Error::invariant)?.text(),"covered_hours":coverage.div(&hour).map_err(Error::invariant)?.text(),"active_hours":activity.div(&hour).map_err(Error::invariant)?.text(),"fault_pct":percent}),
    )
}
