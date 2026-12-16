use super::{esc, finite, refuse, Result, POLICY};
use serde_json::{Map, Value};
pub(crate) type Object = Map<String, Value>;
#[derive(Clone, Copy, PartialEq)]
pub(crate) enum Channel {
    Flow,
    Zone,
    Reheat,
}
impl Channel {
    pub fn select(id: &str) -> Result<Self> {
        match id {
            "vpacc.airflow" => Ok(Self::Flow),
            "vpacc.zone-temperature" => Ok(Self::Zone),
            "vpacc.reheat-differential" => Ok(Self::Reheat),
            _ => Err(refuse("unknown_rule", "/ruleId")),
        }
    }
    pub(crate) fn id(self) -> &'static str {
        match self {
            Self::Flow => "vpacc.airflow",
            Self::Zone => "vpacc.zone-temperature",
            Self::Reheat => "vpacc.reheat-differential",
        }
    }
    pub fn roles(self) -> &'static [(&'static str, &'static str, &'static str)] {
        match self {
            Self::Flow => &[
                ("flow", "terminal_air_volume_flow_rate", "m³/s"),
                (
                    "flowSetpoint",
                    "terminal_active_air_volume_flow_rate_setpoint",
                    "m³/s",
                ),
                ("occupied", "terminal_occupied_operation_status", "1"),
            ],
            Self::Zone => &[
                ("zoneTemperature", "zone_air_temperature", "°C"),
                ("heatingSetpoint", "zone_heating_temperature_setpoint", "°C"),
                ("coolingSetpoint", "zone_cooling_temperature_setpoint", "°C"),
                ("occupied", "terminal_occupied_operation_status", "1"),
            ],
            Self::Reheat => &[
                (
                    "upstreamTemperature",
                    "terminal_reheat_entering_air_temperature_reference",
                    "°C",
                ),
                (
                    "downstreamTemperature",
                    "terminal_reheat_leaving_air_temperature_reference",
                    "°C",
                ),
                ("reheatCommand", "terminal_reheat_position_command", "%"),
                ("occupied", "terminal_occupied_operation_status", "1"),
            ],
        }
    }
    fn flags(self) -> &'static [&'static str] {
        match self {
            Self::Flow => &["pressureIndependent"],
            Self::Zone => &["usableHeating"],
            Self::Reheat => &["reheatInstalled", "dischargeSensorInstalled"],
        }
    }
}
pub(crate) fn object<'a>(v: &'a Value, code: &'static str, path: &str) -> Result<&'a Object> {
    v.as_object().ok_or_else(|| refuse(code, path))
}
pub(crate) fn extras(map: &Object, allowed: &[&str], code: &'static str, path: &str) -> Result<()> {
    let mut keys: Vec<_> = map
        .keys()
        .filter(|k| !allowed.contains(&k.as_str()))
        .collect();
    keys.sort();
    if let Some(k) = keys.first() {
        return Err(refuse(code, format!("{path}/{}", esc(k))));
    }
    Ok(())
}
pub(crate) fn present<'a>(
    map: &'a Object,
    key: &str,
    code: &'static str,
    path: &str,
) -> Result<&'a Value> {
    map.get(key)
        .ok_or_else(|| refuse(code, format!("{path}/{key}")))
}
pub(crate) fn equal(
    map: &Object,
    key: &str,
    expected: &str,
    code: &'static str,
    path: &str,
) -> Result<()> {
    if map.get(key).and_then(Value::as_str) != Some(expected) {
        return Err(refuse(code, format!("{path}/{key}")));
    }
    Ok(())
}
pub(crate) fn text(
    map: &Object,
    key: &str,
    code: &'static str,
    path: &str,
    trim: bool,
) -> Result<String> {
    let s = map
        .get(key)
        .and_then(Value::as_str)
        .ok_or_else(|| refuse(code, format!("{path}/{key}")))?;
    if (if trim { s.trim() } else { s }).is_empty() {
        return Err(refuse(code, format!("{path}/{key}")));
    }
    Ok(s.into())
}
pub(crate) fn params(p: Option<&Value>) -> Result<f64> {
    let Some(v) = p.filter(|v| !v.is_null()) else {
        return Ok(0.0);
    };
    let m = object(v, "invalid_parameter", "/params")?;
    let f = match m.get("coverageFloor") {
        None => 0.0,
        Some(v) => finite(v)
            .filter(|v| (0.0..=1.0).contains(v))
            .ok_or_else(|| refuse("invalid_parameter", "/params/coverageFloor"))?,
    };
    extras(m, &["coverageFloor"], "invalid_parameter", "/params")?;
    Ok(f)
}
pub(crate) struct Common {
    pub hardware: String,
    pub available: bool,
    pub numeric_occupancy: bool,
}
pub(crate) fn common(v: &Value, c: Channel) -> Result<Common> {
    let p = "/vpaccBinding";
    let code = "invalid_configuration";
    let m = object(v, code, p)?;
    equal(m, "policyId", POLICY, code, p)?;
    equal(m, "channel", c.id(), code, p)?;
    let hardware = text(m, "hardwareId", "invalid_binding", p, true)?;
    let sp = format!("{p}/structural");
    let s = object(present(m, "structural", code, p)?, code, &sp)?;
    let all = [
        "pressureIndependent",
        "usableHeating",
        "reheatInstalled",
        "dischargeSensorInstalled",
    ];
    for k in c.flags() {
        if !s.get(*k).is_some_and(Value::is_boolean) {
            return Err(refuse(code, format!("{sp}/{k}")));
        }
    }
    for k in all {
        if s.get(k).is_some_and(|v| !v.is_boolean()) {
            return Err(refuse(code, format!("{sp}/{k}")));
        }
    }
    extras(s, &all, code, &sp)?;
    let op = format!("{p}/occupancyEncoding");
    let o = object(present(m, "occupancyEncoding", code, p)?, code, &op)?;
    let kind = o
        .get("kind")
        .and_then(Value::as_str)
        .filter(|s| ["boolean", "numeric-zero-one"].contains(s))
        .ok_or_else(|| refuse(code, format!("{op}/kind")))?;
    extras(o, &["kind"], code, &op)?;
    present(m, "roles", "invalid_binding", p)?;
    present(m, "calibration", "invalid_calibration", p)?;
    extras(
        m,
        &[
            "policyId",
            "channel",
            "hardwareId",
            "structural",
            "occupancyEncoding",
            "roles",
            "calibration",
            "temperaturePair",
        ],
        code,
        p,
    )?;
    Ok(Common {
        hardware,
        available: c.flags().iter().all(|k| s[*k] == true),
        numeric_occupancy: kind == "numeric-zero-one",
    })
}
pub(crate) struct History<'a> {
    pub ticks: Vec<i128>,
    pub columns: Vec<&'a Vec<Value>>,
}
pub(crate) fn frame<'a>(v: &'a Value, c: Channel, hardware: &str) -> Result<History<'a>> {
    let code = "invalid_configuration";
    let p = "/frame";
    let m = object(v, code, p)?;
    let raw_columns = m
        .get("columns")
        .ok_or_else(|| refuse("missing_column", "/frame/columns"))?;
    let columns = object(raw_columns, code, "/frame/columns")?;
    for (_, column, _) in c.roles() {
        if !columns.contains_key(*column) {
            return Err(refuse(
                "missing_column",
                format!("{p}/columns/{}", esc(column)),
            ));
        }
    }
    for k in ["timestamps", "equipment_ids"] {
        if !m.contains_key(k) {
            return Err(refuse("missing_column", format!("{p}/{k}")));
        }
    }
    let timestamps = m["timestamps"]
        .as_array()
        .ok_or_else(|| refuse(code, "/frame/timestamps"))?;
    let cols = object(&m["columns"], code, "/frame/columns")?;
    let n = timestamps.len();
    for (key, col) in cols {
        if col.as_array().is_none_or(|a| a.len() != n) {
            return Err(refuse(code, format!("{p}/columns/{}", esc(key))));
        }
    }
    let ids = m["equipment_ids"]
        .as_array()
        .filter(|a| a.len() == n)
        .ok_or_else(|| refuse(code, "/frame/equipment_ids"))?;
    extras(m, &["timestamps", "columns", "equipment_ids"], code, p)?;
    for (i, id) in ids.iter().enumerate() {
        if id.as_str() != Some(hardware) {
            return Err(refuse("invalid_binding", format!("{p}/equipment_ids/{i}")));
        }
    }
    let mut ticks = Vec::new();
    for (i, t) in timestamps.iter().enumerate() {
        let tick = if let Some(s) = t.as_str() {
            super::approved::clock::parse_utc(s).ok()
        } else {
            finite(t).and_then(|f| super::approved::clock::float_tick(f).ok())
        };
        let tick =
            tick.ok_or_else(|| refuse("invalid_timestamp", format!("{p}/timestamps/{i}")))?;
        if ticks.last().is_some_and(|prev| tick <= *prev)
            || ticks
                .first()
                .is_some_and(|first| (tick - first) % 60_000_000 != 0)
        {
            return Err(refuse("invalid_timestamp", format!("{p}/timestamps/{i}")));
        }
        ticks.push(tick);
    }
    Ok(History {
        ticks,
        columns: c
            .roles()
            .iter()
            .map(|(_, name, _)| cols[*name].as_array().unwrap())
            .collect(),
    })
}
