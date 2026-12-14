//! Independent hand diagnostics, frozen before additive capture implementation.
use oba_source_profile_harness::openfdd_profile::{
    evaluate, evaluate_with_diagnostics,
    literals::{Kind, Literal},
    Input, Timestamp,
};
use serde_json::{json, Value};
use std::{collections::BTreeMap, fs, path::PathBuf};
fn root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .ancestors()
        .nth(3)
        .unwrap()
        .to_path_buf()
}
fn load(path: PathBuf) -> Value {
    serde_json::from_slice(&fs::read(path).unwrap()).unwrap()
}
fn projection(key: &str, d: &Value, e: &Value) -> Value {
    let (prefix, role) = key.split_once('.').unwrap_or((key, ""));
    match prefix {
        "wireInput" => d[format!("wire.{role}")].clone(),
        "effectiveOperand" => d[format!("effective.{role}")].clone(),
        "operandProvenance" => e["operandProvenance"][role].clone(),
        "wireParameter" => e["wireParameters"][role]["value"].clone(),
        "parameterLiteral" | "confirmationLiteral" => {
            let v = if prefix == "confirmationLiteral" {
                &e["confirmationThreshold"]
            } else {
                &e["wireParameters"][role]
            };
            json!({"text":v["literalText"],"kind":v["literalKind"]})
        }
        _ => {
            if let Some(v) = e["suppression"].get(key) {
                v.clone()
            } else if let Some(v) = e.get(key) {
                v.clone()
            } else {
                d[key].clone()
            }
        }
    }
}
fn equal(a: &Value, b: &Value) {
    match (a, b) {
        (Value::Number(a), Value::Number(b)) => assert_eq!(a.as_f64(), b.as_f64()),
        (Value::Array(a), Value::Array(b)) => {
            assert_eq!(a.len(), b.len());
            for (a, b) in a.iter().zip(b) {
                equal(a, b);
            }
        }
        (Value::Object(a), Value::Object(b)) => {
            assert_eq!(a.len(), b.len());
            for (k, v) in a {
                equal(v, &b[k]);
            }
        }
        _ => assert_eq!(a, b),
    }
}
#[test]
fn six_pre_capture_hand_diagnostic_controls() {
    let hand = root().join("docs/evidence/source-profile-diagnostics/hand");
    let source = std::env::var_os("OBA_SOURCE_CORPUS_ROOT")
        .map(PathBuf::from)
        .unwrap_or_else(root);
    let mut count = 0;
    for entry in fs::read_dir(hand).unwrap() {
        let path = entry.unwrap().path();
        if path.extension().and_then(|v| v.to_str()) != Some("json") {
            continue;
        }
        let case = load(path);
        let Some(rule) = case["rule"].as_str() else {
            continue;
        };
        let card = load(source.join("rules/openfdd").join(rule).join("card.yaml"));
        let input = Input {
            timestamps: case["timestamps"]
                .as_array()
                .unwrap()
                .iter()
                .map(|v| Timestamp::Utc(v.as_str().unwrap().into()))
                .collect(),
            columns: case["columns"]
                .as_object()
                .unwrap()
                .iter()
                .map(|(k, v)| (k.clone(), v.as_array().unwrap().clone()))
                .collect::<BTreeMap<_, _>>(),
        };
        let actual = evaluate_with_diagnostics(&card, &input, Some(&case["params"])).unwrap();
        assert!(actual["diagnostics"]
            .as_object()
            .unwrap()
            .values()
            .all(|series| series
                .as_array()
                .unwrap()
                .iter()
                .all(|v| v.is_null() || v.is_number())));
        let baseline = evaluate(&card, &input, Some(&case["params"])).unwrap();
        for (key, value) in baseline.as_object().unwrap() {
            equal(&actual[key], value);
        }
        for (key, value) in case["assertions"].as_object().unwrap() {
            equal(
                &projection(key, &actual["diagnostics"], &actual["sourceExecution"]),
                value,
            );
        }
        assert_eq!(
            actual["sourceExecution"]["clockMicroseconds"][0],
            "1767225600000000"
        );
        count += 1;
    }
    assert_eq!(count, 6);
}
#[test]
fn independent_renderer_literal_text_controls() {
    let cases = load(
        root().join("docs/evidence/source-profile-diagnostics/hand/literal-text-supplement.json"),
    );
    for c in cases["cases"].as_array().unwrap() {
        let literal = Literal::from_f64(c["value"].as_f64().unwrap()).unwrap();
        assert_eq!(literal.text, c["text"].as_str().unwrap());
        assert_eq!(literal.kind, Kind::Numeric);
    }
}

#[test]
fn fc4_nullable_tests_do_not_claim_coalesce_zero() {
    let hand = root().join("docs/evidence/source-profile-diagnostics/hand");
    let mut case = load(hand.join("fc4-clock-hour-entries-and-mode-expiry.json"));
    let control = load(hand.join("fc4-nullable-test-supplement.json"));
    let len = case["timestamps"].as_array().unwrap().len();
    for key in control["control"]["replaceColumnsWithNull"]
        .as_array()
        .unwrap()
    {
        case["columns"][key.as_str().unwrap()] = json!(vec![Value::Null; len]);
    }
    let source = std::env::var_os("OBA_SOURCE_CORPUS_ROOT")
        .map(PathBuf::from)
        .unwrap_or_else(root);
    let card = load(source.join("rules/openfdd/fc4/card.yaml"));
    let input = Input {
        timestamps: case["timestamps"]
            .as_array()
            .unwrap()
            .iter()
            .map(|v| Timestamp::Utc(v.as_str().unwrap().into()))
            .collect(),
        columns: case["columns"]
            .as_object()
            .unwrap()
            .iter()
            .map(|(k, v)| (k.clone(), v.as_array().unwrap().clone()))
            .collect(),
    };
    let actual = evaluate_with_diagnostics(&card, &input, Some(&case["params"])).unwrap();
    assert_eq!(actual["sourceExecution"]["operandProvenance"], json!({}));
    for key in control["control"]["absentEffectiveSeries"]
        .as_array()
        .unwrap()
    {
        assert!(actual["diagnostics"].get(key.as_str().unwrap()).is_none());
    }
}
