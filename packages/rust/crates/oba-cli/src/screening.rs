//! Six-screen CSV transport: original clocks/labels and portable ASCII numeric cells.
use oba_rules::screening_profile::{ScreeningInput, ScreeningTimestamp};
use serde_json::Value;
use std::{
    collections::{BTreeMap, BTreeSet},
    path::Path,
};

pub fn read(path: &Path) -> Result<ScreeningInput, Box<dyn std::error::Error>> {
    parse(&std::fs::read(path)?)
}

pub fn parse(bytes: &[u8]) -> Result<ScreeningInput, Box<dyn std::error::Error>> {
    let mut reader = csv::Reader::from_reader(bytes);
    let headers = reader.headers()?.clone();
    if headers.iter().collect::<BTreeSet<_>>().len() != headers.len()
        || headers.iter().any(str::is_empty)
        || !headers.iter().any(|name| name == "timestamp_utc")
    {
        return Err(
            "invalid_input: /columns unique nonempty headers and timestamp_utc required".into(),
        );
    }
    let mut input = ScreeningInput {
        timestamps: Vec::new(),
        columns: headers
            .iter()
            .filter(|h| *h != "timestamp_utc")
            .map(|name| (name.into(), Vec::new()))
            .collect::<BTreeMap<_, _>>(),
    };
    for record in reader.records() {
        let record = record?; // The default strict csv width guard rejects short and extra rows.
        for (name, token) in headers.iter().zip(record.iter()) {
            if name == "timestamp_utc" {
                input.timestamps.push(ScreeningTimestamp::Utc(token.into()));
            } else {
                let value = if name == "equipment_id" {
                    Value::String(token.into())
                } else {
                    token
                        .trim()
                        .parse::<f64>()
                        .ok()
                        .filter(|v| v.is_finite())
                        .map(Value::from)
                        .unwrap_or(Value::Null)
                };
                input
                    .columns
                    .get_mut(name)
                    .expect("declared header")
                    .push(value);
            }
        }
    }
    Ok(input)
}
