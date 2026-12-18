//! Private owned frame DTO; no source/caller descriptor or supplied fault state.
//! Clock ticks are original raw timestamp representation, never held/confirmed time.
use super::{
    scalar::{Cell, FixtureError},
    time::Index,
};
use serde_json::Value;

#[derive(Debug, Clone)]
pub(super) struct Series {
    pub name: Value,
    pub dtype: String,
    pub index: Value,
    pub values: Vec<Cell>,
}

pub(super) struct Frame {
    pub index: Value,
    pub clock: Index,
    pub columns: Vec<(Value, Series)>,
    pub attributes: Vec<(Value, Value)>,
}

fn array(value: &Value) -> Result<&Vec<Value>, FixtureError> {
    value
        .as_array()
        .ok_or_else(|| FixtureError("Captured array required".into()))
}

impl Frame {
    /// Input-only lab bridge for full original frame values and raw timestamp
    /// ticks. This is NOT a public request decoder/schema/admission mechanism.
    pub fn from_capture(value: &Value, raw_clock: &Value) -> Result<Self, FixtureError> {
        if value["type"] != "DataFrame" {
            return Err(FixtureError("Captured DataFrame required".into()));
        }
        let index = value["index"].clone();
        let rows = array(&index["values"])?.len();
        let clock = match raw_clock["kind"].as_str() {
            Some("datetime") => {
                let ticks = array(&raw_clock["ticks"])?;
                if ticks.len() != rows {
                    return Err(FixtureError("Clock/frame length".into()));
                }
                let ticks = ticks
                    .iter()
                    .map(|value| {
                        if value.is_null() {
                            Ok(None)
                        } else {
                            value
                                .as_i64()
                                .map(Some)
                                .ok_or_else(|| FixtureError("Raw clock i64 tick".into()))
                        }
                    })
                    .collect::<Result<Vec<_>, _>>()?;
                let ticks_per_second = raw_clock["ticksPerSecond"]
                    .as_i64()
                    .ok_or_else(|| FixtureError("Explicit clock resolution".into()))?;
                if !matches!(ticks_per_second, 1 | 1_000 | 1_000_000 | 1_000_000_000) {
                    return Err(FixtureError("Source datetime resolution".into()));
                }
                Index::Datetime {
                    ticks,
                    ticks_per_second,
                }
            }
            Some("other") => Index::Other { len: rows },
            _ => return Err(FixtureError("Explicit source index kind".into())),
        };
        let mut columns = Vec::new();
        for column in array(&value["columns"])? {
            let input = &column["series"];
            if input["type"] != "Series" || input["index"] != index {
                return Err(FixtureError("DataFrame column/index structure".into()));
            }
            let values = array(&input["values"])?;
            if values.len() != rows {
                return Err(FixtureError("Column/frame length".into()));
            }
            columns.push((
                column["label"].clone(),
                Series {
                    name: input["name"].clone(),
                    dtype: input["dtype"]
                        .as_str()
                        .ok_or_else(|| FixtureError("Source dtype".into()))?
                        .to_owned(),
                    index: input["index"].clone(),
                    values: values
                        .iter()
                        .map(Cell::from_capture)
                        .collect::<Result<Vec<_>, _>>()?,
                },
            ));
        }
        if value["attrs"]["type"] != "dict" {
            return Err(FixtureError("Captured frame attrs dictionary".into()));
        }
        let mut attributes = Vec::new();
        for entry in array(&value["attrs"]["entries"])? {
            let pair = array(entry)?;
            if pair.len() != 2 {
                return Err(FixtureError("Captured attrs entry".into()));
            }
            attributes.push((pair[0].clone(), pair[1].clone()));
        }
        Ok(Self {
            index,
            clock,
            columns,
            attributes,
        })
    }

    pub fn named(&self, role: &str) -> Vec<&Series> {
        self.columns
            .iter()
            .filter_map(|(name, series)| (name.as_str() == Some(role)).then_some(series))
            .collect()
    }
}
