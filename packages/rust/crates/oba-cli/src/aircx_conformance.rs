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
fn original_microticks(row: &Value) -> Result<String, Error> {
    if let Some(tick) = row.get("epochMicroseconds") {
        return Ok(tick.as_str().ok_or("Literal microtick string")?.to_owned());
    }
    let token = row["timestampUtc"].as_str().ok_or("Literal UTC text")?;
    let body = token
        .strip_suffix('Z')
        .or_else(|| token.strip_suffix("+00:00"))
        .ok_or("Fixture UTC offset must be explicit zero")?;
    let bytes = body.as_bytes();
    if !body.is_ascii() || bytes.len() < 19 {
        return Err("Fixture UTC syntax".into());
    }
    for (index, byte) in bytes[..19].iter().enumerate() {
        let valid = match index {
            4 | 7 => *byte == b'-',
            10 => *byte == b'T',
            13 | 16 => *byte == b':',
            _ => byte.is_ascii_digit(),
        };
        if !valid {
            return Err("Fixture UTC syntax".into());
        }
    }
    if &body[..4] == "0000" || &body[17..19] == "60" {
        return Err("Fixture UTC calendar bounds".into());
    }
    let fraction = if bytes.len() == 19 {
        ""
    } else {
        if bytes[19] != b'.' || bytes.len() == 20 {
            return Err("Fixture UTC fraction".into());
        }
        &body[20..]
    };
    if !fraction.bytes().all(|b| b.is_ascii_digit()) || fraction.bytes().skip(6).any(|b| b != b'0')
    {
        return Err("Fixture UTC has invalid or nonzero submicrosecond evidence".into());
    }
    let normalized = if fraction.is_empty() {
        format!("{}+00:00", &body[..19])
    } else {
        format!(
            "{}.{}+00:00",
            &body[..19],
            &fraction[..fraction.len().min(6)]
        )
    };
    let stamp = chrono::DateTime::parse_from_rfc3339(&normalized)?;
    if stamp.offset().local_minus_utc() != 0 || stamp.timestamp_subsec_nanos() % 1000 != 0 {
        return Err("Fixture UTC coordinate is not an exact zero-offset microtick".into());
    }
    Ok(stamp.timestamp_micros().to_string())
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
            let tick = original_microticks(&rows[observations.len()])?;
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

    fn packed() -> Value {
        json!({"encoding":"rle-observations","envelope":{"observationEligibility":[]},
               "observationBlocks":[{"repeat":1,"value":{"proof":"on"}}]})
    }
    #[test]
    fn fixture_clock_exact_utc_projection() {
        for (token, tick) in [
            ("0001-01-01T00:00:00Z", "-62135596800000000"),
            ("0001-01-01T00:00:00.000001+00:00", "-62135596799999999"),
            ("1969-12-31T23:59:59.999999Z", "-1"),
            ("1970-01-01T00:00:00Z", "0"),
            ("1970-01-01T00:00:00.000001+00:00", "1"),
            ("1970-01-01T00:00:00.1234560000Z", "123456"),
            ("2000-02-29T12:34:56.123456Z", "951827696123456"),
            ("9999-12-31T23:59:59.999999Z", "253402300799999999"),
            (
                "9999-12-31T23:59:59.999999000000+00:00",
                "253402300799999999",
            ),
        ] {
            let frame = json!({"rows":[{"timestampUtc":token,"values":{}}]});
            assert_eq!(
                decode_expected(&packed(), &frame).unwrap()["observationEligibility"][0]
                    ["timestampMicros"],
                tick
            );
        }
        for token in [
            "1970-01-01T00:00:00.0000001Z",
            "1970-01-01T00:00:00.123456001Z",
            "1970-01-01T00:00:00+01:00",
            "1970-01-01T00:00:00-00:00",
            "0000-01-01T00:00:00Z",
            "10000-01-01T00:00:00Z",
            "2019-02-29T00:00:00Z",
            "1970-01-01T00:00:60Z",
            "1970-01-01T00:00:00.Z",
            "1970-01-01 00:00:00Z",
        ] {
            assert!(
                decode_expected(&packed(), &json!({"rows":[{"timestampUtc":token}]})).is_err(),
                "{token}"
            );
        }
    }
    #[test]
    fn fixture_clock_representation_matrix_and_refusal() {
        let literal = json!({"observationEligibility":[{"proof":"on","timestampMicros":"-1"}]});
        for clock in [
            json!({"epochMicroseconds":"-1"}),
            json!({"timestampUtc":"1969-12-31T23:59:59.999999Z"}),
        ] {
            let frame = json!({"rows":[clock]});
            for expected in [&literal, &packed()] {
                assert_eq!(decode_expected(expected, &frame).unwrap(), literal);
            }
        }
        let error = json!({"error":{"code":"invalid_timestamp","path":"/input/rows/0/timestamp"}});
        assert_eq!(
            decode_expected(&error, &json!({"rows":[{"timestampUtc":"invalid"}]})).unwrap(),
            error
        );
    }
}
