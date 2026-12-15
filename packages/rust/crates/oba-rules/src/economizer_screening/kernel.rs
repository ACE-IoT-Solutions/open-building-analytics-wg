use super::{
    clock,
    config::Params,
    error::{Error, Result},
    frame::{Frame, Weather, DB, DP},
    numeric::{self, Numeric},
};
use num_bigint::BigInt;
use serde_json::{json, Value};
const FAN_S: &str = "supply_fan_operating_status";
const FAN_C: &str = "supply_fan_command";
const OP: &str = "operating_status";
const DAMPER: &str = "outdoor_air_intake_damper_position_command";
const OAT: &str = "outdoor_air_intake_temperature";
fn safe(x: f64) -> Result<f64> {
    if x.is_finite() {
        Ok(x)
    } else {
        Err(Error::new(
            "source_execution_error",
            "SQLSTATE22003: float8 overflow",
        ))
    }
}
fn sub(a: f64, b: f64) -> Result<f64> {
    safe(a - b)
}
fn test(id: usize, f: &Frame, w: &Weather, p: &Params, i: usize) -> Result<bool> {
    let get = |r| f.at(r, i);
    let val = |r| p.get(r);
    let damper = get(DAMPER);
    Ok(match id {
        1 => {
            damper.is_some_and(|x| x < val("econ1_damper_max"))
                && get(OAT).is_some_and(|x| x > val("econ1_oat_min"))
        }
        2 => {
            get(OAT).is_some_and(|x| x > val("econ2_oat_hi"))
                && damper.is_some_and(|x| x > val("econ2_damper"))
        }
        3 => {
            let db = get(DB).or_else(|| w.at(DB, f.ticks[i]));
            let dp = get(DP).or_else(|| w.at(DP, f.ticks[i]));
            db.is_some_and(|x| x >= val("econ3_db_min") && x < val("econ3_db_max"))
                && dp.is_some_and(|x| x < val("econ3_dp_max"))
                && get("cooling_valve_position_command").is_some_and(|x| x > val("clg_open_min"))
                && damper.is_some_and(|x| x < val("econ3_damper_hi"))
        }
        4 => {
            let minimum = get("outdoor_air_intake_minimum");
            let threshold = match minimum {
                None => Some(val("oa_min_pct")),
                Some(x) if !(0.0..=100.0).contains(&x) => Some(val("oa_min_pct")),
                Some(0.0) => None,
                Some(x) => Some(sub(x, val("oa_min_margin_pct"))?.max(0.0)),
            };
            match (
                get("mixed_air_temperature"),
                get("return_air_temperature"),
                get(OAT),
            ) {
                (Some(m), Some(r), Some(o)) => {
                    let separation = sub(r, o)?.abs();
                    if separation > val("oat_rat_delta_min") {
                        let numerator = sub(m, r)?;
                        let denominator = sub(o, r)?;
                        let quotient = safe(numerator / denominator)?;
                        if quotient == 0.0 && numerator != 0.0 {
                            return Err(Error::new(
                                "source_execution_error",
                                "SQLSTATE22003: float8 underflow",
                            ));
                        }
                        let ratio = safe(quotient * 100.0)?;
                        threshold.is_some_and(|t| ratio < t)
                    } else {
                        false
                    }
                }
                _ => false,
            }
        }
        5 => match (
            get("preheat_heating_coil_outlet_air_temperature"),
            get("discharge_air_temperature_setpoint"),
            get(OAT),
        ) {
            (Some(pre), Some(sp), Some(o))
                if get("heating_valve_position_command").unwrap_or(0.0) > val("htg_open_min") =>
            {
                if o > sp {
                    sub(pre, o)? > val("preheat_over")
                } else if o < sp {
                    sub(pre, sp)? > val("preheat_over")
                } else {
                    false
                }
            }
            _ => false,
        },
        _ => {
            get(DB)
                .or_else(|| w.at(DB, f.ticks[i]))
                .is_some_and(|x| x < val("econ6_oat_max"))
                && damper.is_some_and(|x| x > val("econ6_damper_max"))
        }
    })
}
fn amount(ticks: i128) -> Result<Numeric> {
    Numeric::new(BigInt::from(ticks), 6)
}
pub fn run(id: usize, f: &Frame, w: &Weather, p: &Params) -> Result<Value> {
    let n = f.ticks.len();
    let mut raw = Vec::with_capacity(n);
    let mut active = Vec::with_capacity(n);
    let mut consecutive = 0usize;
    let mut proof_seen = false;
    let mut fan_seen = false;
    for i in 0..n {
        let proof = f.at(OP, i);
        let fan = f.at(FAN_S, i).or_else(|| f.at(FAN_C, i));
        proof_seen |= proof.is_some();
        fan_seen |= fan.is_some();
        consecutive = if fan.is_some_and(|x| x > 0.05) {
            consecutive + 1
        } else {
            0
        };
        let proof_ok = !p.proof || proof.unwrap_or(0.0) > 0.05;
        active.push(proof_ok && (id == 2 || fan.is_some()));
        let gates =
            proof_ok && (id == 2 || (fan.is_some_and(|x| x > 0.05) && consecutive >= p.startup));
        raw.push(if gates { test(id, f, w, p, i)? } else { false });
    }
    let no_proof = (p.proof && !proof_seen) || (id != 2 && !fan_seen);
    let mut held = Vec::with_capacity(n);
    let mut gaps = Vec::with_capacity(n);
    for i in 0..n {
        let d = f.ticks.get(i + 1).map_or(0, |t| t - f.ticks[i]);
        gaps.push(d > clock::HOUR);
        held.push(if d <= clock::HOUR { d } else { 0 });
    }
    let mut confirmed = Vec::with_capacity(n);
    let mut elapsed = 0;
    let (mut fault, mut covered, mut active_time) = (0, 0, 0);
    for i in 0..n {
        if i == 0 || raw[i] != raw[i - 1] || gaps[i - 1] {
            elapsed = 0;
        }
        elapsed += held[i];
        let yes = raw[i] && p.timer.reached(elapsed);
        confirmed.push(yes);
        if !no_proof {
            covered += held[i];
            if yes {
                fault += held[i];
            }
            if active[i] {
                active_time += held[i];
            }
        }
    }
    let (status, reason) = if n == 0 {
        ("not_assessed", Some("no_data"))
    } else if no_proof {
        ("not_assessed", Some("source_no_run_proof"))
    } else if active_time <= 0 {
        ("not_assessed", Some("no_active_time"))
    } else if fault > 0 {
        ("fault", None)
    } else {
        ("pass", None)
    };
    let source = if n == 0 {
        Value::Null
    } else if no_proof {
        json!({"faultHours":null,"coveredHours":"0.0","activeHours":"0.0","faultPercent":null})
    } else {
        let f = amount(fault)?;
        let c = amount(covered)?;
        let a = amount(active_time)?;
        let divisor = Numeric::parse("3600.0")?;
        let pct = if active_time == 0 {
            "0.0".into()
        } else {
            Numeric::parse("100.0")?.mul(&f)?.div(&a)?.text()
        };
        json!({"faultHours":f.div(&divisor)?.text(),"coveredHours":c.div(&divisor)?.text(),"activeHours":a.div(&divisor)?.text(),"faultPercent":pct})
    };
    Ok(
        json!({"profileId":"openfdd-economizer-postgres-16b34032-v1","raw":raw,"confirmed":confirmed,
        "summary":{"status":status,"reason":reason,"faultSeconds":numeric::seconds(fault)?,"coveredSeconds":numeric::seconds(covered)?,"activeSeconds":numeric::seconds(active_time)?},"sourceSummary":source}),
    )
}
