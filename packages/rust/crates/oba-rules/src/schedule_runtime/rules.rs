use crate::schedule_runtime::{error::Result, ingress::Request, numeric::Numeric, PROFILE};
use serde_json::{json, Value};
mod short;
const HOUR: i64 = 3_600_000_000;
fn get(r: &Request<'_>, role: &str, i: usize) -> Option<f64> {
    r.value["columns"].get(role)?.get(i)?.as_f64()
}
fn occupancy(r: &Request<'_>, i: usize) -> Option<bool> {
    let cell = r.value["columns"].get("occupancy_status")?.get(i)?;
    if cell.is_null() {
        return None;
    }
    let text = cell
        .as_str()
        .map(str::to_owned)
        .unwrap_or_else(|| cell.to_string());
    let s = text.trim_matches(' ');
    let label = s.to_ascii_lowercase();
    if [
        "unoccupied",
        "unocc",
        "off",
        "false",
        "night",
        "standby",
        "setback",
        "no",
    ]
    .contains(&label.as_str())
    {
        return Some(true);
    }
    let n = crate::schedule_runtime::float_text::parse(s);
    Some(n.is_some_and(|n| n <= 0.05))
}
const STATUSES: [&str; 5] = [
    "supply_fan_operating_status",
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "chiller_operating_status",
    "compressor_operating_status",
];
fn proof(r: &Request<'_>, i: usize) -> Option<bool> {
    for role in STATUSES {
        if let Some(v) = get(r, role, i) {
            return Some(v > 0.05);
        }
    }
    let roles = if r.rule == "SCHED-247" {
        vec![
            ("chiller_electric_current", 0.05),
            ("cooling_tower_fan_command", 0.5),
            ("supply_fan_command", 0.05),
            ("chilled_water_pump_command", 0.5),
        ]
    } else {
        vec![
            ("supply_fan_command", 0.05),
            ("chilled_water_pump_command", 0.5),
            ("condenser_water_pump_command", 0.5),
            ("cooling_tower_fan_command", 0.5),
        ]
    };
    for (role, threshold) in roles {
        if let Some(v) = get(r, role, i) {
            return Some(v > threshold);
        }
    }
    None
}
fn decimal(n: &Numeric) -> Value {
    serde_json::from_str(&n.text()).unwrap()
}
fn duration(t: i64) -> Numeric {
    Numeric::parse(&duration_text(t)).unwrap()
}
fn duration_text(t: i64) -> String {
    format!("{}.{:06}", t / 1_000_000, t % 1_000_000)
}
fn duration_value(t: i64) -> Value {
    // Trace values need the exact six-place JSON lexeme, without a BigInt round trip.
    serde_json::from_str(&duration_text(t)).unwrap()
}
fn hours(t: i64) -> Value {
    decimal(&duration(t).div(&Numeric::parse("3600.0").unwrap()).unwrap())
}
fn pct(f: i64, c: i64) -> Value {
    if c == 0 {
        return Value::Null;
    }
    decimal(
        &Numeric::parse("100.0")
            .unwrap()
            .mul(&duration(f))
            .unwrap()
            .div(&duration(c))
            .unwrap(),
    )
}
fn physical(r: &Request<'_>) -> Vec<i64> {
    (0..r.times.len())
        .map(|i| {
            r.times.get(i + 1).map_or(0, |t| {
                let d = t - r.times[i];
                if d > 0 && d <= HOUR {
                    d
                } else {
                    0
                }
            })
        })
        .collect()
}
fn response(
    r: &Request<'_>,
    summary: Value,
    raw: Vec<bool>,
    confirmed: Vec<bool>,
    held: &[i64],
    counted: &[i64],
) -> Value {
    json!({"profile":PROFILE,"ruleId":r.rule,"equipmentId":r.value["equipment"]["id"],"summary":summary,"trace":{"timestampUtc":r.value["timestampsUtc"],"raw":raw,"confirmed":confirmed,"heldSeconds":held.iter().map(|t|duration_value(*t)).collect::<Vec<_>>(),"countedSeconds":counted.iter().map(|t|duration_value(*t)).collect::<Vec<_>>()}})
}
pub fn evaluate(r: &Request<'_>) -> Result<Value> {
    if r.rule == "SHORT-CYCLE" {
        return short::evaluate(r);
    }
    let n = r.times.len();
    let held = physical(r);
    let mut counted = held.clone();
    let mut raw = vec![false; n];
    let mut summary = json!({});
    let mut assessed = true;
    if r.rule == "SCHED-247" {
        let bits: Vec<_> = (0..n).map(|i| proof(r, i)).collect();
        for i in 0..n {
            if bits[i].is_none() {
                counted[i] = 0;
            }
        }
        let on: i64 = (0..n)
            .filter(|i| bits[*i] == Some(true))
            .map(|i| counted[i])
            .sum();
        let off: i64 = (0..n)
            .filter(|i| bits[*i] == Some(false))
            .map(|i| counted[i])
            .sum();
        let w = r.times[n - 1] - r.times[0];
        let state = if on + off == 0 {
            "no_proof"
        } else if i128::from(on + off) * 10 < i128::from(w.max(86_400_000_000)) * 9 {
            "insufficient_proof"
        } else {
            "assessed"
        };
        assessed = state == "assessed";
        let p = Numeric::parse(&pct(on, on + off).to_string()).ok();
        let qualifies = assessed
            && p.is_some_and(|p| {
                p.sub(&Numeric::parse(&r.params["always_on_pct"].to_string()).unwrap())
                    .unwrap()
                    .coefficient()
                    >= &num_bigint::BigInt::from(0)
            });
        for i in 0..n {
            raw[i] = qualifies && bits[i] == Some(true);
        }
        summary = json!({"window_hours":hours(w),"proven_on_hours":hours(on),"proven_off_hours":hours(off),"unknown_hours":hours((w-on-off).max(0)),"assessment":state});
    } else {
        for i in 0..n {
            let u = occupancy(r, i);
            if r.rule == "SCHED-1" {
                raw[i] = u == Some(true)
                    && get(r, "supply_fan_operating_status", i).is_some_and(|v| v > 0.05)
                    && get(r, "zone_air_temperature", i).is_none_or(|t| {
                        t >= r.params["comfort_low"] && t <= r.params["comfort_high"]
                    });
            } else {
                let p = proof(r, i);
                let z = get(r, "zone_satisfied_fraction", i);
                let known = u.is_some() && p.is_some() && z.is_some();
                if !known {
                    counted[i] = 0;
                }
                raw[i] = known
                    && u == Some(true)
                    && p == Some(true)
                    && z.unwrap()
                        >= Numeric::parse("100.0")
                            .unwrap()
                            .mul(
                                &Numeric::parse(&r.params["zone_sat_fraction"].to_string())
                                    .unwrap(),
                            )
                            .unwrap()
                            .sub(&Numeric::parse("1e-9").unwrap())
                            .unwrap()
                            .to_f64()
                            .unwrap();
            }
        }
    }
    let threshold = (r.params["confirm_seconds"] / 60.0) * 60.0;
    let threshold = Numeric::parse(&threshold.to_string()).unwrap();
    let mut elapsed = 0i64;
    let mut confirmed = vec![false; n];
    for i in 0..n {
        if i == 0 || raw[i] != raw[i - 1] || r.times[i] - r.times[i - 1] > HOUR {
            elapsed = 0;
        }
        elapsed += if r.rule == "SCHED-247" {
            counted[i]
        } else {
            held[i]
        };
        confirmed[i] = raw[i] && threshold.reached(i128::from(elapsed));
    }
    let c: i64 = counted.iter().sum();
    let f: i64 = counted
        .iter()
        .zip(&confirmed)
        .filter(|(_, b)| **b)
        .map(|(t, _)| *t)
        .sum();
    summary["fault_hours"] = if assessed { hours(f) } else { Value::Null };
    summary["covered_hours"] = hours(c);
    summary["fault_pct"] = if assessed { pct(f, c) } else { Value::Null };
    Ok(response(r, summary, raw, confirmed, &held, &counted))
}

#[cfg(test)]
mod duration_wire_tests {
    use super::*;

    #[test]
    fn microsecond_trace_numbers_keep_exact_six_place_lexemes() {
        for (tick, expected) in [
            (0, "0.000000"),
            (1, "0.000001"),
            (999_999, "0.999999"),
            (1_000_000, "1.000000"),
            (300_000_001, "300.000001"),
            (3_600_000_000, "3600.000000"),
        ] {
            assert_eq!(duration_value(tick).to_string(), expected);
            assert_eq!(decimal(&duration(tick)).to_string(), expected);
        }
    }
}
