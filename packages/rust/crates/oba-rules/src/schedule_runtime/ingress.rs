use crate::schedule_runtime::{
    error::{Error, Result},
    PROFILE,
};
use chrono::{NaiveDate, Timelike};
use serde_json::{Map, Value};
use std::collections::BTreeMap;
pub struct Request<'a> {
    pub value: &'a Value,
    pub rule: &'a str,
    pub times: Vec<i64>,
    pub params: BTreeMap<String, f64>,
}
pub fn pointer(s: &str) -> String {
    s.replace('~', "~0").replace('/', "~1")
}
fn object<'a>(v: &'a Value, k: &str, p: &str) -> Result<&'a Map<String, Value>> {
    v.as_object().ok_or_else(|| {
        Error::at(
            k,
            p,
            match p {
                "" => "Request must be an object.",
                "/equipment" => "equipment must be an object.",
                "/columns" => "columns must be an object.",
                _ => "params must be an object.",
            },
        )
    })
}
fn closed(m: &Map<String, Value>, keys: &[&str], kind: &str, path: &str) -> Result<()> {
    for key in m.keys() {
        if !keys.contains(&key.as_str()) {
            return Err(Error::at(
                kind,
                &format!("{path}/{}", pointer(key)),
                "Unknown request member.",
            ));
        }
    }
    for key in keys {
        if !m.contains_key(*key) {
            return Err(Error::at(
                kind,
                &format!("{path}/{key}"),
                "Required request member is missing.",
            ));
        }
    }
    Ok(())
}
fn control_number(v: &Value) -> Option<f64> {
    if !v.is_number() {
        return None;
    }
    v.as_f64().filter(|n| n.is_finite())
}
fn finite(v: &Value) -> Option<f64> {
    if !v.is_number() {
        return None;
    }
    v.as_f64().filter(|n| n.is_finite()).filter(|n| {
        *n != 0.0
            || !v
                .to_string()
                .split(['e', 'E'])
                .next()
                .unwrap()
                .bytes()
                .any(|b| (b'1'..=b'9').contains(&b))
    })
}
fn timestamp(s: &str) -> Option<i64> {
    let b = s.as_bytes();
    if b.len() < 20
        || b[4] != b'-'
        || b[7] != b'-'
        || b[10] != b'T'
        || b[13] != b':'
        || b[16] != b':'
        || *b.last()? != b'Z'
    {
        return None;
    }
    for (i, x) in b[..19].iter().enumerate() {
        if ![4, 7, 10, 13, 16].contains(&i) && !x.is_ascii_digit() {
            return None;
        }
    }
    let year: i32 = s[..4].parse().ok()?;
    if !(1..=9999).contains(&year) {
        return None;
    }
    let date = NaiveDate::from_ymd_opt(year, s[5..7].parse().ok()?, s[8..10].parse().ok()?)?;
    let mut us = 0;
    if b.len() > 20 {
        if b[19] != b'.' {
            return None;
        }
        let f = &s[20..s.len() - 1];
        if f.is_empty() || !f.bytes().all(|c| c.is_ascii_digit()) {
            return None;
        }
        for (i, c) in f.bytes().enumerate() {
            if i < 6 {
                us = us * 10 + (c - b'0') as u32;
            } else if c != b'0' {
                return None;
            }
        }
        for _ in f.len()..6 {
            us *= 10;
        }
    }
    let dt = date.and_hms_micro_opt(
        s[11..13].parse().ok()?,
        s[14..16].parse().ok()?,
        s[17..19].parse().ok()?,
        us,
    )?;
    Some(dt.and_utc().timestamp() * 1_000_000 + i64::from(dt.nanosecond() / 1000))
}
fn metadata(rule: &str) -> Value {
    serde_json::from_str(match rule {
        "SCHED-1" => include_str!("data/sched-1.json"),
        "SCHED-247" => include_str!("data/sched-247.json"),
        "SCHED-MOTOR-OFFHRS" => include_str!("data/sched-motor-offhrs.json"),
        _ => include_str!("data/short-cycle.json"),
    })
    .unwrap()
}
pub fn validate(v: &Value) -> Result<Request<'_>> {
    let m = object(v, "request_shape", "")?;
    closed(
        m,
        &[
            "profile",
            "ruleId",
            "equipment",
            "timestampsUtc",
            "columns",
            "params",
            "pollSeconds",
        ],
        "request_shape",
        "",
    )?;
    if v["profile"] != PROFILE {
        return Err(Error::at(
            "request_shape",
            "/profile",
            "Unknown source profile.",
        ));
    }
    let rule = v["ruleId"]
        .as_str()
        .filter(|s| ["SCHED-1", "SCHED-247", "SCHED-MOTOR-OFFHRS", "SHORT-CYCLE"].contains(s))
        .ok_or_else(|| Error::at("request_shape", "/ruleId", "Unknown rule identifier."))?;
    let meta = metadata(rule);
    let eq = object(&v["equipment"], "binding", "/equipment")?;
    for key in eq.keys() {
        if !["id", "kind", "siteId", "bindingWitness"].contains(&key.as_str()) {
            return Err(Error::at(
                "request_shape",
                &format!("/equipment/{}", pointer(key)),
                "Unknown request member.",
            ));
        }
    }
    for (k, msg) in [
        ("id", "A nonempty equipment identifier is required."),
        (
            "kind",
            "Equipment kind is outside this rule registry scope.",
        ),
        ("siteId", "A nonempty site identifier is required."),
        ("bindingWitness", "A nonempty binding witness is required."),
    ] {
        if eq
            .get(k)
            .and_then(Value::as_str)
            .is_none_or(|s| s.is_empty())
            || k == "kind"
                && !meta["registryEquipmentKinds"]
                    .as_array()
                    .unwrap()
                    .contains(&eq[k])
        {
            return Err(Error::at("binding", &format!("/equipment/{k}"), msg));
        }
    }
    let ts = v["timestampsUtc"].as_array().ok_or_else(|| {
        Error::at(
            "timestamp",
            "/timestampsUtc",
            "timestampsUtc must be an array.",
        )
    })?;
    if ts.is_empty() {
        return Err(Error::at(
            "timestamp",
            "/timestampsUtc",
            "At least one UTC timestamp is required.",
        ));
    }
    let mut times = vec![];
    for (i, t) in ts.iter().enumerate() {
        let p = format!("/timestampsUtc/{i}");
        let tick = t.as_str().and_then(timestamp).ok_or_else(|| {
            Error::at(
                "timestamp",
                &p,
                "Timestamp must be a valid UTC Z instant exactly representable in microseconds.",
            )
        })?;
        if times.last().is_some_and(|old| *old >= tick) {
            return Err(Error::at(
                "timestamp",
                &p,
                "Timestamps must strictly increase within one equipment request.",
            ));
        }
        times.push(tick);
    }
    let columns = object(&v["columns"], "column_shape", "/columns")?;
    for (role, col) in columns {
        let p = format!("/columns/{}", pointer(role));
        if !meta["declaredRoles"]
            .as_array()
            .unwrap()
            .contains(&Value::String(role.clone()))
            && !meta["actualSqlRoles"]
                .as_array()
                .unwrap()
                .contains(&Value::String(role.clone()))
        {
            return Err(Error::at(
                "column_shape",
                &p,
                "Unknown column for this rule profile.",
            ));
        }
        let a = col
            .as_array()
            .ok_or_else(|| Error::at("column_shape", &p, "Column must be an array."))?;
        if a.len() != times.len() {
            return Err(Error::at(
                "column_shape",
                &p,
                "Column length must equal timestamp count.",
            ));
        }
        for (i, c) in a.iter().enumerate() {
            if c.is_null() || finite(c).is_some() || (role == "occupancy_status" && c.is_string()) {
                continue;
            }
            return Err(Error::at(
                "value",
                &format!("{p}/{i}"),
                if role == "occupancy_status" && !c.is_number() {
                    "Occupancy cells must be numbers, strings, or null."
                } else {
                    "Numeric role cells must be finite float8 numbers or null."
                },
            ));
        }
    }
    let provided = object(&v["params"], "parameter", "/params")?;
    let specs = meta["registryParameters"].as_object().unwrap();
    let mut params = BTreeMap::new();
    for (k, val) in provided {
        let p = format!("/params/{}", pointer(k));
        let s = specs.get(k).ok_or_else(|| {
            Error::at("parameter", &p, "Unknown parameter for this rule profile.")
        })?;
        let x = control_number(val).ok_or_else(|| {
            Error::at(
                "parameter",
                &p,
                "Parameter must be a finite number within its inclusive registry range.",
            )
        })?;
        if x < s["min"].as_f64().unwrap() || x > s["max"].as_f64().unwrap() {
            return Err(Error::at(
                "parameter",
                &p,
                "Parameter must be a finite number within its inclusive registry range.",
            ));
        }
        params.insert(k.clone(), x);
    }
    for (k, s) in specs {
        params
            .entry(k.clone())
            .or_insert(s["default"].as_f64().unwrap());
    }
    if !control_number(&v["pollSeconds"]).is_some_and(|x| x >= 1.0) {
        return Err(Error::at(
            "value",
            "/pollSeconds",
            "pollSeconds must be a finite number at least 1.",
        ));
    }
    Ok(Request {
        value: v,
        rule,
        times,
        params,
    })
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn clocks() {
        assert_eq!(
            timestamp("2024-01-01T00:00:00.123456000Z"),
            timestamp("2024-01-01T00:00:00.123456Z")
        );
        assert!(timestamp("2024-01-01T00:00:00.1234561Z").is_none());
        assert!(timestamp("2024-02-30T00:00:00Z").is_none());
    }
}
