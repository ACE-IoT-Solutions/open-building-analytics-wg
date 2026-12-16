use super::{
    clock,
    numeric::{rendered_float, Decimal},
};
use serde_json::{Map, Value};
use std::collections::{BTreeMap, HashSet};

pub const PROFILE: &str = "openfdd-reset-trim-pg17.12-fixed-v1";
pub const ROLES: [&str; 10] = [
    "operating_status",
    "supply_fan_operating_status",
    "supply_fan_command",
    "discharge_air_temperature_setpoint",
    "outdoor_air_intake_temperature",
    "discharge_air_static_pressure",
    "discharge_air_static_pressure_reset_request_count",
    "discharge_air_temperature",
    "weather_service_air_temperature",
    "discharge_air_static_pressure_setpoint",
];
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Error {
    pub code: &'static str,
    pub path: String,
    pub sqlstate: Option<&'static str>,
}
pub fn fail(code: &'static str, path: &str) -> Error {
    Error {
        code,
        path: path.to_owned(),
        sqlstate: None,
    }
}
pub fn pointer(s: &str) -> String {
    s.replace('~', "~0").replace('/', "~1")
}
fn exact<'a>(v: &'a Value, names: &[&str], path: &str) -> Result<&'a Map<String, Value>, Error> {
    let map = v.as_object().ok_or_else(|| fail("shape", path))?;
    for key in names {
        if !map.contains_key(*key) {
            return Err(fail("shape", path));
        }
    }
    for key in map.keys() {
        if !names.contains(&key.as_str()) {
            return Err(fail("shape", path));
        }
    }
    Ok(map)
}
fn number(v: &Value) -> Option<f64> {
    v.as_number()?.as_f64().filter(|x| x.is_finite())
}
pub struct Row {
    pub equipment: String,
    pub timestamp: String,
    pub clock: i128,
    pub values: [Option<f64>; 10],
}
pub struct Request {
    pub reset: bool,
    pub controls: BTreeMap<String, f64>,
    pub confirm: Decimal,
    pub slope: f64,
    pub rows: Vec<Row>,
}
impl Request {
    #[cfg(test)]
    pub fn admit(v: &Value) -> Result<Self, Error> {
        let order = super::ingress::Order {
            parameters: v["parameters"]
                .as_object()
                .map(|m| m.keys().cloned().collect())
                .unwrap_or_default(),
            roles: v["history"]
                .as_array()
                .map(|rows| {
                    rows.iter()
                        .map(|r| {
                            r["values"]
                                .as_object()
                                .map(|m| m.keys().cloned().collect())
                                .unwrap_or_default()
                        })
                        .collect()
                })
                .unwrap_or_default(),
        };
        Self::admit_ordered(v, &order)
    }
    pub fn admit_ordered(v: &Value, order: &super::ingress::Order) -> Result<Self, Error> {
        let top = exact(
            v,
            &[
                "profile_id",
                "rule_id",
                "poll_seconds",
                "parameters",
                "history",
            ],
            "",
        )?;
        if top["profile_id"].as_str() != Some(PROFILE) {
            return Err(fail("profile", "/profile_id"));
        }
        let reset = match top["rule_id"].as_str() {
            Some("RESET-1") => true,
            Some("TRIM-1") => false,
            _ => return Err(fail("rule", "/rule_id")),
        };
        if number(&top["poll_seconds"]).is_none_or(|x| x < 1.0) {
            return Err(fail("poll", "/poll_seconds"));
        }
        let mut overrides = top["parameters"]
            .as_object()
            .ok_or_else(|| fail("shape", "/parameters"))?
            .clone();
        let mut parameter_keys = order.parameters.clone();
        if let Some(old) = overrides.remove("require_operational_gate") {
            parameter_keys.retain(|key| key != "require_operational_gate");
            if !overrides.contains_key("require_run_proof") {
                parameter_keys.push("require_run_proof".into());
            }
            overrides.entry("require_run_proof").or_insert(old);
        }
        for key in ["minimum_active_coverage_pct", "startup_delay_min"] {
            if overrides.contains_key(key) {
                return Err(fail("retired_parameter", &format!("/parameters/{key}")));
            }
        }
        let specs: &[(&str, f64, f64, f64)] = if reset {
            &[
                ("confirm_min", 15.0, 0.0, 60.0),
                ("require_run_proof", 1.0, 0.0, 1.0),
                ("reset_err", 1.666667, 0.277778, 5.555556),
                ("reset_oat_ref", 18.333333, 10.0, 26.666667),
                ("reset_sat_at_ref", 11.111111, 7.222222, 18.333333),
                ("reset_slope", 25.0, 5.0, 100.0),
            ]
        } else {
            &[
                ("confirm_min", 30.0, 0.0, 60.0),
                ("duct_hi", 335.934, 124.42, 746.52),
                ("request_lo", 1.0, 0.0, 10.0),
                ("require_run_proof", 1.0, 0.0, 1.0),
            ]
        };
        let mut controls: BTreeMap<_, _> = specs
            .iter()
            .map(|(k, d, _, _)| (k.to_string(), *d))
            .collect();
        for key in parameter_keys {
            let value = &overrides[&key];
            let path = format!("/parameters/{}", pointer(&key));
            let (_, _, min, max) = specs
                .iter()
                .find(|(k, _, _, _)| *k == key)
                .ok_or_else(|| fail("unknown_parameter", &path))?;
            let n = number(value).ok_or_else(|| fail("parameter_number", &path))?;
            if n < *min || n > *max {
                return Err(fail("parameter_range", &path));
            }
            controls.insert(key, n);
        }
        let confirm = Decimal::parse(&rendered_float(controls["confirm_min"] * 60.0));
        let slope = if reset {
            Decimal::parse(&rendered_float(controls["reset_slope"]))
                .div(&Decimal::parse("100.0"))
                .text()
                .parse()
                .unwrap()
        } else {
            0.0
        };
        let history = top["history"]
            .as_array()
            .ok_or_else(|| fail("shape", "/history"))?;
        let mut rows = Vec::new();
        for (i, row) in history.iter().enumerate() {
            let path = format!("/history/{i}");
            let row = exact(row, &["equipment_id", "timestamp_utc", "values"], &path)?;
            let equipment = row["equipment_id"]
                .as_str()
                .filter(|x| !x.is_empty())
                .ok_or_else(|| fail("equipment", &format!("{path}/equipment_id")))?;
            let timestamp = row["timestamp_utc"]
                .as_str()
                .ok_or_else(|| fail("timestamp", &format!("{path}/timestamp_utc")))?;
            let clock = clock::parse(timestamp)
                .ok_or_else(|| fail("timestamp", &format!("{path}/timestamp_utc")))?;
            let source = row["values"]
                .as_object()
                .ok_or_else(|| fail("shape", &format!("{path}/values")))?;
            let mut values = [None; 10];
            for key in &order.roles[i] {
                let value = &source[key];
                let vp = || format!("{path}/values/{}", pointer(key));
                let role = ROLES
                    .iter()
                    .position(|r| r == key)
                    .ok_or_else(|| fail("unknown_role", &vp()))?;
                if !value.is_null() {
                    let n = number(value).ok_or_else(|| fail("role_number", &vp()))?;
                    if role == 6 && n < 0.0 {
                        return Err(fail("request_count", &vp()));
                    }
                    values[role] = Some(n);
                }
            }
            rows.push(Row {
                equipment: equipment.to_owned(),
                timestamp: timestamp.to_owned(),
                clock,
                values,
            });
        }
        let mut seen = HashSet::new();
        for (i, row) in rows.iter().enumerate() {
            if !seen.insert((&row.equipment, row.clock)) {
                return Err(fail(
                    "duplicate_timestamp",
                    &format!("/history/{i}/timestamp_utc"),
                ));
            }
        }
        Ok(Self {
            reset,
            controls,
            confirm,
            slope,
            rows,
        })
    }
}
