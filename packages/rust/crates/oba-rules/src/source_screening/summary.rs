use super::{config::Config, error::Result, temporal::Evaluation};
use crate::openfdd_profile::numeric::{seconds, Numeric};
use num_bigint::BigInt;
use serde_json::{json, Value};
fn numeric_ticks(ticks: i128) -> Result<Numeric> {
    Ok(Numeric::new(BigInt::from(ticks), 6)?)
}
fn hours(ticks: i128) -> Result<String> {
    Ok(numeric_ticks(ticks)?
        .div(&Numeric::parse("3600.0")?)?
        .text())
}
pub(crate) fn summaries(e: &Evaluation, config: &Config) -> Result<(Value, Value)> {
    if e.raw.is_empty() {
        return Ok((
            json!({"status":"not_assessed","reason":"no_data","activeSeconds":0.0,"coveredSeconds":0.0,"faultSeconds":0.0}),
            Value::Null,
        ));
    }
    let (active, covered, fault) = if e.no_proof {
        (0, 0, 0)
    } else {
        (e.active, e.covered, e.fault)
    };
    let (status, reason) = if e.no_proof {
        ("not_assessed", Some("source_no_run_proof"))
    } else if active == 0 {
        ("not_assessed", Some("no_active_time"))
    } else if fault > 0 {
        ("fault", None)
    } else {
        ("pass", None)
    };
    let summary = json!({"status":status,"reason":reason,"activeSeconds":seconds(active)?,"coveredSeconds":seconds(covered)?,"faultSeconds":seconds(fault)?});
    let mut source = serde_json::Map::new();
    if e.no_proof {
        source.insert("faultHours".into(), Value::Null);
        source.insert("coveredHours".into(), json!("0.0"));
        source.insert("activeHours".into(), json!("0.0"));
        source.insert("faultPercent".into(), Value::Null);
    } else {
        source.insert("faultHours".into(), json!(hours(fault)?));
        source.insert("coveredHours".into(), json!(hours(covered)?));
        let denominator = if config.rule.gated() { active } else { covered };
        if config.rule.gated() {
            source.insert("activeHours".into(), json!(hours(active)?));
        }
        let percent = if denominator == 0 {
            if config.rule.gated() {
                json!("0.0")
            } else {
                Value::Null
            }
        } else {
            json!(Numeric::parse("100.0")?
                .mul(&numeric_ticks(fault)?)?
                .div(&numeric_ticks(denominator)?)?
                .text())
        };
        source.insert("faultPercent".into(), percent);
    }
    Ok((summary, Value::Object(source)))
}
