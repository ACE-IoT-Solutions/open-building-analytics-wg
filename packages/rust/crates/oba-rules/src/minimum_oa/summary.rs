//! Exact per-CASE NUMERIC scales; never route through fixed-scale six-rule summaries.
use super::{Error, Result};
use crate::openfdd_profile::numeric::Numeric;
use num_bigint::BigInt;
use num_traits::Zero;
use serde_json::{json, Value};
fn sum_selected(intervals: &[(i128, bool)], enabled: Option<&[bool]>) -> Result<Numeric> {
    let mut sum = Numeric::parse("0.0").map_err(Error::source)?;
    for (index, &(held, _)) in intervals.iter().enumerate() {
        let selected = enabled.is_none_or(|flags| flags[index]);
        let value = if selected && held != 0 {
            Numeric::new(BigInt::from(held), 6)
        } else {
            Numeric::parse("0.0")
        }
        .map_err(Error::source)?;
        sum = sum.add(&value).map_err(Error::source)?;
    }
    Ok(sum)
}
pub(super) fn aggregate(
    equipment: &str,
    intervals: &[(i128, bool)],
    active: &[bool],
    confirmed: &[bool],
    skipped: bool,
) -> Result<Value> {
    if intervals.is_empty() {
        return Ok(Value::Null);
    }
    if skipped {
        return Ok(
            json!({"equipment_id":equipment,"fault_hours":null,"covered_hours":"0.0","active_hours":"0.0","fault_pct":null}),
        );
    }
    let covered = sum_selected(intervals, None)?;
    let activity = sum_selected(intervals, Some(active))?;
    let fault = sum_selected(intervals, Some(confirmed))?;
    let hour = Numeric::parse("3600.0").map_err(Error::source)?;
    let percent = if activity.coefficient().is_zero() {
        "0.0".to_owned()
    } else {
        Numeric::parse("100.0")
            .map_err(Error::source)?
            .mul(&fault)
            .map_err(Error::source)?
            .div(&activity)
            .map_err(Error::source)?
            .text()
    };
    Ok(
        json!({"equipment_id":equipment,"fault_hours":fault.div(&hour).map_err(Error::source)?.text(),"covered_hours":covered.div(&hour).map_err(Error::source)?.text(),"active_hours":activity.div(&hour).map_err(Error::source)?.text(),"fault_pct":percent}),
    )
}
