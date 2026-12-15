use super::{
    clock,
    config::{err, escape, Binding},
    error::Result,
};
use serde_json::Value;
use std::collections::BTreeMap;
pub const DB: &str = "weather_service_air_temperature";
pub const DP: &str = "weather_service_air_dew_point_temperature";
pub struct Frame {
    pub ticks: Vec<i128>,
    pub columns: BTreeMap<String, Vec<Option<f64>>>,
}
impl Frame {
    pub fn at(&self, role: &str, i: usize) -> Option<f64> {
        self.columns.get(role).and_then(|v| v[i])
    }
}
pub fn decode(v: &Value, binding: Option<&Binding>) -> Result<Frame> {
    let prefix = if binding.is_some() { "" } else { "/weather" };
    let bad = || {
        err(
            "invalid_input",
            if prefix.is_empty() { "/input" } else { prefix },
        )
    };
    let obj = v.as_object().ok_or_else(bad)?;
    let times = obj
        .get("timestamps")
        .and_then(Value::as_array)
        .ok_or_else(bad)?;
    let columns = obj
        .get("columns")
        .and_then(Value::as_object)
        .ok_or_else(bad)?;
    for values in columns.values() {
        if values.as_array().is_none_or(|a| a.len() != times.len()) {
            return Err(bad());
        }
    }
    if let Some(b) = binding {
        for r in &b.roles {
            if !columns.contains_key(r) {
                return Err(err(
                    "invalid_binding",
                    &format!("/economizerBinding/sourceRoleColumns/{}", escape(r)),
                ));
            }
        }
        if let Some(ids) = obj.get("equipment_ids") {
            let ids = ids
                .as_array()
                .filter(|a| a.len() == times.len())
                .ok_or_else(bad)?;
            if ids.iter().any(|x| x.as_str() != Some(&b.equipment)) {
                return Err(err("invalid_binding", "/economizerBinding/equipmentId"));
            }
        }
    }
    let mut ticks = Vec::new();
    for (i, t) in times.iter().enumerate() {
        let tick = match t {
            Value::String(s) => clock::parse_utc(s),
            Value::Number(n) => n.as_f64().ok_or_else(bad).and_then(clock::float_tick),
            _ => Err(bad()),
        }
        .map_err(|_| err("invalid_timestamp", &format!("{prefix}/timestamps/{i}")))?;
        if binding.is_some() && ticks.last().is_some_and(|last| *last >= tick) {
            return Err(err(
                "invalid_timestamp",
                &format!("{prefix}/timestamps/{i}"),
            ));
        }
        ticks.push(tick);
    }
    let mut decoded = BTreeMap::new();
    for (role, values) in columns {
        if binding.is_some_and(|b| !b.roles.contains(role))
            || binding.is_none() && role != DB && role != DP
        {
            continue;
        }
        decoded.insert(
            role.clone(),
            values
                .as_array()
                .unwrap()
                .iter()
                .map(|v| v.as_f64().filter(|x| x.is_finite()))
                .collect(),
        );
    }
    Ok(Frame {
        ticks,
        columns: decoded,
    })
}
pub struct Weather {
    db: BTreeMap<i128, f64>,
    dp: BTreeMap<i128, f64>,
}
impl Weather {
    pub fn new(f: Option<Frame>) -> Self {
        let mut result = Self {
            db: BTreeMap::new(),
            dp: BTreeMap::new(),
        };
        if let Some(f) = f {
            for (role, map) in [(DB, &mut result.db), (DP, &mut result.dp)] {
                for (i, t) in f.ticks.iter().enumerate() {
                    if let Some(x) = f.at(role, i) {
                        map.entry(*t)
                            .and_modify(|old| *old = old.max(x))
                            .or_insert(x);
                    }
                }
            }
        }
        result
    }
    pub fn at(&self, role: &str, t: i128) -> Option<f64> {
        let map = if role == DB { &self.db } else { &self.dp };
        map.range(..=t)
            .next_back()
            .filter(|(tick, _)| t - **tick <= 1_500_000_000)
            .map(|(_, v)| *v)
    }
}
