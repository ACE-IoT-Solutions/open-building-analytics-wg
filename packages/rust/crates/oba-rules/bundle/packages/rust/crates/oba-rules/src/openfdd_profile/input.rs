use super::{
    binding::scalar,
    clock,
    error::{Error, Result},
    literals,
};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::collections::BTreeMap;
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "kind", content = "value")]
pub enum Timestamp {
    Utc(String),
    Seconds(f64),
    Microseconds(i128),
}
/// Typed columnar transport; cells retain JSON types, so text/bool evidence stays missing.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Input {
    pub timestamps: Vec<Timestamp>,
    pub columns: BTreeMap<String, Vec<Value>>,
}
#[derive(Clone, Default)]
pub(crate) struct Row {
    values: BTreeMap<String, Option<f64>>,
    pub trace: std::cell::RefCell<Option<BTreeMap<String, (f64, &'static str)>>>,
}
impl std::ops::Deref for Row {
    type Target = BTreeMap<String, Option<f64>>;
    fn deref(&self) -> &Self::Target {
        &self.values
    }
}
impl std::ops::DerefMut for Row {
    fn deref_mut(&mut self) -> &mut Self::Target {
        &mut self.values
    }
}
impl Row {
    fn new() -> Self {
        Self::default()
    }
    pub fn enable_trace(&self) {
        *self.trace.borrow_mut() = Some(BTreeMap::new());
    }
    pub fn source_coalesce(&self, key: &str) -> f64 {
        let raw = self.get(key).copied().flatten();
        let value = raw.unwrap_or(0.0);
        if let Some(trace) = self.trace.borrow_mut().as_mut() {
            trace.insert(
                key.into(),
                (
                    value,
                    if raw.is_none() {
                        "source_fallback"
                    } else {
                        "admitted"
                    },
                ),
            );
        }
        value
    }
}
pub(crate) struct History {
    pub ticks: Vec<i128>,
    pub rows: Vec<Row>,
    pub intervals: Vec<(i128, bool)>,
}
pub(crate) fn normalize(profile: &Value, input: &Input) -> Result<History> {
    for name in profile["requiredColumns"].as_array().expect("required") {
        let name = name.as_str().expect("name");
        if !input.columns.contains_key(name) {
            return Err(
                Error::new("missing_column", "Required Source column missing")
                    .at(format!("/columns/{name}")),
            );
        }
    }
    for (name, values) in &input.columns {
        if values.len() != input.timestamps.len() {
            return Err(
                Error::new("invalid_input", "All column lengths must match timestamps")
                    .at(format!("/columns/{name}")),
            );
        }
    }
    if let Some(ids) = input.columns.get("equipment_id") {
        if ids.windows(2).any(|pair| pair[0] != pair[1]) {
            return Err(
                Error::new("invalid_input", "History must describe one equipment")
                    .at("/columns/equipment_id"),
            );
        }
    }
    let minimum = clock::parse_utc("0001-01-01T00:00:00Z")?;
    let maximum = clock::parse_utc("9999-12-31T23:59:59.999999Z")?;
    let ticks = input
        .timestamps
        .iter()
        .enumerate()
        .map(|(i, t)| {
            let value = match t {
                Timestamp::Utc(s) => clock::parse_utc(s),
                Timestamp::Seconds(v) => clock::float_tick(*v),
                Timestamp::Microseconds(t) => {
                    if (minimum..=maximum).contains(t) {
                        Ok(*t)
                    } else {
                        Err(Error::new("invalid_timestamp", "Calendar transport bound"))
                    }
                }
            };
            value.map_err(|e| e.at(format!("/rows/{i}/timestamp_utc")))
        })
        .collect::<Result<Vec<_>>>()?;
    let intervals = clock::intervals(&ticks)?;
    let mut rows = vec![Row::new(); ticks.len()];
    for kind in ["requiredColumns", "optionalColumns"] {
        for name in profile[kind].as_array().expect("columns") {
            let name = name.as_str().expect("column");
            let adapter = profile["operands"][format!("wire.{name}")]["adapter"].as_str();
            for (i, row) in rows.iter_mut().enumerate() {
                let mut value = input.columns.get(name).and_then(|v| scalar(&v[i]));
                if adapter == Some("multiply1000") {
                    value = value
                        .map(literals::flow)
                        .transpose()
                        .map_err(|e| e.at(format!("/rows/{i}/{name}")))?;
                }
                row.insert(name.into(), value);
            }
        }
    }
    Ok(History {
        ticks,
        rows,
        intervals,
    })
}
