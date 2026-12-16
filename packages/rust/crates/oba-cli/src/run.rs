//! Generic SI CSV adapter. Profile semantics remain in their native evaluators.
use serde_json::{json, Value};
use std::{collections::BTreeSet, error::Error, fs};
type Result<T> = std::result::Result<T, Box<dyn Error>>;

pub fn run(option: impl Fn(&str) -> Option<String>) -> Result<()> {
    let id = option("--rule").ok_or("run requires --rule")?;
    // Refuse unavailable and structured-only profiles before opening either file.
    oba_rules::require_native(&id)?;
    let card = oba_rules::describe(&id)?;
    let pipeline = &card["pipeline"];
    for (key, command) in [
        ("scheduleRuntime", "schedule-runtime"),
        ("resetTrim", "reset-trim"),
        ("vpacc", "vpacc"),
        ("aircx", "aircx"),
        ("economizerScreening", "economizer"),
    ] {
        if pipeline.get(key).is_some() {
            return Err(format!(
                "structured_input_required: use oba-cli {command} --rule {id} --request JSON"
            )
            .into());
        }
    }
    let map = oba_rules::json_transport::from_slice(&fs::read(
        option("--map").ok_or("run requires --map JSON")?,
    )?)?;
    validate_map(&map)?;
    let params = map.get("params").cloned().unwrap_or_else(|| json!({}));
    let binding = map.get("binding").unwrap_or(&Value::Null);
    if pipeline.get("sourceScreening").is_some() {
        oba_rules::screening_profile::preflight_configuration(&id, Some(&params), binding)?;
    }
    let bytes = mapped_csv(
        &fs::read(option("--input").ok_or("run requires --input CSV")?)?,
        &map["columns"],
    )?;
    let output = if pipeline.get("sourceScreening").is_some() {
        oba_rules::screening_profile::evaluate_exact(
            &id,
            &crate::screening::parse(&bytes)?,
            Some(&params),
            binding,
        )?
    } else if pipeline.get("apar").is_some() {
        let params = params
            .as_object()
            .ok_or("params must be an object")?
            .iter()
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect();
        serde_json::to_value(oba_rules::apar::evaluate(
            &id,
            &crate::apar::parse(&bytes)?,
            &params,
            binding,
        )?)?
    } else if pipeline.get("profile").is_some() {
        if map.get("binding").is_some() {
            return Err("binding is not supported for this source profile".into());
        }
        serde_json::to_value(oba_rules::source_profile::evaluate_source_input(
            &id,
            &crate::parse_source(&bytes)?,
            Some(&params),
        )?)?
    } else {
        if map.get("binding").is_some() {
            return Err("binding is not supported for this core rule".into());
        }
        let input = crate::parse_inputs(&bytes)?;
        if input
            .columns
            .values()
            .flatten()
            .flatten()
            .any(|v| !v.is_finite())
        {
            return Err("invalid_input: nonfinite numeric cell".into());
        }
        serde_json::to_value(oba_rules::evaluate(
            &id,
            &input,
            &serde_json::from_value(params)?,
        )?)?
    };
    println!("{}", serde_json::to_string(&output)?);
    Ok(())
}

fn validate_map(map: &Value) -> Result<()> {
    let object = map.as_object().ok_or("mapping must be an object")?;
    if object
        .keys()
        .any(|k| !matches!(k.as_str(), "unitSystem" | "columns" | "params" | "binding"))
    {
        return Err("unknown mapping field".into());
    }
    if map["unitSystem"] != "SI" {
        return Err("unitSystem must be SI; convert source values before evaluation".into());
    }
    let columns = map["columns"]
        .as_object()
        .ok_or("columns must be an object")?;
    if !columns.contains_key("timestamp_utc") || columns.keys().any(|k| k.is_empty()) {
        return Err("columns requires timestamp_utc and nonempty canonical names".into());
    }
    let mut used = BTreeSet::new();
    for value in columns.values() {
        let source = value
            .as_str()
            .filter(|v| !v.is_empty())
            .ok_or("column sources must be nonempty strings")?;
        if !used.insert(source) {
            return Err("each source column may be mapped only once".into());
        }
    }
    if map.get("params").is_some_and(|v| !v.is_object()) {
        return Err("params must be an object".into());
    }
    Ok(())
}

fn mapped_csv(bytes: &[u8], columns: &Value) -> Result<Vec<u8>> {
    let mut reader = csv::Reader::from_reader(bytes);
    let headers = reader.headers()?.clone();
    if headers.iter().any(str::is_empty)
        || headers.iter().collect::<BTreeSet<_>>().len() != headers.len()
    {
        return Err("invalid_columns: unique nonempty source headers required".into());
    }
    let columns = columns.as_object().ok_or("columns must be an object")?;
    // Core transport expects the clock first. Other transports accept any order.
    let names: Vec<_> = std::iter::once("timestamp_utc")
        .chain(
            columns
                .keys()
                .map(String::as_str)
                .filter(|k| *k != "timestamp_utc"),
        )
        .collect();
    let indices = names
        .iter()
        .map(|name| {
            headers
                .iter()
                .position(|h| Some(h) == columns[*name].as_str())
                .ok_or_else(|| format!("missing source column for {name}"))
        })
        .collect::<std::result::Result<Vec<_>, _>>()?;
    let mut writer = csv::Writer::from_writer(Vec::new());
    writer.write_record(names)?;
    for record in reader.records() {
        let record = record?;
        writer.write_record(indices.iter().map(|i| &record[*i]))?;
    }
    Ok(writer.into_inner()?)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn mapping_preserves_clock_labels_and_numeric_tokens() {
        let columns = json!({"timestamp_utc":"time", "equipment_id":"asset", "x":"sensor"});
        let mapped = mapped_csv(
            b"asset,time,sensor,ignored\n01,2026-01-01T00:00:00Z,1e2,foo\n",
            &columns,
        )
        .unwrap();
        assert_eq!(
            String::from_utf8(mapped).unwrap(),
            "timestamp_utc,equipment_id,x\n2026-01-01T00:00:00Z,01,1e2\n"
        );
    }
    #[test]
    fn rejects_ambiguous_or_malformed_mapping_and_csv() {
        for map in [
            json!({}),
            json!({"unitSystem":"IP", "columns":{}}),
            json!({"unitSystem":"SI", "columns":{"timestamp_utc":"t", "x":"t"}}),
            json!({"unitSystem":"SI", "columns":{"timestamp_utc":"t"}, "param":{}}),
        ] {
            assert!(validate_map(&map).is_err());
        }
        let columns = json!({"timestamp_utc":"t", "x":"x"});
        for csv in ["t,x,x\na,1,2\n", "t,x\na\n", "t,z\na,1\n"] {
            assert!(mapped_csv(csv.as_bytes(), &columns).is_err());
        }
    }
}
