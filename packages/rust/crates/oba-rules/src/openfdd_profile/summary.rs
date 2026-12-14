use super::{clock, error::Result, numeric::Numeric};
use num_bigint::BigInt;
use num_traits::Zero;
use serde_json::{json, Value};
fn sum(values: impl Iterator<Item = Numeric>) -> Result<Numeric> {
    let mut total = None;
    for v in values {
        total = Some(match total {
            None => v,
            Some(t) => Numeric::add(&t, &v)?,
        });
    }
    Ok(total.unwrap_or(Numeric::new(BigInt::zero(), 1)?))
}
pub(crate) fn summarize(
    holds: &[i128],
    active: &[bool],
    confirmed: &[bool],
    running: &[bool],
    no_proof: bool,
    capture: Option<&mut Value>,
) -> Result<(Value, Value)> {
    if holds.is_empty() {
        if let Some(c) = capture {
            *c = json!({"suppression":{"noRunProof":no_proof,"insufficientRunningSamples":false,"runningSamples":0,"sampleCount":0,"runningSamplePercent":null},"heldTotalsMicroseconds":{"unsuppressedCovered":"0","unsuppressedActive":"0","unsuppressedConfirmed":"0","covered":"0","active":"0","fault":"0"}});
        }
        return Ok((
            json!({"status":"not_assessed","reason":"no_data","activeSeconds":0,"coveredSeconds":0,"faultSeconds":0}),
            Value::Null,
        ));
    }
    let zero = Numeric::new(BigInt::zero(), 1)?;
    let held_values = holds
        .iter()
        .map(|v| {
            if *v == 0 {
                Ok(zero.clone())
            } else {
                Numeric::new(BigInt::from(*v), 6)
            }
        })
        .collect::<Result<Vec<_>>>()?;
    let held = sum(held_values.iter().cloned())?;
    let activity =
        sum(held_values
            .iter()
            .zip(active)
            .map(|(v, a)| if *a { v.clone() } else { zero.clone() }))?;
    let fault =
        sum(held_values
            .iter()
            .zip(confirmed)
            .map(|(v, a)| if *a { v.clone() } else { zero.clone() }))?;
    let running_samples = running.iter().filter(|v| **v).count();
    let running_percent = (running_samples as f64 / running.len() as f64) * 100.0;
    let floor = running_percent < 5.0;
    let mut held_ticks: i128 = holds.iter().sum();
    let mut active_ticks: i128 = holds
        .iter()
        .zip(active)
        .filter(|(_, a)| **a)
        .map(|(t, _)| t)
        .sum();
    let mut fault_ticks: i128 = holds
        .iter()
        .zip(confirmed)
        .filter(|(_, a)| **a)
        .map(|(t, _)| t)
        .sum();
    let unsuppressed = (held_ticks, active_ticks, fault_ticks);
    let (status, reason, source) = if no_proof {
        held_ticks = 0;
        active_ticks = 0;
        fault_ticks = 0;
        (
            "not_assessed",
            Some("source_no_run_proof"),
            json!({"faultHours":null,"coveredHours":"0.0","activeHours":"0.0","faultPercent":null}),
        )
    } else {
        let hour = Numeric::parse("3600.0")?;
        let percentage = if activity.coefficient.is_zero() {
            zero.clone()
        } else {
            Numeric::parse("100.0")?.mul(&fault)?.div(&activity)?
        };
        let source = json!({"faultHours":if floor{zero.text()}else{fault.div(&hour)?.text()},"coveredHours":held.div(&hour)?.text(),"activeHours":activity.div(&hour)?.text(),"faultPercent":if floor{zero.text()}else{percentage.text()}});
        let (status, reason) = if floor {
            fault_ticks = 0;
            ("not_assessed", Some("source_insufficient_running_samples"))
        } else if active_ticks <= 0 {
            ("not_assessed", Some("no_active_time"))
        } else {
            (if fault_ticks > 0 { "fault" } else { "pass" }, None)
        };
        (status, reason, source)
    };
    if let Some(c) = capture {
        *c = json!({"suppression":{"noRunProof":no_proof,"insufficientRunningSamples":floor,"runningSamples":running_samples,"sampleCount":running.len(),"runningSamplePercent":running_percent},"heldTotalsMicroseconds":{"unsuppressedCovered":unsuppressed.0.to_string(),"unsuppressedActive":unsuppressed.1.to_string(),"unsuppressedConfirmed":unsuppressed.2.to_string(),"covered":held_ticks.to_string(),"active":active_ticks.to_string(),"fault":fault_ticks.to_string()}});
    }
    Ok((
        json!({"status":status,"reason":reason,"faultSeconds":clock::exact_ratio(fault_ticks,1_000_000)?,"coveredSeconds":clock::exact_ratio(held_ticks,1_000_000)?,"activeSeconds":clock::exact_ratio(active_ticks,1_000_000)?}),
        source,
    ))
}
