//! Exact five-field comparison for the fixed Source-screening profile only.
use serde_json::Value;

fn same(expected: &Value, actual: &Value) -> bool {
    match (expected, actual) {
        (Value::Null, Value::Null) => true,
        (Value::Bool(a), Value::Bool(b)) => a == b,
        (Value::String(a), Value::String(b)) => a == b,
        (Value::Number(a), Value::Number(b)) => match (a.as_f64(), b.as_f64()) {
            (Some(a), Some(b)) => a.to_bits() == b.to_bits(),
            _ => false,
        },
        (Value::Array(a), Value::Array(b)) => {
            a.len() == b.len() && a.iter().zip(b).all(|(a, b)| same(a, b))
        }
        (Value::Object(a), Value::Object(b)) => {
            a.len() == b.len()
                && a.iter()
                    .all(|(key, a)| b.get(key).is_some_and(|b| same(a, b)))
        }
        _ => false,
    }
}

pub fn differences(expected: &Value, actual: &Value) -> Vec<String> {
    const FIELDS: [&str; 5] = ["profileId", "raw", "confirmed", "summary", "sourceSummary"];
    let actual_keys_match = actual.as_object().is_some_and(|object| {
        object.len() == FIELDS.len() && FIELDS.iter().all(|key| object.contains_key(*key))
    });
    if !actual_keys_match {
        return vec!["Source-screening output must contain exactly five core fields".into()];
    }
    FIELDS
        .iter()
        .filter(|key| {
            expected
                .get(**key)
                .is_none_or(|value| !same(value, &actual[**key]))
        })
        .map(|key| format!("{key}: exact typed/key-set/binary64 comparison failed"))
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    fn fixture() -> Value {
        json!({"profileId":"fixed", "raw":[true,null,false],
            "confirmed":[false,null,false],
            "summary":{"activeSeconds":0.0,"status":"pass","reason":null},
            "sourceSummary":{"faultHours":"0.00000000000000000000"}})
    }

    #[test]
    fn exact_fields_and_mutation_controls() {
        let expected = fixture();
        assert!(differences(&expected, &expected).is_empty());
        for object in ["", "/summary", "/sourceSummary"] {
            for extra in [true, false] {
                let mut actual = expected.clone();
                let map = actual.pointer_mut(object).unwrap().as_object_mut().unwrap();
                if extra {
                    map.insert("extra".into(), Value::Null);
                } else {
                    let key = map.keys().next().unwrap().clone();
                    map.remove(&key);
                }
                assert!(!differences(&expected, &actual).is_empty());
            }
        }
        for (path, replacement) in [
            ("/raw/0", json!(1)),
            ("/confirmed/1", json!(false)),
            ("/sourceSummary/faultHours", json!(0.0)),
            ("/summary/activeSeconds", json!(-0.0)),
            ("/summary/activeSeconds", json!(f64::from_bits(1))),
        ] {
            let mut actual = expected.clone();
            *actual.pointer_mut(path).unwrap() = replacement;
            assert!(!differences(&expected, &actual).is_empty(), "{path}");
        }
    }

    #[test]
    fn frozen_successful_captures_when_explicitly_selected() {
        let Ok(root) = std::env::var("OBA_SCREENING_COMPARISON_ROOT") else {
            return;
        };
        let root = std::path::Path::new(&root);
        let requests = std::fs::read_to_string(
            root.join("docs/evidence/source-screening-native-admission/_generated/requests.jsonl"),
        )
        .unwrap();
        let observed = std::fs::read_to_string(
            root.join("docs/evidence/source-screening-python-candidate/_generated/observed.jsonl"),
        )
        .unwrap();
        let observed: std::collections::BTreeMap<_, _> = observed
            .lines()
            .map(|line| {
                let row: Value = serde_json::from_str(line).unwrap();
                ((row["ruleId"].to_string(), row["caseId"].to_string()), row)
            })
            .collect();
        assert_eq!(observed.len(), 183);
        let mut successes = 0;
        for line in requests.lines() {
            let request: Value = serde_json::from_str(line).unwrap();
            let expected: Value = serde_json::from_str(
                &std::fs::read_to_string(root.join(request["expectedPath"].as_str().unwrap()))
                    .unwrap(),
            )
            .unwrap();
            if expected.get("error").is_some() {
                continue;
            }
            let actual = &observed[&(request["ruleId"].to_string(), request["caseId"].to_string())]
                ["actual"];
            assert!(differences(&expected, actual).is_empty());
            successes += 1;
        }
        assert_eq!(successes, 179);
    }
}
