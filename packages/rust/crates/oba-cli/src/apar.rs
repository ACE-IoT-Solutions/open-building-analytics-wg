//! APAR-specific ASCII CSV transport with exact label and UTC preservation.
use oba_rules::apar::{transport, AparInput};
use serde_json::Value;
use std::{
    collections::{BTreeMap, BTreeSet},
    path::Path,
};

pub fn read(path: &Path) -> Result<AparInput, Box<dyn std::error::Error>> {
    parse(&std::fs::read(path)?)
}

pub fn parse(bytes: &[u8]) -> Result<AparInput, Box<dyn std::error::Error>> {
    let mut reader = csv::Reader::from_reader(bytes);
    let headers = reader.headers()?.clone();
    if headers.iter().collect::<BTreeSet<_>>().len() != headers.len()
        || headers.iter().any(str::is_empty)
        || !headers.iter().any(|h| h == "timestamp_utc")
    {
        return Err("invalid_columns: unique nonempty headers and timestamp_utc required".into());
    }
    let mut columns: BTreeMap<String, Vec<Value>> = headers
        .iter()
        .filter(|h| *h != "timestamp_utc")
        .map(|h| (h.into(), Vec::new()))
        .collect();
    let mut times = Vec::new();
    for row in reader.records() {
        let row = row?;
        for (header, token) in headers.iter().zip(row.iter()) {
            if header == "timestamp_utc" {
                times.push(token.into());
            } else {
                columns
                    .get_mut(header)
                    .unwrap()
                    .push(if header == "equipment_id" {
                        Value::String(token.into())
                    } else {
                        transport::scalar(token)
                    });
            }
        }
    }
    Ok(transport::from_utc_tokens(&times, columns)?)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn original_identity_and_clock_are_not_lossily_preprocessed() {
        let path =
            std::env::temp_dir().join(format!("oba-apar-transport-{}.csv", std::process::id()));
        std::fs::write(&path,"timestamp_utc,equipment_id,occupied\n2026-01-01T00:00:00Z,01,1\n2026-01-01T00:01:00Z,1,true\n").unwrap();
        let input = read(&path).unwrap();
        assert_eq!(
            input.columns["equipment_id"],
            vec![Value::String("01".into()), Value::String("1".into())]
        );
        assert_eq!(input.columns["occupied"][1], Value::Null);
        std::fs::write(
            &path,
            "timestamp_utc,occupied\n2026-01-01T00:00:00Z,1\n2026-01-01T00:01:00.0000001Z,1\n",
        )
        .unwrap();
        assert!(read(&path)
            .unwrap_err()
            .to_string()
            .contains("/rows/1/timestamp"));
        std::fs::remove_file(path).unwrap();
    }
}
