//! Literal VPACC fixture decoding and exact rich hand-authority checks; no recurrence math.
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
    path::Path,
};
type Error = Box<dyn std::error::Error>;
fn read(path: &Path) -> Result<Value, Error> {
    Ok(serde_json::from_slice(&fs::read(path)?)?)
}
fn cell(token: &str) -> Value {
    if token.is_empty() {
        return Value::Null;
    }
    if token.eq_ignore_ascii_case("true") {
        return Value::Bool(true);
    }
    if token.eq_ignore_ascii_case("false") {
        return Value::Bool(false);
    }
    let b = token.as_bytes();
    let mut i = usize::from(b.first().is_some_and(|v| matches!(v, b'+' | b'-')));
    let start = i;
    while b.get(i).is_some_and(u8::is_ascii_digit) {
        i += 1;
    }
    let mut digits = i - start;
    if b.get(i) == Some(&b'.') {
        i += 1;
        let start = i;
        while b.get(i).is_some_and(u8::is_ascii_digit) {
            i += 1;
        }
        digits += i - start;
    }
    if digits > 0 && b.get(i).is_some_and(|v| matches!(v, b'e' | b'E')) {
        i += 1;
        if b.get(i).is_some_and(|v| matches!(v, b'+' | b'-')) {
            i += 1;
        }
        let start = i;
        while b.get(i).is_some_and(u8::is_ascii_digit) {
            i += 1;
        }
        if i == start {
            return Value::String(token.into());
        }
    }
    if digits == 0 || i != b.len() {
        return Value::String(token.into());
    }
    token
        .parse::<f64>()
        .ok()
        .filter(|v| v.is_finite())
        .map(Value::from)
        .unwrap_or(Value::Null)
}
fn frame(path: &Path) -> Result<Value, Error> {
    let mut csv = csv::Reader::from_path(path)?;
    let headers = csv.headers()?.clone();
    let names: BTreeSet<_> = headers.iter().collect();
    if names.len() != headers.len()
        || !names.contains("timestamp_utc")
        || !names.contains("equipment_id")
    {
        return Err("VPACC fixture needs unique headers, timestamp_utc and equipment_id".into());
    }
    let mut times = vec![];
    let mut ids = vec![];
    let mut columns: BTreeMap<String, Vec<Value>> = headers
        .iter()
        .filter(|h| !matches!(*h, "timestamp_utc" | "equipment_id"))
        .map(|h| (h.into(), vec![]))
        .collect();
    for row in csv.records() {
        for (name, token) in headers.iter().zip(row?.iter()) {
            match name {
                "timestamp_utc" => times.push(token.to_owned()),
                "equipment_id" => ids.push(token.to_owned()),
                _ => columns.get_mut(name).expect("header").push(cell(token)),
            }
        }
    }
    Ok(json!({"timestamps":times,"equipment_ids":ids,"columns":columns}))
}
fn same(a: &Value, e: &Value) -> bool {
    match (a, e) {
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
        _ => std::mem::discriminant(a) == std::mem::discriminant(e) && a == e,
    }
}
pub fn run(root: &Path, id: &str, runtime: &str) -> Result<Vec<Value>, Error> {
    oba_rules::vpacc::preflight(id)?;
    let ledger =
        read(&root.join("docs/evidence/vpacc-rich-hand-contracts/_generated/case-ledger.json"))?;
    let mut results = vec![];
    for record in ledger.as_array().ok_or("invalid VPACC hand ledger")? {
        let case_path = root.join(record["sourceCase"].as_str().ok_or("missing sourceCase")?);
        let case = read(&case_path)?;
        if case["vpaccBinding"]["channel"] != id {
            continue;
        }
        let directory = case_path.parent().ok_or("missing case directory")?;
        let input = if let Some(selector) = case.get("typedInput") {
            read(&directory.join(selector["path"].as_str().ok_or("missing typed path")?))?
        } else {
            frame(&directory.join("input.csv"))?
        };
        let expected_bytes = fs::read(
            root.join(
                record["richExpected"]
                    .as_str()
                    .ok_or("missing richExpected")?,
            ),
        )?;
        if format!("{:x}", Sha256::digest(&expected_bytes))
            != record["richExpectedSha256"]
                .as_str()
                .ok_or("missing hand hash")?
        {
            return Err("VPACC rich hand authority checksum mismatch".into());
        }
        let expected: Value = serde_json::from_slice(&expected_bytes)?;
        let actual =
            oba_rules::vpacc::evaluate(id, &input, case.get("params"), &case["vpaccBinding"])
                .unwrap_or_else(|e| e.envelope());
        let pass = same(&actual, &expected);
        results.push(
            json!({"ruleId":id,"caseId":case["id"],"level":2,"pass":pass,
            "differences":if pass {vec![]}else{vec!["full rich VPACC output differs"]},
            "implementationVersion":env!("CARGO_PKG_VERSION"),"runtimeVersion":runtime}),
        );
    }
    if results.is_empty() {
        return Err("VPACC native hand ledger has no selected histories".into());
    }
    Ok(results)
}
