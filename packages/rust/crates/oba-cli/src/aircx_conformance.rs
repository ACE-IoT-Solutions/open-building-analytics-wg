//! Literal/RLE completed-window conformance; no detector arithmetic or expected inference.
use serde_json::{json, Value};
use std::{fs, path::Path};

type Error = Box<dyn std::error::Error>;
fn read(path: &Path) -> Result<Value, Error> {
    Ok(serde_json::from_slice(&fs::read(path)?)?)
}
fn decode_input(case: &Value) -> Result<Value, Error> {
    let input = &case["input"];
    if input.get("rows").is_some() {
        return Ok(input.clone());
    }
    let mut rows = Vec::new();
    for block in input["blocks"].as_array().ok_or("Missing literal blocks")? {
        let start: i64 = block["startMicroseconds"]
            .as_str()
            .ok_or("Literal start")?
            .parse()?;
        let step: i64 = block["stepMicroseconds"]
            .as_str()
            .ok_or("Literal step")?
            .parse()?;
        let count = block["repeat"].as_u64().ok_or("Literal repeat")?;
        if count > 1_000_000 || rows.len() as u64 + count > 1_000_000 {
            return Err("Conformance fixture expansion budget exceeded".into());
        }
        for i in 0..count {
            let tick = start
                .checked_add(step.checked_mul(i.try_into()?).ok_or("Tick overflow")?)
                .ok_or("Tick overflow")?;
            rows.push(json!({"epochMicroseconds":tick.to_string(),"values":block["values"]}));
        }
    }
    Ok(json!({"columns":input["columns"],"rows":rows}))
}
fn decode_expected(packed: &Value, frame: &Value) -> Result<Value, Error> {
    if packed.get("encoding").is_none() {
        return Ok(packed.clone());
    }
    if packed["encoding"] != "rle-observations" {
        return Err("Unknown expected encoding".into());
    }
    let mut expected = packed["envelope"].clone();
    let rows = frame["rows"].as_array().ok_or("Missing original rows")?;
    let mut observations = Vec::new();
    for block in packed["observationBlocks"]
        .as_array()
        .ok_or("Missing expected blocks")?
    {
        let count = block["repeat"].as_u64().ok_or("Expected literal repeat")?;
        if count > rows.len() as u64 || observations.len() as u64 + count > rows.len() as u64 {
            return Err("Expected cardinality exceeds input".into());
        }
        for _ in 0..count {
            let tick = rows[observations.len()]["epochMicroseconds"]
                .as_str()
                .ok_or("RLE expected requires explicit literal microtick coordinate")?;
            let mut observation = block["value"].clone();
            observation["timestampMicros"] = json!(tick);
            observations.push(observation);
        }
    }
    if observations.len() != rows.len() {
        return Err("Expected/input cardinality differs".into());
    }
    expected["observationEligibility"] = json!(observations);
    Ok(expected)
}
fn same(a: &Value, e: &Value, field: &str) -> bool {
    match (a, e) {
        (Value::Number(a), Value::Number(e)) => {
            if [
                "value",
                "canonicalValue",
                "nominalSourceValue",
                "effectiveWireValue",
            ]
            .contains(&field)
            {
                a.as_f64()
                    .zip(e.as_f64())
                    .is_some_and(|(a, e)| a.to_bits() == e.to_bits())
            } else {
                let integer = |v: &serde_json::Number| v.is_i64() || v.is_u64();
                integer(a) == integer(e) && a == e
            }
        }
        (Value::Array(a), Value::Array(e)) => {
            a.len() == e.len() && a.iter().zip(e).all(|(a, e)| same(a, e, field))
        }
        (Value::Object(a), Value::Object(e)) => {
            a.len() == e.len()
                && e.iter()
                    .all(|(k, e)| a.get(k).is_some_and(|a| same(a, e, k)))
        }
        _ => std::mem::discriminant(a) == std::mem::discriminant(e) && a == e,
    }
}

pub fn run(root: &Path, id: &str, runtime: &str) -> Result<Vec<Value>, Error> {
    let folder = root
        .join("rules/aircx")
        .join(id.strip_prefix("aircx.").ok_or("C6 identity")?);
    let pattern = folder.join("vectors/*/case.json");
    let mut files =
        glob::glob(pattern.to_str().ok_or("UTF8 path")?)?.collect::<Result<Vec<_>, _>>()?;
    files.sort();
    if files.is_empty() {
        return Err("C6 selector has no fixture cases".into());
    }
    let mut results = Vec::new();
    let mut seen = std::collections::BTreeSet::new();
    for path in files {
        let case = read(&path)?;
        let cid = case["id"].as_str().ok_or("Case identity")?;
        if case["conditionId"] != id || !seen.insert(cid.to_owned()) {
            return Err("Duplicate/mismatched C6 identity".into());
        }
        let frame = decode_input(&case)?;
        let expected = decode_expected(&read(&path.with_file_name("expected.json"))?, &frame)?;
        let actual = match oba_rules::aircx::evaluate_condition(
            id,
            &frame,
            case.get("parameters"),
            &case["binding"],
        ) {
            Ok(output) => serde_json::to_value(output)?,
            Err(error) => error.envelope(),
        };
        let equal = same(&actual, &expected, "");
        let differences: Vec<String> = if equal {
            vec![]
        } else {
            vec!["C6 exact ten-field/type/F64bits/wireHex/microtick comparison failed".into()]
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
    fn strict_comparison_rejects_types_keys_and_signed_zero() {
        let expected = json!({"value":0.0,"sampleCount":1,"flag":true,"tick":"1"});
        assert!(same(&expected, &expected, ""));
        for (key, value) in [
            ("value", json!(-0.0)),
            ("sampleCount", json!(1.0)),
            ("flag", json!(1)),
            ("tick", json!(1)),
            ("extra", Value::Null),
        ] {
            let mut actual = expected.clone();
            actual[key] = value;
            assert!(!same(&actual, &expected, ""), "{key}");
        }
    }
}
