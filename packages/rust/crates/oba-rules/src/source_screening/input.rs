use super::{
    config::Config,
    error::{pointer, Error, Result},
};
use crate::openfdd_profile::{
    clock, {Input, Timestamp},
};
use std::collections::BTreeMap;
pub(crate) struct History {
    pub rows: Vec<BTreeMap<String, Option<f64>>>,
    pub held: Vec<i128>,
    pub gap_after: Vec<bool>,
}
impl History {
    pub fn prepare(input: &Input, config: &Config) -> Result<Self> {
        for name in &config.mapped {
            if !input.columns.contains_key(name) {
                return Err(Error::new(
                    "missing_column",
                    &pointer("/columns", name),
                    "Explicitly mapped column absent",
                ));
            }
        }
        let n = input.timestamps.len();
        for (name, cells) in &input.columns {
            if cells.len() != n {
                return Err(Error::new(
                    "length_mismatch",
                    &pointer("/columns", name),
                    "All column lengths must match timestamps",
                ));
            }
        }
        if let Some(labels) = input.columns.get("equipment_id") {
            for (i, label) in labels.iter().enumerate() {
                if label.as_str() != Some(config.equipment.as_str()) {
                    return Err(Error::new(
                        "invalid_input",
                        &format!("/columns/equipment_id/{i}"),
                        "Explicit equipment identity must match every row",
                    ));
                }
            }
        }
        let minimum = clock::parse_utc("0001-01-01T00:00:00Z")?;
        let maximum = clock::parse_utc("9999-12-31T23:59:59.999999Z")?;
        let mut ticks = Vec::with_capacity(n);
        for (i, value) in input.timestamps.iter().enumerate() {
            let tick = match value {
                Timestamp::Utc(text) => clock::parse_utc(text),
                Timestamp::Seconds(value) => clock::float_tick(*value),
                Timestamp::Microseconds(value) if (minimum..=maximum).contains(value) => Ok(*value),
                Timestamp::Microseconds(_) => {
                    return Err(Error::new(
                        "invalid_timestamp",
                        &format!("/rows/{i}"),
                        "Clock outside supported calendar",
                    ))
                }
            }
            .map_err(|e| Error::new(&e.code, &format!("/rows/{i}"), &e.message))?;
            if ticks.last().is_some_and(|previous| *previous >= tick) {
                return Err(Error::new(
                    "invalid_timestamp",
                    &format!("/rows/{i}"),
                    "Strictly increasing unique clocks required",
                ));
            }
            ticks.push(tick);
        }
        let mut held = vec![0; n];
        let mut gap_after = vec![false; n];
        for (i, pair) in ticks.windows(2).enumerate() {
            let delta = pair[1] - pair[0];
            if delta > clock::HOUR {
                gap_after[i] = true;
            } else {
                held[i] = delta;
            }
        }
        let rows = (0..n)
            .map(|i| {
                config
                    .mapped
                    .iter()
                    .map(|name| {
                        let value = input.columns[name][i].as_f64().filter(|v| v.is_finite());
                        (name.clone(), value)
                    })
                    .collect()
            })
            .collect();
        Ok(Self {
            rows,
            held,
            gap_after,
        })
    }
}
pub(crate) fn cell(row: &BTreeMap<String, Option<f64>>, name: &str) -> Option<f64> {
    row.get(name).copied().flatten()
}
