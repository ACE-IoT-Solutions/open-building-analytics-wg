use super::duration::ExactSeconds;
use super::{
    admission::Request,
    float, numeric,
    output::{Output, Summary, TimelineRow},
    Error,
};
use numeric::Decimal;
#[cfg(test)]
use serde_json::json;
use serde_json::Value;
use std::collections::BTreeMap;

/// Complete batch evaluation. This educational screening candidate has no commissioned-control claim.
#[cfg(test)]
pub(super) fn evaluate_request(value: &Value) -> Result<Value, Error> {
    evaluate_admitted(Request::admit(value)?)
}
pub(super) fn evaluate_admitted(request: Request) -> Result<Value, Error> {
    Ok(
        serde_json::to_value(evaluate_serializable(request)?)
            .expect("typed output is serializable"),
    )
}
pub(super) fn evaluate_serializable(request: Request) -> Result<Output, Error> {
    let mut groups: BTreeMap<&str, Vec<usize>> = BTreeMap::new();
    for (i, row) in request.rows.iter().enumerate() {
        groups.entry(&row.equipment).or_default().push(i);
    }
    let mut timeline = vec![None; request.rows.len()];
    let mut summaries = Vec::new();
    let gate = request.controls["require_run_proof"] >= 0.5;
    for (equipment, mut indices) in groups {
        indices.sort_by_key(|i| request.rows[*i].clock);
        let has_proof = indices.iter().any(|i| request.rows[*i].values[0].is_some());
        let has_fan = indices
            .iter()
            .any(|i| request.rows[*i].values[1].is_some() || request.rows[*i].values[2].is_some());
        let skip = (gate && !has_proof) || (request.reset && !has_fan);
        let mut previous = None;
        let mut previous_gap = false;
        let mut streak = 0i128;
        let mut covered = Decimal::parse("0.0");
        let mut active = Decimal::parse("0.0");
        let mut fault = Decimal::parse("0.0");
        for (position, &index) in indices.iter().enumerate() {
            let row = &request.rows[index];
            let v = &row.values;
            let fan = v[1].or(v[2]).map(|x| x > 0.05);
            let proof = !gate || v[0].is_some_and(|x| x > 0.05);
            let proof_active = proof && (!request.reset || fan.is_some());
            let raw = proof
                && if request.reset {
                    fan == Some(true)
                        && match (v[3], v[4]) {
                            (Some(sat), Some(oa)) => {
                                let difference =
                                    float::subtract(oa, request.controls["reset_oat_ref"])?;
                                let adjustment = float::multiply(request.slope, difference)?;
                                let expected =
                                    float::add(request.controls["reset_sat_at_ref"], adjustment)?;
                                let residual = float::subtract(sat, expected)?;
                                residual.abs() > request.controls["reset_err"]
                            }
                            _ => false,
                        }
                } else {
                    fan != Some(false)
                        && v[5].is_some_and(|x| x > request.controls["duct_hi"])
                        && v[6].is_some_and(|x| x <= request.controls["request_lo"])
                };
            let dt = indices
                .get(position + 1)
                .map(|next| request.rows[*next].clock - row.clock);
            let gap = dt.is_some_and(|us| us > 3_600_000_000);
            let held = dt.filter(|us| *us > 0 && !gap).unwrap_or(0);
            let held_numeric = Decimal::micros(held, if held > 0 { 6 } else { 1 });
            if previous != Some(raw) || previous_gap {
                streak = 0;
            }
            streak += held;
            let confirmed = raw && request.confirm.le_micros(streak);
            covered.add(&held_numeric);
            active.add(&if proof_active {
                held_numeric.clone()
            } else {
                Decimal::parse("0.0")
            });
            fault.add(&if confirmed {
                held_numeric
            } else {
                Decimal::parse("0.0")
            });
            timeline[index] = Some(TimelineRow {
                equipment_id: row.equipment.clone(),
                timestamp_utc: row.timestamp.clone(),
                raw_fault: u8::from(raw),
                proof_active: u8::from(proof_active),
                held_seconds: ExactSeconds(held),
                gap_after: u8::from(gap),
                streak_elapsed: ExactSeconds(streak),
                confirmed: u8::from(confirmed),
            });
            previous = Some(raw);
            previous_gap = gap;
        }
        if skip {
            summaries.push(Summary {
                equipment_id: equipment.to_owned(),
                fault_hours: None,
                covered_hours: "0.0".to_owned(),
                active_hours: Some("0.0".to_owned()),
                fault_pct: None,
            });
        } else {
            let denominator = Decimal::parse("3600.0");
            let pct = if active.units == 0.into() {
                "0.0".to_owned()
            } else {
                Decimal::parse("100.0").mul(&fault).div(&active).text()
            };
            summaries.push(Summary {
                equipment_id: equipment.to_owned(),
                fault_hours: Some(fault.div(&denominator).text()),
                covered_hours: covered.div(&denominator).text(),
                active_hours: Some(active.div(&denominator).text()),
                fault_pct: Some(pct),
            });
        }
    }
    Ok(Output {
        timeline,
        source_summary: summaries,
    })
}
#[cfg(test)]
pub(super) fn response(value: &Value) -> Value {
    evaluate_request(value).unwrap_or_else(|error| match error.sqlstate {
        Some(sqlstate) => {
            json!({"error":{"code":error.code,"path":error.path,"sqlstate":sqlstate}})
        }
        None => json!({"error":{"code":error.code,"path":error.path}}),
    })
}
