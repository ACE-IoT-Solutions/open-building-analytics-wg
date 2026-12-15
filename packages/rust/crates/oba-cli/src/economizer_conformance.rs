//! Independent CSV/JSON fixture transport and strict comparison; no detector arithmetic.
use oba_rules::economizer_screening::{self, PROFILE_ID};
use serde_json::{json, Value};
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
    path::Path,
};
type Error = Box<dyn std::error::Error>;
fn read(path: &Path) -> Result<Value, Error> {
    Ok(serde_json::from_slice(&fs::read(path)?)?)
}
fn number(token: &str) -> Value {
    let s = token.trim();
    let b = s.as_bytes();
    let mut i = 0;
    if !s.is_ascii() {
        return Value::Null;
    }
    if b.get(i).is_some_and(|x| matches!(x, b'+' | b'-')) {
        i += 1;
    }
    let mut digits = 0;
    while b.get(i).is_some_and(u8::is_ascii_digit) {
        i += 1;
        digits += 1;
    }
    if b.get(i) == Some(&b'.') {
        i += 1;
        while b.get(i).is_some_and(u8::is_ascii_digit) {
            i += 1;
            digits += 1;
        }
    }
    if digits == 0 {
        return Value::Null;
    }
    if b.get(i).is_some_and(|x| matches!(x, b'e' | b'E')) {
        i += 1;
        if b.get(i).is_some_and(|x| matches!(x, b'+' | b'-')) {
            i += 1;
        }
        let start = i;
        while b.get(i).is_some_and(u8::is_ascii_digit) {
            i += 1;
        }
        if i == start {
            return Value::Null;
        }
    }
    if i != b.len() {
        return Value::Null;
    }
    s.parse::<f64>()
        .ok()
        .filter(|x| x.is_finite())
        .map(Value::from)
        .unwrap_or(Value::Null)
}
fn frame(path: &Path) -> Result<Value, Error> {
    let mut csv = csv::Reader::from_path(path)?;
    let headers = csv.headers()?.clone();
    if headers.iter().any(str::is_empty)
        || headers.iter().collect::<BTreeSet<_>>().len() != headers.len()
        || !headers.iter().any(|h| h == "timestamp_utc")
    {
        return Err("invalid_input: unique nonempty headers and timestamp_utc required".into());
    }
    let mut times = Vec::new();
    let mut ids = Vec::new();
    let mut columns: BTreeMap<String, Vec<Value>> = headers
        .iter()
        .filter(|h| !matches!(*h, "timestamp_utc" | "equipment_id"))
        .map(|h| (h.into(), Vec::new()))
        .collect();
    for row in csv.records() {
        let row = row?;
        for (h, token) in headers.iter().zip(row.iter()) {
            match h {
                "timestamp_utc" => times.push(Value::String(token.into())),
                "equipment_id" => ids.push(Value::String(token.into())),
                _ => columns.get_mut(h).expect("header").push(number(token)),
            }
        }
    }
    let mut result = json!({"timestamps":times,"columns":columns});
    if headers.iter().any(|h| h == "equipment_id") {
        result["equipment_ids"] = json!(ids);
    }
    Ok(result)
}
fn same(actual: &Value, expected: &Value) -> bool {
    match (actual, expected) {
        (Value::Number(a), Value::Number(e)) => a
            .as_f64()
            .zip(e.as_f64())
            .is_some_and(|(a, e)| a.is_finite() && e.is_finite() && a.to_bits() == e.to_bits()),
        (Value::Array(a), Value::Array(e)) => {
            a.len() == e.len() && a.iter().zip(e).all(|(a, e)| same(a, e))
        }
        (Value::Object(a), Value::Object(e)) => {
            a.len() == e.len() && e.iter().all(|(k, e)| a.get(k).is_some_and(|a| same(a, e)))
        }
        _ => {
            std::mem::discriminant(actual) == std::mem::discriminant(expected) && actual == expected
        }
    }
}
fn matches(actual: &Value, expected: &Value) -> bool {
    if expected.get("error").is_some() {
        let Some(top) = actual.as_object() else {
            return false;
        };
        let Some(error) = actual["error"].as_object() else {
            return false;
        };
        return top.len() == 1
            && error
                .keys()
                .all(|key| ["code", "path", "message", "sqlstate"].contains(&key.as_str()))
            && actual["error"]["code"] == "source_execution_error"
            && actual["error"]["sqlstate"] == "22003"
            && expected["error"]["code"] == actual["error"]["code"]
            && expected["error"]["sqlstate"] == actual["error"]["sqlstate"];
    }
    let fields = ["profileId", "raw", "confirmed", "summary", "sourceSummary"];
    actual
        .as_object()
        .is_some_and(|m| m.len() == 5 && fields.iter().all(|k| m.contains_key(*k)))
        && same(actual, expected)
}
pub fn run(root: &Path, id: &str, runtime: &str) -> Result<Vec<Value>, Error> {
    economizer_screening::ensure_available(id)?;
    let folder = root
        .join("rules/openfdd")
        .join(id.strip_prefix("openfdd.").ok_or("Economizer identity")?);
    let pattern = folder.join("vectors/*/case.json");
    let mut files =
        glob::glob(pattern.to_str().ok_or("UTF8 fixture path")?)?.collect::<Result<Vec<_>, _>>()?;
    files.sort();
    if files.is_empty() {
        return Err("Economizer selector has no fixtures".into());
    }
    let mut results = Vec::new();
    let mut seen = BTreeSet::new();
    for path in files {
        let case = read(&path)?;
        let cid = case["id"].as_str().ok_or("Case identity")?;
        if case["ruleId"] != id || case["profileId"] != PROFILE_ID || !seen.insert(cid.to_owned()) {
            return Err("Duplicate/mismatched economizer fixture".into());
        }
        let parent = path.parent().expect("fixture parent");
        let mut params = case["params"].clone();
        if !case["pollSeconds"].is_null() {
            params["pollSeconds"] = case["pollSeconds"].clone();
        }
        let has_weather = parent.join("weather.csv").is_file();
        let weather_presence = has_weather.then(|| json!({}));
        economizer_screening::preflight(
            id,
            Some(&params),
            &case["economizerBinding"],
            weather_presence.as_ref(),
        )?;
        let weather = if has_weather {
            Some(frame(&parent.join("weather.csv"))?)
        } else {
            None
        };
        let actual = match economizer_screening::evaluate(
            id,
            &frame(&parent.join("input.csv"))?,
            Some(&params),
            &case["economizerBinding"],
            weather.as_ref(),
        ) {
            Ok(result) => result,
            Err(error) => json!({"error":error.envelope()}),
        };
        let expected = read(&parent.join("expected.json"))?;
        let equal = matches(&actual, &expected);
        let differences: Vec<String> = if equal {
            vec![]
        } else {
            vec!["Economizer strict five-field/typed22003 comparison failed".into()]
        };
        results.push(
            json!({"ruleId":id,"caseId":cid,"level":2,"pass":equal,"differences":differences,
            "implementationVersion":env!("CARGO_PKG_VERSION"),"runtimeVersion":runtime}),
        );
    }
    Ok(results)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn ascii_csv_lexical_contract_and_no_identity_coercion() {
        for (token, value) in [(" 1.25e1 ", 12.5), ("+.5", 0.5), ("1.", 1.)] {
            assert_eq!(number(token), json!(value));
        }
        for token in ["1_000", "١.٢", "true", "NaN", "inf", "1e", "0x10", ""] {
            assert_eq!(number(token), Value::Null);
        }
    }
    #[test]
    fn comparison_rejects_partial_errors_keys_types_and_signed_zero() {
        let expected = json!({"profileId":PROFILE_ID,"raw":[false],"confirmed":[true],"summary":{"faultSeconds":0.0},"sourceSummary":{"faultHours":"0.0"}});
        assert!(matches(&expected, &expected));
        for (key, value) in [
            ("raw", json!([0])),
            ("timeline", json!({})),
            ("sourceSummary", json!({"faultHours":"0"})),
        ] {
            let mut altered = expected.clone();
            altered[key] = value;
            assert!(!matches(&altered, &expected));
        }
        let mut altered = expected.clone();
        altered["summary"]["faultSeconds"] = json!(-0.0);
        assert!(!matches(&altered, &expected));
        let error = json!({"error":{"code":"source_execution_error","sqlstate":"22003"}});
        assert!(matches(&error, &error));
        let mut partial = error.clone();
        partial["raw"] = json!([]);
        assert!(!matches(&partial, &error));
        let mut wrong = error.clone();
        wrong["error"]["sqlstate"] = json!("22012");
        assert!(!matches(&wrong, &error));
    }
}
