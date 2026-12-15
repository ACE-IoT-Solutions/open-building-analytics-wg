//! Literal RESET/TRIM fixtures, raw request preservation and exact rich comparison.
use serde_json::{json, value::RawValue, Value};
use sha2::{Digest, Sha256};
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
    path::Path,
};
type Error = Box<dyn std::error::Error>;

pub struct LiteralCase {
    pub id: String,
    pub request: String,
    pub expected: Value,
}
fn read(path: &Path) -> Result<Value, Error> {
    Ok(serde_json::from_slice(&fs::read(path)?)?)
}
fn slug(id: &str) -> Result<&str, Error> {
    match id {
        "openfdd.reset-1" => Ok("reset-1"),
        "openfdd.trim-1" => Ok("trim-1"),
        _ => Err("Rule is outside the RESET/TRIM literal corpus".into()),
    }
}
pub fn cases(root: &Path, id: &str) -> Result<Vec<LiteralCase>, Error> {
    let slug = slug(id)?;
    let profile = oba_rules::reset_trim::PROFILE_ID;
    let ledger = read(&root.join(format!("spec/profiles/{profile}/{slug}-corpus.json")))?;
    let records = ledger["cases"]
        .as_array()
        .ok_or("Missing literal corpus membership")?;
    let mut identities = BTreeSet::new();
    let mut paths = BTreeSet::new();
    let mut output = vec![];
    for record in records {
        let identity = record["id"]
            .as_str()
            .ok_or("Missing literal case identity")?;
        let path = format!("rules/openfdd/{slug}/vectors/{identity}/case.json");
        if identity.is_empty()
            || identity.contains(['/', '\\'])
            || record["ruleId"] != id
            || record["path"] != path
            || !identities.insert(identity.to_owned())
            || !paths.insert(path.clone())
            || !matches!(
                record["kind"].as_str(),
                Some(
                    "fault" | "healthy" | "boundary" | "missing" | "irregular" | "gap" | "gate-off"
                )
            )
        {
            return Err("Invalid or duplicate literal corpus identity".into());
        }
        let bytes = fs::read(root.join(&path))?;
        if format!("{:x}", Sha256::digest(&bytes))
            != record["sha256"].as_str().ok_or("Missing literal hash")?
        {
            return Err("Literal case checksum mismatch".into());
        }
        // RawValue retains request object insertion order and original numeric lexemes.
        // Parsing a Value and serializing it back is not a valid transport for this ABI.
        let raw: BTreeMap<String, Box<RawValue>> = serde_json::from_slice(&bytes)?;
        let keys: BTreeSet<_> = raw.keys().map(String::as_str).collect();
        if keys != BTreeSet::from(["case_id", "kind", "request", "expected", "authority"]) {
            return Err("Literal composite object keys differ".into());
        }
        let case: Value = serde_json::from_slice(&bytes)?;
        let source = if slug == "reset-1" {
            "RESET-1"
        } else {
            "TRIM-1"
        };
        if case["case_id"] != identity
            || case["kind"] != record["kind"]
            || !case["authority"].is_object()
            || !case["expected"].is_object()
            || case["request"]["profile_id"] != profile
            || case["request"]["rule_id"] != source
        {
            return Err("Literal case identity/shape differs from corpus authority".into());
        }
        output.push(LiteralCase {
            id: identity.into(),
            request: raw["request"].get().into(),
            expected: case["expected"].clone(),
        });
    }
    let pattern = root.join(format!("rules/openfdd/{slug}/vectors/*/case.json"));
    let actual = glob::glob(pattern.to_str().ok_or("Invalid fixture path")?)?
        .map(|entry| {
            Ok(entry?
                .strip_prefix(root)?
                .to_string_lossy()
                .replace('\\', "/"))
        })
        .collect::<Result<BTreeSet<_>, Error>>()?;
    if output.is_empty() || actual != paths {
        return Err("Literal corpus membership differs from fixture paths".into());
    }
    Ok(output)
}
fn summaries(value: &Value) -> Option<BTreeMap<&str, &Value>> {
    let mut rows = BTreeMap::new();
    for row in value.as_array()? {
        let identity = row.get("equipment_id")?.as_str()?;
        if identity.is_empty() || rows.insert(identity, row).is_some() {
            return None;
        }
    }
    Some(rows)
}
fn same(actual: &Value, expected: &Value, timeline: bool) -> bool {
    match (actual, expected) {
        (Value::Number(a), Value::Number(e)) => a
            .as_f64()
            .zip(e.as_f64())
            .is_some_and(|(a, e)| a.is_finite() && e.is_finite() && a.to_bits() == e.to_bits()),
        (Value::Array(a), Value::Array(e)) => {
            a.len() == e.len() && a.iter().zip(e).all(|(a, e)| same(a, e, timeline))
        }
        (Value::Object(a), Value::Object(e)) => {
            a.len() == e.len()
                && e.iter().all(|(key, e)| {
                    let Some(a) = a.get(key) else {
                        return false;
                    };
                    if timeline
                        && matches!(
                            key.as_str(),
                            "raw_fault" | "proof_active" | "gap_after" | "confirmed"
                        )
                    {
                        return (a.is_i64() || a.is_u64()) && (e.is_i64() || e.is_u64()) && a == e;
                    }
                    same(a, e, timeline)
                })
        }
        _ => {
            std::mem::discriminant(actual) == std::mem::discriminant(expected) && actual == expected
        }
    }
}
pub fn equivalent(actual: &Value, expected: &Value) -> bool {
    let (Some(a), Some(e)) = (actual.as_object(), expected.as_object()) else {
        return false;
    };
    a.len() == e.len()
        && e.iter().all(|(key, e)| {
            let Some(a) = a.get(key) else {
                return false;
            };
            if key == "source_summary" {
                let (Some(a), Some(e)) = (summaries(a), summaries(e)) else {
                    return false;
                };
                return a.len() == e.len()
                    && e.iter()
                        .all(|(id, e)| a.get(id).is_some_and(|a| same(a, e, false)));
            }
            same(a, e, key == "timeline")
        })
}
pub fn run(root: &Path, id: &str, runtime: &str) -> Result<Vec<Value>, Error> {
    oba_rules::reset_trim::ensure_available(id)?;
    cases(root, id)?
        .into_iter()
        .map(|case| {
            let actual = oba_rules::reset_trim::evaluate_request(id, &case.request)
                .unwrap_or_else(|error| error.envelope());
            let pass = equivalent(&actual, &case.expected);
            Ok(json!({"ruleId":id,"caseId":case.id,"level":2,"pass":pass,
            "differences":if pass {vec![]}else{vec!["full literal RESET/TRIM output differs"]},
            "implementationVersion":env!("CARGO_PKG_VERSION"),"runtimeVersion":runtime}))
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn literal_corpus_custody_and_raw_request_transport() {
        let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../..");
        let mut count = 0;
        for id in ["openfdd.reset-1", "openfdd.trim-1"] {
            for case in cases(&root, id).unwrap() {
                assert!(equivalent(&case.expected, &case.expected));
                let request: Value = serde_json::from_str(&case.request).unwrap();
                assert_eq!(request["profile_id"], oba_rules::reset_trim::PROFILE_ID);
                count += 1;
            }
        }
        assert_eq!(count, 70);
    }
    #[test]
    fn raw_request_retains_parameter_order_and_decimal_lexemes() {
        let source = r#"{"request":{"parameters":{"z":1.00e0,"a":-0.0}}}"#;
        let fields: BTreeMap<String, Box<RawValue>> = serde_json::from_str(source).unwrap();
        assert_eq!(
            fields["request"].get(),
            r#"{"parameters":{"z":1.00e0,"a":-0.0}}"#
        );
    }
    #[test]
    fn rich_kinds_null_keys_timeline_and_one_ulp_are_exact() {
        let expected = json!({"timeline":[{"raw_fault":1,"held_seconds":1.0},{"raw_fault":0,"held_seconds":2.0}],"source_summary":[{"equipment_id":"x","fault_hours":"0.0","fault_pct":null}]});
        let mut actual = expected.clone();
        actual["timeline"].as_array_mut().unwrap().reverse();
        assert!(!equivalent(&actual, &expected));
        for value in [json!(true), json!("1"), Value::Null] {
            actual = expected.clone();
            actual["timeline"][0]["raw_fault"] = value;
            assert!(!equivalent(&actual, &expected));
        }
        actual = expected.clone();
        actual["timeline"][0]["held_seconds"] = json!(f64::from_bits(1.0_f64.to_bits() + 1));
        assert!(!equivalent(&actual, &expected));
        for value in [
            json!([{"equipment_id":1}]),
            json!([{}]),
            json!([{"equipment_id":""}]),
            json!({}),
        ] {
            actual = expected.clone();
            actual["source_summary"] = value;
            assert!(!equivalent(&actual, &expected));
        }
        actual = expected.clone();
        actual["source_summary"][0]["fault_hours"] = json!("0");
        assert!(!equivalent(&actual, &expected));
        actual = expected.clone();
        actual["source_summary"][0]["fault_pct"] = json!("null");
        assert!(!equivalent(&actual, &expected));
        actual = expected.clone();
        actual["extra"] = Value::Null;
        assert!(!equivalent(&actual, &expected));
    }
    #[test]
    fn summary_identity_order_is_distinct_from_timeline_order() {
        let first = json!({"timeline":[{"raw_fault":1,"held_seconds":0.0}],"source_summary":[{"equipment_id":"a","fault_hours":"0.0"},{"equipment_id":"b","fault_hours":null}]});
        let mut reordered = first.clone();
        reordered["source_summary"]
            .as_array_mut()
            .unwrap()
            .reverse();
        assert!(equivalent(&reordered, &first));
        reordered["source_summary"][1] = reordered["source_summary"][0].clone();
        assert!(!equivalent(&reordered, &first));
        let mut wrong = first.clone();
        wrong["timeline"][0]["raw_fault"] = json!(1.0);
        assert!(!equivalent(&wrong, &first));
        wrong = first.clone();
        wrong["timeline"][0]["held_seconds"] = json!(-0.0);
        assert!(!equivalent(&wrong, &first));
    }
}
