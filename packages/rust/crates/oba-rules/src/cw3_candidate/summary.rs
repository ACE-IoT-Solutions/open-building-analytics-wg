//! Native exact source NUMERIC aggregate display, including selected-CASE scales.
use super::Result;
use crate::openfdd_profile::numeric::Numeric;
use num_bigint::BigInt;
use num_traits::Zero;
use serde_json::{json, Value};
fn total(intervals: &[(i128, bool)], mask: Option<&[bool]>) -> Result<Numeric> {
    let mut result = Numeric::parse("0.0")?;
    for (i, &(held, _)) in intervals.iter().enumerate() {
        let value = if held > 0 && mask.is_none_or(|flags| flags[i]) {
            Numeric::new(BigInt::from(held), 6)?
        } else {
            Numeric::parse("0.0")?
        };
        result = result.add(&value)?;
    }
    Ok(result)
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
    let hour = Numeric::parse("3600.0")?;
    let percent = if activity.coefficient().is_zero() {
        "0.0".into()
    } else {
        Numeric::parse("100.0")?.mul(&fault)?.div(&activity)?.text()
    };
    Ok(
        json!({"equipment_id":identity,"fault_hours":fault.div(&hour)?.text(),"covered_hours":coverage.div(&hour)?.text(),"active_hours":activity.div(&hour)?.text(),"fault_pct":percent}),
    )
}
